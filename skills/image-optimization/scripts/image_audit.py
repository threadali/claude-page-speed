"""List the images in a folder with size, dimensions and what to do about each.
Standard library only. It reads files and changes nothing.

Usage:
  python image_audit.py path/to/folder
  python image_audit.py path/to/folder --max-kb 150 --max-width 1920
  python image_audit.py path/to/folder --json
"""
import argparse
import json
import os
import struct
import sys

EXT = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".gif": "GIF", ".webp": "WebP", ".avif": "AVIF",
       ".svg": "SVG", ".bmp": "BMP"}
SKIP_DIRS = {"node_modules", ".git", ".next", ".cache", "vendor"}
# Bytes per pixel above which a file is heavier than the format needs at normal quality.
HEAVY = {"JPEG": 0.35, "WebP": 0.25, "AVIF": 0.20, "PNG": 1.0}


def size_of(path, kind):
    """Return (width, height, animated). Zeros when the header cannot be read."""
    with open(path, "rb") as fh:
        b = fh.read(262144)
    try:
        if kind == "PNG" and b[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", b[16:24])
            return w, h, b"acTL" in b[:4096]
        if kind == "GIF" and b[:3] == b"GIF":
            w, h = struct.unpack("<HH", b[6:10])
            return w, h, b.count(b"\x21\xf9\x04") > 1
        if kind == "BMP" and b[:2] == b"BM":
            w, h = struct.unpack("<ii", b[18:26])
            return w, abs(h), False
        if kind == "JPEG" and b[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(b):
                if b[i] != 0xFF:
                    i += 1
                    continue
                code = b[i + 1]
                if code in (0xD8, 0x01) or 0xD0 <= code <= 0xD7 or code == 0xFF:
                    i += 2 if code != 0xFF else 1
                    continue
                length = struct.unpack(">H", b[i + 2:i + 4])[0]
                if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", b[i + 5:i + 9])
                    return w, h, False
                i += 2 + length
        if kind == "WebP" and b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            chunk = b[12:16]
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", b[26:30])
                return w & 0x3FFF, h & 0x3FFF, False
            if chunk == b"VP8L":
                n = struct.unpack("<I", b[21:25])[0]
                return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1, False
            if chunk == b"VP8X":
                w = int.from_bytes(b[24:27], "little") + 1
                h = int.from_bytes(b[27:30], "little") + 1
                return w, h, bool(b[20] & 0x02)
        if kind == "AVIF":
            i = b.find(b"ispe")
            if i > 0:
                w, h = struct.unpack(">II", b[i + 8:i + 16])
                return w, h, False
    except (struct.error, IndexError):
        pass
    return 0, 0, False


def advise(kind, size, w, h, animated, max_kb, max_width):
    notes, level = [], "OK"
    px = w * h
    bpp = size / px if px else 0

    def raise_to(new):
        nonlocal level
        if ["OK", "WARN", "FAIL"].index(new) > ["OK", "WARN", "FAIL"].index(level):
            level = new

    if size > max_kb * 2.5 * 1024:
        raise_to("FAIL")
        notes.append("over %d KB" % (max_kb * 2.5))
    elif size > max_kb * 1024:
        raise_to("WARN")
        notes.append("over %d KB" % max_kb)
    if kind == "GIF" and (animated or size > 100 * 1024):
        raise_to("WARN")
        notes.append("animated GIF, use a muted looping MP4 or WebM video")
    elif kind in ("JPEG", "PNG", "BMP", "GIF") and size > 30 * 1024:
        if kind == "PNG" and bpp and bpp < 0.3:
            notes.append("flat art, WebP lossless or SVG would be smaller")
        else:
            raise_to("WARN")
            notes.append("convert to AVIF or WebP")
    if w > max_width:
        raise_to("WARN")
        notes.append("%d px wide, resize to %d or less" % (w, max_width))
    if kind in HEAVY and px > 40000 and bpp > HEAVY[kind]:
        if kind == "PNG":
            notes.append("looks like a photo saved as PNG")
        else:
            raise_to("WARN")
            notes.append("quality is set higher than the eye can see, lower it")
    if kind == "SVG" and size > 50 * 1024:
        raise_to("WARN")
        notes.append("large SVG, run it through an optimizer and remove embedded bitmaps")
    return level, "; ".join(notes) or "fine", round(bpp, 2)


def main():
    ap = argparse.ArgumentParser(description="List images with size, dimensions and advice.")
    ap.add_argument("folder")
    ap.add_argument("--max-kb", type=int, default=200, help="weight budget for one image (default 200)")
    ap.add_argument("--max-width", type=int, default=2560, help="widest image worth serving (default 2560)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not os.path.isdir(args.folder):
        raise SystemExit("Not a folder: %s" % args.folder)
    rows = []
    for base, dirs, files in os.walk(args.folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            kind = EXT.get(os.path.splitext(name)[1].lower())
            if not kind:
                continue
            path = os.path.join(base, name)
            size = os.path.getsize(path)
            w, h, animated = size_of(path, kind)
            level, note, bpp = advise(kind, size, w, h, animated, args.max_kb, args.max_width)
            rows.append({"level": level, "file": os.path.relpath(path, args.folder).replace(os.sep, "/"), "format": kind,
                         "kb": round(size / 1024, 1), "width": w, "height": h, "bytes_per_pixel": bpp, "advice": note})
    rows.sort(key=lambda r: -r["kb"])
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    if not rows:
        print("No images found in %s" % args.folder)
        return 0
    print("%-5s %8s  %-11s %5s  %-5s %s" % ("", "KB", "size", "B/px", "type", "file and advice"))
    for r in rows:
        dims = "%dx%d" % (r["width"], r["height"]) if r["width"] else "?"
        name = r["file"].encode("ascii", "replace").decode()
        print("%-5s %8.1f  %-11s %5.2f  %-5s %s" % (r["level"], r["kb"], dims, r["bytes_per_pixel"], r["format"], name))
        if r["level"] != "OK" or r["advice"] != "fine":
            print("%s-> %s" % (" " * 41, r["advice"]))
    total = sum(r["kb"] for r in rows)
    old = sum(r["kb"] for r in rows if r["format"] in ("JPEG", "PNG", "GIF", "BMP"))
    bad = sum(1 for r in rows if r["level"] != "OK")
    print()
    print("%d images, %.0f KB in total, %.0f KB of it in JPEG, PNG, GIF or BMP. %d need work." % (len(rows), total, old, bad))
    print("B/px is bytes per pixel. It is a rough guide, so check the result by eye after any change.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
