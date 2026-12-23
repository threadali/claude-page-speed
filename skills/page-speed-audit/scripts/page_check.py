"""Check one page for the common causes of a slow load. Standard library only.

Usage:
  python page_check.py https://example.com/            a live address
  python page_check.py path/to/index.html              a saved or local page
  python page_check.py https://example.com/ --json     machine readable output
  python page_check.py https://example.com/ --strict   exit code 1 when a check fails

It sends plain GET and HEAD requests, reads the page and the headers of the files
it loads, and changes nothing. It is a lab check from one machine. It does not
measure Core Web Vitals. Use field data for those.
"""
import argparse
import gzip
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Mobile Safari/537.36 page-check/1.0")
TEXT_EXT = (".js", ".mjs", ".css", ".svg", ".json", ".html", ".htm", ".xml", ".txt")
OLD_IMG = (".jpg", ".jpeg", ".png", ".gif", ".bmp")
TWO_PART = {"co.uk", "org.uk", "com.au", "co.nz", "com.br", "co.in", "co.za", "com.pk",
            "com.mx", "co.jp", "com.sg", "com.tr", "com.ar", "co.id", "com.my"}
EMBED_HOSTS = ("youtube.com", "youtube-nocookie.com", "youtu.be", "vimeo.com", "google.com/maps",
               "maps.google.", "facebook.com/plugins", "instagram.com", "twitter.com", "tiktok.com")
ORDER = ["Server", "Transfer", "Document", "Render blocking", "Images", "Fonts", "Embeds",
         "Third party", "Caching", "Weight"]


def site_of(host):
    parts = host.lower().split(":")[0].split(".")
    if len(parts) <= 2:
        return ".".join(parts)
    tail = ".".join(parts[-2:])
    return ".".join(parts[-3:]) if tail in TWO_PART else tail


def plain(text):
    return str(text).encode("ascii", "replace").decode("ascii")


def short(url, width=70):
    url = plain(url)
    return url if len(url) <= width else url[:width - 3] + "..."


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.tags = 0
        self.scripts, self.styles, self.imgs, self.iframes, self.videos, self.links = [], [], [], [], [], []
        self.inline_js = self.inline_css = 0
        self.font_face = self.font_face_no_display = 0
        self.viewport = False
        self._text = None
        self._picture = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        self.tags += 1
        if tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_head = False
        elif tag == "meta" and a.get("name", "").lower() == "viewport":
            self.viewport = True
        elif tag == "script":
            kind = a.get("type", "").lower()
            is_js = kind in ("", "text/javascript", "application/javascript", "module")
            if a.get("src"):
                blocking = is_js and kind != "module" and "async" not in a and "defer" not in a
                self.scripts.append({"src": a["src"], "blocking": blocking, "head": self.in_head})
            elif is_js:
                self._text = "js"
        elif tag == "style":
            self._text = "css"
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            a["rel_list"] = rel
            self.links.append(a)
            if "stylesheet" in rel and a.get("href") and "disabled" not in a:
                self.styles.append({"href": a["href"], "media": a.get("media", "").lower(), "head": self.in_head})
        elif tag == "picture":
            self._picture = set()
        elif tag == "source" and self._picture is not None:
            self._picture.add(a.get("type", "").lower())
        elif tag == "img":
            a["modern_source"] = bool(self._picture and self._picture & {"image/avif", "image/webp"})
            a["lazy_js"] = not a.get("src") or a.get("src", "").startswith("data:")
            a["real_src"] = a.get("data-src") or a.get("data-lazy-src") or a.get("src", "")
            if not a["real_src"] or a["real_src"].startswith("data:"):
                first = (a.get("srcset") or a.get("data-srcset") or "").split(",")[0].split()
                a["real_src"] = first[0] if first else ""
            self.imgs.append(a)
        elif tag == "iframe":
            self.iframes.append(a)
        elif tag == "video":
            self.videos.append(a)

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        elif tag == "picture":
            self._picture = None
        elif tag in ("script", "style"):
            self._text = None

    def handle_data(self, data):
        if self._text == "js":
            self.inline_js += len(data.encode("utf-8"))
        elif self._text == "css":
            self.inline_css += len(data.encode("utf-8"))
            for block in re.findall(r"@font-face\s*{[^}]*}", data, re.I):
                self.font_face += 1
                if "font-display" not in block.lower():
                    self.font_face_no_display += 1


