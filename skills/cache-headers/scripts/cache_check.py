"""Show how a page and the files it loads are cached. Standard library only.

Usage:
  python cache_check.py https://example.com/
  python cache_check.py https://example.com/ --max-assets 60
  python cache_check.py https://example.com/ --json

It reads the page once and then asks for the headers of each script, stylesheet,
image and preloaded font. It changes nothing on the server.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (compatible; cache-check/1.0)"
CDN_HEADERS = ("cf-cache-status", "x-cache", "x-vercel-cache", "x-cache-status", "cdn-cache", "x-cache-hits")
YEAR, MONTH, WEEK, DAY = 31536000, 2592000, 604800, 86400


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        rel = a.get("rel", "").lower().split()
        if tag == "script" and a.get("src"):
            self.found.append(("script", a["src"]))
        elif tag == "link" and "stylesheet" in rel and a.get("href"):
            self.found.append(("style", a["href"]))
        elif tag == "link" and "preload" in rel and a.get("as") == "font" and a.get("href"):
            self.found.append(("font", a["href"]))
        elif tag == "img" and a.get("src") and not a["src"].startswith("data:"):
            self.found.append(("image", a["src"]))


def get(url, method="GET", read=False):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept-Encoding": "gzip", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=15) as r:
        body = r.read(5_000_000) if read else b""
        return r.geturl(), {k.lower(): v for k, v in r.getheaders()}, body


def headers_of(item):
    for method in ("HEAD", "GET"):
        try:
            _, h, _ = get(item["url"], method)
            item["headers"] = h
            return item
        except urllib.error.HTTPError as e:
            if method == "GET" or e.code not in (400, 403, 405, 501):
                item["error"] = "HTTP %s" % e.code
                return item
        except Exception as e:
            item["error"] = type(e).__name__
            return item
    return item


def versioned(url):
    """True when the address changes whenever the file changes, so it is safe to cache for a year."""
    u = urlparse(url)
    if re.search(r"(^|&)(v|ver|version|rev|hash|h|t)=[\w.\-]+", u.query, re.I):
        return True
    if re.search(r"(@|/|-)v?\d+\.\d+(\.\d+)?(/|\.|-|$)", u.path):
        return True
    stem = u.path.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    for token in re.split(r"[.\-_~]", stem):
        if len(token) >= 8 and re.search(r"\d", token) and re.search(r"[A-Za-z]", token):
            return True
    return "/_next/static/" in u.path or "/immutable/" in u.path


def span(seconds):
    if seconds is None:
        return "none"
    for size, unit in ((YEAR, "y"), (DAY, "d"), (3600, "h"), (60, "m")):
        if seconds >= size:
            return "%d%s" % (seconds // size, unit)
    return "%ds" % seconds


def judge(kind, url, h):
    cc = h.get("cache-control", "").lower()
    m = re.search(r"(?<!s-)max-age\s*=\s*(\d+)", cc)
    age = int(m.group(1)) if m else None
    shared = re.search(r"s-maxage\s*=\s*(\d+)", cc)
    validator = bool(h.get("etag") or h.get("last-modified"))
    flags = [f for f in ("immutable", "no-cache", "no-store", "private", "public", "must-revalidate", "stale-while-revalidate") if f in cc]
    cdn = "; ".join("%s=%s" % (k, h[k][:24]) for k in CDN_HEADERS if k in h)
    verdict, why = "PASS", ""
    if kind == "page":
        if "no-store" in cc:
            verdict, why = "WARN", "no-store on the page blocks the back and forward cache. Keep it only for private pages"
        elif age and age > 600 and not shared:
            verdict, why = "WARN", "browsers keep the page for %s. An update will not reach returning visitors until then" % span(age)
        elif not cc:
            verdict, why = "INFO", "no rule, so browsers guess. Say no-cache, or a short max-age with a longer s-maxage for the CDN"
        else:
            why = "fresh on every visit" if ("no-cache" in cc or not age) else "short browser cache"
    elif "no-store" in cc:
        verdict, why = "FAIL", "no-store on a static file. It downloads again on every page view"
    elif versioned(url):
        if age is not None and age >= MONTH:
            why = "versioned name, long cache"
        else:
            verdict, why = "WARN", "the name changes with the content, so cache it for a year. Use max-age=31536000, immutable"
    elif age is None:
        verdict = "WARN"
        why = "no max-age. The browser guesses from Last-Modified" if validator else "no caching rule at all"
    elif age == 0 or "no-cache" in cc:
        verdict, why = "INFO", "checked with the server on every use. Safe, but costs a round trip"
    elif age > WEEK and kind in ("font", "image"):
        why = "long cache on a stable name. Fine as long as a changed file gets a new name"
    elif age > WEEK:
        verdict, why = "WARN", "cached for %s under a name that never changes. A new version will not reach returning visitors. Add a version to the name" % span(age)
    elif age < 3600:
        verdict, why = "WARN", "cached for only %s. Give unversioned files an hour to a week" % span(age)
    else:
        why = "unversioned name, moderate cache"
    if kind != "page" and "set-cookie" in h:
        verdict = "WARN" if verdict in ("PASS", "INFO") else verdict
        why += ". Sends a cookie, which stops most CDNs caching it"
    return {"verdict": verdict, "kind": kind, "max_age": span(age), "flags": " ".join(flags), "cdn": cdn,
            "url": url, "why": why.strip(". ")}


def main():
    ap = argparse.ArgumentParser(description="Show how a page and the files it loads are cached.")
    ap.add_argument("url")
    ap.add_argument("--max-assets", type=int, default=40)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        final, h, body = get(args.url, read=True)
    except urllib.error.HTTPError as e:
        raise SystemExit("The page answered HTTP %s. Nothing was checked" % e.code)
    except urllib.error.URLError as e:
        raise SystemExit("Could not reach the page: %s" % e.reason)
    if h.get("content-encoding") == "gzip":
        body = zlib.decompressobj(47).decompress(body)
    refs = Refs()
    refs.feed(body.decode("utf-8", "replace"))
    items, seen = [], set()
    for kind, ref in refs.found:
        url = urljoin(final, ref)
        if url.startswith("http") and url not in seen:
            seen.add(url)
            items.append({"kind": kind, "url": url})
    total = len(items)
    with ThreadPoolExecutor(max_workers=6) as pool:
        items = list(pool.map(headers_of, items[:args.max_assets]))
    rows = [judge("page", final, h)]
    errors = [it for it in items if "headers" not in it]
    rows += [judge(it["kind"], it["url"], it["headers"]) for it in items if "headers" in it]
    if args.json:
        print(json.dumps({"page": final, "rows": rows, "unreadable": errors, "assets_found": total}, indent=2))
        return 0
    host = urlparse(final).netloc
    print("Cache check: %s" % final)
    print()
    print("%-5s %-6s %-8s %-28s %s" % ("", "kind", "max-age", "flags", "file"))
    order = {"FAIL": 0, "WARN": 1, "INFO": 2, "PASS": 3}
    for r in sorted(rows, key=lambda r: (r["kind"] != "page", order[r["verdict"]])):
        u = urlparse(r["url"])
        name = (u.path if u.netloc == host else u.netloc + u.path) + ("?" + u.query if u.query else "")
        name = name.encode("ascii", "replace").decode()
        print("%-5s %-6s %-8s %-28s %s" % (r["verdict"], r["kind"], r["max_age"], r["flags"][:28], name[-64:]))
        if r["verdict"] != "PASS":
            print("      -> %s" % r["why"])
        if r["kind"] == "page" and r["cdn"]:
            print("      CDN says %s" % r["cdn"])
    count = {v: sum(1 for r in rows if r["verdict"] == v) for v in order}
    print()
    print("%d pass, %d warn, %d fail, %d info. %d of %d files checked%s" % (
        count["PASS"], count["WARN"], count["FAIL"], count["INFO"], len(items), total,
        (", %d unreadable" % len(errors)) if errors else ""))
    print("Rule of thumb: pages revalidate, versioned files live for a year, everything else an hour to a week.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