class Hops(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.hops.append((code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, method="GET", enc="gzip", accept="*/*", timeout=15, read=True, opener=None, limit=8_000_000):
    req = urllib.request.Request(url, method=method, headers={
        "User-Agent": UA, "Accept-Encoding": enc, "Accept": accept})
    start = time.perf_counter()
    op = opener.open if opener else urllib.request.urlopen
    with op(req, timeout=timeout) as r:
        wait = time.perf_counter() - start
        body = r.read(limit) if read else b""
        return {"url": r.geturl(), "status": r.status, "wait": wait, "body": body,
                "headers": {k.lower(): v for k, v in r.getheaders()}}


def unpack(body, encoding):
    if "gzip" in encoding or "deflate" in encoding:
        try:
            return zlib.decompressobj(47).decompress(body)
        except zlib.error:
            return body
    return body


def max_age(cache_control):
    m = re.search(r"max-age\s*=\s*(\d+)", cache_control or "", re.I)
    return int(m.group(1)) if m else None


def head_of(item):
    """Fetch only the headers of one asset. Returns the item with what was found."""
    accept = "image/avif,image/webp,image/*,*/*;q=0.8" if item["kind"] == "image" else "*/*"
    for method in ("HEAD", "GET"):
        try:
            r = fetch(item["url"], method=method, enc="br, zstd, gzip", accept=accept, read=False, timeout=12)
            h = r["headers"]
            size = h.get("content-length", "")
            item.update(ok=True, size=int(size) if size.isdigit() else None,
                        encoding=h.get("content-encoding", ""), cache=h.get("cache-control", ""),
                        ctype=h.get("content-type", "").split(";")[0].strip().lower())
            if item["size"] is None and item["kind"] in ("script", "style"):
                try:  # no content-length on a compressed stream, so download it once to measure
                    item["size"] = len(fetch(item["url"], enc="gzip", timeout=20, limit=3_000_000)["body"])
                except Exception:
                    pass
            return item
        except urllib.error.HTTPError as e:
            if method == "GET" or e.code not in (400, 403, 405, 501):
                item.update(ok=False, error="HTTP %s" % e.code)
                return item
        except Exception as e:  # network errors, timeouts, bad certificates
            item.update(ok=False, error=type(e).__name__)
            return item
    return item


def kb(n):
    return ("%.1f KB" if 0 < n < 10240 else "%.0f KB") % (n / 1024.0)


def run(target, max_assets=30):
    out, numbers = [], {}

    def add(status, area, message):
        out.append({"status": status, "area": area, "message": plain(message)})

    live = re.match(r"^https?://", target, re.I) is not None
    if live:
        hops = Hops()
        opener = urllib.request.build_opener(hops)
        first = fetch(target, opener=opener)
        waits = [first["wait"]]
        for _ in range(2):
            try:
                waits.append(fetch(first["url"], read=False)["wait"])
            except Exception:
                pass
        base = first["url"]
        raw = first["body"]
        html_bytes = unpack(raw, first["headers"].get("content-encoding", ""))
        wait = min(waits)
        numbers.update(first_byte_ms=round(wait * 1000), redirects=len(hops.hops), status=first["status"])
        if wait <= 0.8:
            add("PASS", "Server", "First byte in %d ms (fastest of %d requests, connection setup included)" % (wait * 1000, len(waits)))
        else:
            add("WARN" if wait <= 1.8 else "FAIL", "Server",
                "First byte took %d ms from this machine (fastest of %d). Good is under 800 ms. Check server work, page caching and the CDN" % (wait * 1000, len(waits)))
        if hops.hops:
            add("WARN" if len(hops.hops) == 1 else "FAIL", "Server",
                "%d redirect(s) before the page. Each one costs a round trip. Link straight to %s" % (len(hops.hops), short(base, 50)))
        else:
            add("PASS", "Server", "No redirect before the page")
        try:
            probe = fetch(base, enc="br, zstd, gzip", read=False)["headers"]
        except Exception:
            probe = first["headers"]
        enc = probe.get("content-encoding", "").lower()
        numbers["html_encoding"] = enc or "none"
        if "br" in enc or "zstd" in enc:
            add("PASS", "Transfer", "HTML is compressed with %s" % enc)
        elif "gzip" in enc:
            add("WARN", "Transfer", "HTML is compressed with gzip. Brotli is usually 15 to 20 percent smaller for text")
        elif len(html_bytes) > 1400:
            add("FAIL", "Transfer", "HTML is sent with no compression. Turn on Brotli or gzip at the server or CDN")
        else:
            add("INFO", "Transfer", "HTML is not compressed, but it is too small to matter")
        if "h3" in probe.get("alt-svc", ""):
            add("INFO", "Transfer", "The server advertises HTTP/3")
        cc = probe.get("cache-control", "")
        numbers["html_cache_control"] = cc
        age = max_age(cc)
        if age is not None and age > 86400 and "s-maxage" not in cc:
            add("WARN", "Caching", "HTML is cached by browsers for %d hours (%s). Visitors can be stuck with an old page" % (age // 3600, cc))
        else:
            add("INFO", "Caching", "HTML cache header is %s" % (cc or "not set"))
    else:
        if not os.path.isfile(target):
            raise SystemExit("Not a file or an http address: %s" % target)
        with open(target, "rb") as fh:
            html_bytes = fh.read()
        base = None
        for area in ("Server", "Transfer"):
            add("SKIP", area, "Needs a live address. A local file has no server response to measure")

    text = html_bytes.decode("utf-8", "replace")
    page = Page()
    page.feed(text)
    page_site = site_of(urlparse(base).netloc) if live else ""

    def absolute(ref):
        if not ref or ref.startswith(("data:", "blob:", "javascript:", "#", "about:")):
            return None
        if live:
            return urljoin(base, ref)
        if re.match(r"^(https?:)?//", ref):
            return ("https:" + ref) if ref.startswith("//") else ref
        return os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(target)), ref.split("?")[0].split("#")[0]))

    def third(url):
        if not url or not re.match(r"^https?://", url):
            return None
        host = urlparse(url).netloc.lower()
        if live and site_of(host) == page_site:
            return None
        return host

    # Document
    numbers.update(html_kb=round(len(html_bytes) / 1024, 1), elements=page.tags,
                   inline_kb=round((page.inline_js + page.inline_css) / 1024, 1))
    add("WARN" if len(html_bytes) > 150_000 else "PASS", "Document",
        "HTML is %s uncompressed%s" % (kb(len(html_bytes)), ". Over 150 KB delays the first paint" if len(html_bytes) > 150_000 else ""))
    if page.inline_js + page.inline_css > 60_000:
        add("WARN", "Document", "%s of inline script and style in the HTML. It is downloaded again on every page view" % kb(page.inline_js + page.inline_css))
    if page.tags > 1400:
        add("WARN" if page.tags <= 3000 else "FAIL", "Document",
            "%d elements. A large DOM slows style and layout work, which hurts responsiveness" % page.tags)
    else:
        add("PASS", "Document", "%d elements" % page.tags)
    if not page.viewport:
        add("WARN", "Document", "No viewport meta tag. Phones will render the desktop width")

    # Render blocking
    block = [s for s in page.scripts if s["blocking"] and s["head"]]
    numbers.update(scripts=len(page.scripts), blocking_scripts=len(block), stylesheets=len(page.styles))
    if block:
        add("FAIL", "Render blocking", "%d script(s) in the head block rendering. Add defer or move them. First: %s"
            % (len(block), short(block[0]["src"], 60)))
    else:
        add("PASS", "Render blocking", "No blocking script in the head")
    sheets = [s for s in page.styles if s["media"] not in ("print",)]
    far = [s for s in sheets if third(absolute(s["href"]))] + [s for s in block if third(absolute(s["src"]))]
    if len(sheets) > 3:
        add("WARN", "Render blocking", "%d stylesheets block rendering. Merge them, inline the critical part or load the rest late" % len(sheets))
    else:
        add("PASS", "Render blocking", "%d render blocking stylesheet(s)" % len(sheets))
    if far:
        ref = far[0].get("href") or far[0].get("src")
        add("FAIL", "Render blocking", "%d blocking file(s) come from another host, so first paint waits on a second connection. First: %s"
            % (len(far), short(ref, 60)))

    # Images
    imgs = page.imgs
    numbers["images"] = len(imgs)
    if imgs:
        def small(i):
            w = i.get("width", "")
            return w.isdigit() and int(w) < 150
        hero = next((i for i in imgs if not small(i)), None)
        nodim = [i for i in imgs if not (i.get("width") and i.get("height")) and "aspect-ratio" not in i.get("style", "")]
        numbers["images_without_size"] = len(nodim)
        if nodim:
            add("FAIL", "Images", "%d of %d images have no width and height, so the page jumps as they load. First: %s"
                % (len(nodim), len(imgs), short(nodim[0]["real_src"], 60)))
        else:
            add("PASS", "Images", "Every image reserves its space with width and height")
        if hero is not None:
            preloaded = any("preload" in l["rel_list"] and l.get("as") == "image" for l in page.links)
            if hero.get("loading", "").lower() == "lazy" or hero["lazy_js"]:
                add("FAIL", "Images", "The first large image is lazy loaded (%s). If it is the main image this delays LCP. Load it eagerly"
                    % short(hero["real_src"], 50))
            elif hero.get("fetchpriority", "").lower() == "high" or preloaded:
                add("PASS", "Images", "The first large image is loaded with high priority")
            else:
                add("WARN", "Images", "The first large image has no fetchpriority=high and no preload (%s). Add one if it is the main image"
                    % short(hero["real_src"], 50))
        rest = [i for i in imgs[3:] if i.get("loading", "").lower() != "lazy" and not i["lazy_js"]]
        if rest:
            add("WARN", "Images", "%d image(s) after the third load eagerly. Add loading=lazy to the ones below the fold" % len(rest))
        old = [i for i in imgs if i["real_src"].split("?")[0].lower().endswith(OLD_IMG) and not i["modern_source"]]
        gifs = [i for i in imgs if i["real_src"].split("?")[0].lower().endswith(".gif")]
        numbers["images_old_format_by_name"] = len(old)
        def narrow(i):
            w = i.get("width", "")
            return w.isdigit() and int(w) <= 480
        plain_src = [i for i in imgs if not i.get("srcset") and not i.get("data-srcset") and not i["modern_source"] and not narrow(i)]
        if len(imgs) >= 3 and len(plain_src) > len(imgs) / 2:
            add("WARN", "Images", "%d of %d images have no srcset, so phones download the desktop size" % (len(plain_src), len(imgs)))
        if gifs:
            add("WARN", "Images", "%d GIF(s). An animated GIF is far heavier than a muted looping video" % len(gifs))
    else:
        old = []
        add("INFO", "Images", "No img tags in the HTML. Images set in CSS or added by script are not seen by this check")

    # Fonts
    font_pre = [l for l in page.links if "preload" in l["rel_list"] and l.get("as") == "font"]
    gfonts = [s for s in page.styles if "fonts.googleapis.com" in s["href"]]
    numbers["font_preloads"] = len(font_pre)
    if any("crossorigin" not in l for l in font_pre):
        add("FAIL", "Fonts", "A font preload has no crossorigin attribute, so the font is downloaded twice")
    if len(font_pre) > 3:
        add("WARN", "Fonts", "%d fonts are preloaded. Preload only the one or two used above the fold" % len(font_pre))
    if gfonts:
        if any("display=" not in s["href"] for s in gfonts):
            add("WARN", "Fonts", "Google Fonts is loaded without display=swap, so text can stay invisible while the font loads")
        add("WARN", "Fonts", "Fonts come from Google Fonts. Self hosting them removes two connections from the first paint")
    if page.font_face_no_display:
        add("WARN", "Fonts", "%d of %d inline @font-face rules have no font-display" % (page.font_face_no_display, page.font_face))
    if not (font_pre or gfonts or page.font_face):
        add("INFO", "Fonts", "No web font found in the HTML. Fonts declared in external CSS are not seen by this check")

    # Embeds
    eager = [f for f in page.iframes if f.get("loading", "").lower() != "lazy"]
    heavy = [f for f in page.iframes if any(h in (f.get("src", "") or f.get("data-src", "")) for h in EMBED_HOSTS)]
    numbers["iframes"] = len(page.iframes)
    if heavy:
        add("WARN", "Embeds", "%d video, map or social embed(s). Show an image with a play button and load the real embed on click"
            % len(heavy))
    if eager:
        add("WARN", "Embeds", "%d iframe(s) without loading=lazy" % len(eager))
    for v in page.videos:
        if "poster" not in v or v.get("preload", "").lower() not in ("none", "metadata"):
            add("WARN", "Embeds", "A video tag has no poster or preloads the whole file. Set a poster and preload=none or metadata")
            break
    if not (page.iframes or page.videos):
        add("PASS", "Embeds", "No iframe or video in the HTML")

    # Third party
    hosts = {}
    for s in page.scripts:
        h = third(absolute(s["src"]))
        if h:
            hosts[h] = hosts.get(h, 0) + 1
    numbers["third_party_script_hosts"] = len(hosts)
    names = ", ".join(sorted(hosts)[:6])
    if len(hosts) > 8:
        add("FAIL", "Third party", "Scripts load from %d other hosts (%s). Each one competes with your own code for the main thread" % (len(hosts), names))
    elif len(hosts) > 3:
        add("WARN", "Third party", "Scripts load from %d other hosts (%s). Check each one still earns its place" % (len(hosts), names))
    else:
        add("PASS", "Third party", "Scripts load from %d other host(s)%s" % (len(hosts), (" (" + names + ")") if hosts else ""))
    pre = [l for l in page.links if "preconnect" in l["rel_list"]]
    if len(pre) > 4:
        add("WARN", "Third party", "%d preconnect hints. More than four spreads the benefit thin" % len(pre))

    # Assets: headers when live, file sizes when local
    assets, seen = [], set()

    def want(ref, kind):
        url = absolute(ref)
        if url and url not in seen:
            seen.add(url)
            assets.append({"url": url, "kind": kind})

    for s in page.scripts:
        want(s["src"], "script")
    for s in page.styles:
        want(s["href"], "style")
    for l in font_pre:
        want(l.get("href"), "font")
    for i in imgs:
        want(i["real_src"], "image")
    checked = assets[:max_assets]
    totals = {"script": 0, "style": 0, "image": 0, "font": 0}
    biggest = (0, "")
    if live:
        with ThreadPoolExecutor(max_workers=6) as pool:
            checked = list(pool.map(head_of, checked))
        ok = [a for a in checked if a.get("ok")]
        bad = [a for a in checked if not a.get("ok")]
        if bad:
            add("WARN", "Weight", "%d file(s) could not be read (%s). First: %s" % (len(bad), bad[0].get("error"), short(bad[0]["url"], 50)))
        raw_text = [a for a in ok if a["kind"] in ("script", "style") and not a["encoding"] and (a["size"] or 2000) > 1400]
        if raw_text:
            add("FAIL", "Transfer", "%d script or style file(s) are sent uncompressed. First: %s" % (len(raw_text), short(raw_text[0]["url"], 60)))
        elif any(a["kind"] in ("script", "style") for a in ok):
            add("PASS", "Transfer", "Scripts and styles are compressed")
        nostore = [a for a in ok if "no-store" in a["cache"].lower()]
        weak = [a for a in ok if a not in nostore and (max_age(a["cache"]) or 0) < 86400]
        if nostore:
            add("FAIL", "Caching", "%d static file(s) are sent with no-store, so they download on every visit. First: %s" % (len(nostore), short(nostore[0]["url"], 55)))
        if weak:
            add("WARN", "Caching", "%d of %d static files are cached for under a day or not at all. First: %s"
                % (len(weak), len(ok), short(weak[0]["url"], 55)))
        elif ok and not nostore:
            add("PASS", "Caching", "All %d static files checked are cached for a day or longer" % len(ok))
        old_live = [a for a in ok if a["kind"] == "image" and a["ctype"] in ("image/jpeg", "image/png", "image/gif", "image/bmp")]
        if old_live:
            add("WARN", "Images", "%d image(s) are served as JPEG, PNG or GIF even to a browser that accepts AVIF and WebP. First: %s"
                % (len(old_live), short(old_live[0]["url"], 55)))
        elif any(a["kind"] == "image" for a in ok):
            add("PASS", "Images", "Images are served in a modern format")
        for a in ok:
            if a["size"]:
                totals[a["kind"]] += a["size"]
                if a["kind"] == "image" and a["size"] > biggest[0]:
                    biggest = (a["size"], a["url"])
        unknown = sum(1 for a in ok if not a["size"])
        note = "transfer size, %d of %d files checked" % (len(ok), len(assets))
        if unknown:
            note += ", %d gave no size" % unknown
    else:
        found = 0
        for a in checked:
            if re.match(r"^https?://", a["url"]) or not os.path.isfile(a["url"]):
                continue
            found += 1
            with open(a["url"], "rb") as fh:
                data = fh.read()
            size = len(gzip.compress(data, 6)) if a["url"].lower().endswith(TEXT_EXT) else len(data)
            totals[a["kind"]] += size
            if a["kind"] == "image" and size > biggest[0]:
                biggest = (size, a["url"])
        if old:
            add("WARN", "Images", "%d image(s) are JPEG, PNG or GIF by file name with no AVIF or WebP source" % len(old))
        add("SKIP", "Caching", "Needs a live address. Cache headers come from the server")
        note = "local files, text measured after gzip, %d of %d files found on disk" % (found, len(assets))

    numbers.update(script_kb=round(totals["script"] / 1024), style_kb=round(totals["style"] / 1024),
                   image_kb=round(totals["image"] / 1024), font_kb=round(totals["font"] / 1024))
    js = totals["script"]
    if js > 300_000:
        add("WARN" if js <= 600_000 else "FAIL", "Weight", "%s of JavaScript (%s). Aim for under 300 KB compressed" % (kb(js), note))
    else:
        add("PASS", "Weight", "%s of JavaScript in %d file(s) (%s)" % (kb(js), len(page.scripts), note))
    if totals["style"] > 100_000:
        add("WARN", "Weight", "%s of CSS. Aim for under 100 KB compressed" % kb(totals["style"]))
    if biggest[0] > 200_000:
        add("WARN" if biggest[0] <= 500_000 else "FAIL", "Weight", "The largest image is %s (%s). Aim for under 200 KB"
            % (kb(biggest[0]), short(os.path.basename(urlparse(biggest[1]).path) or biggest[1], 40)))
    total = sum(totals.values()) + len(html_bytes if not live else first["body"])
    numbers["total_kb_checked"] = round(total / 1024)
    if total > 2_000_000:
        add("WARN" if total <= 4_000_000 else "FAIL", "Weight", "%s in the files checked. Aim for under 2000 KB on the first view" % kb(total))
    else:
        add("PASS", "Weight", "%s in the files checked" % kb(total))

    out.sort(key=lambda r: ORDER.index(r["area"]))
    return {"target": plain(base or target), "mode": "live" if live else "local file", "results": out, "numbers": numbers}


def main():
    ap = argparse.ArgumentParser(description="Check one page for the common causes of a slow load.")
    ap.add_argument("target", help="an http(s) address or a path to an HTML file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--strict", action="store_true", help="exit with code 1 when any check fails")
    ap.add_argument("--max-assets", type=int, default=30, help="how many files to read headers for (default 30)")
    args = ap.parse_args()
    try:
        report = run(args.target, args.max_assets)
    except urllib.error.HTTPError as e:
        raise SystemExit("The page answered HTTP %s. Nothing was checked" % e.code)
    except urllib.error.URLError as e:
        raise SystemExit("Could not reach the page: %s" % plain(e.reason))
    res = report["results"]
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Page check (%s): %s" % (report["mode"], report["target"]))
        print()
        for r in res:
            print("%-5s %-16s %s" % (r["status"], r["area"], r["message"]))
        count = {s: sum(1 for r in res if r["status"] == s) for s in ("PASS", "WARN", "FAIL", "SKIP")}
        print()
        print("%d pass, %d warn, %d fail, %d skipped" % (count["PASS"], count["WARN"], count["FAIL"], count["SKIP"]))
        first = [r for r in res if r["status"] == "FAIL"][:3] or [r for r in res if r["status"] == "WARN"][:3]
        if first:
            print("Fix first:")
            for n, r in enumerate(first, 1):
                print("  %d. [%s] %s" % (n, r["area"], r["message"].split(". ")[0]))
        print("Lab check from one machine. Confirm with field data before and after a fix.")
    return 1 if args.strict and any(r["status"] == "FAIL" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
