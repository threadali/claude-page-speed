"""Measure a build folder and compare it with a performance budget. Standard library only.

Usage:
  python budget_check.py dist                         print the sizes
  python budget_check.py dist --init                  write budget.json from today's sizes plus 10 percent
  python budget_check.py dist --budget budget.json    compare, exit code 1 when over budget

Scripts, styles and HTML are measured after gzip, because that is close to what travels
over the network. Images and fonts are measured as they are. Source maps are ignored.
"""
import argparse
import gzip
import json
import os
import sys

GROUPS = {"js": (".js", ".mjs"), "css": (".css",), "html": (".html", ".htm"),
          "image": (".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg", ".ico"),
          "font": (".woff2", ".woff", ".ttf", ".otf", ".eot")}
GZIPPED = ("js", "css", "html")
SKIP_DIRS = {"node_modules", ".git", "cache"}
KEYS = ("js_kb", "largest_js_kb", "css_kb", "largest_css_kb", "html_kb", "image_kb", "largest_image_kb", "font_kb", "total_kb")


def measure(folder):
    sizes = {g: {"kb": 0.0, "files": 0, "largest_kb": 0.0, "largest": ""} for g in GROUPS}
    for base, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            group = next((g for g, exts in GROUPS.items() if ext in exts), None)
            if not group:
                continue
            path = os.path.join(base, name)
            with open(path, "rb") as fh:
                data = fh.read()
            kb = (len(gzip.compress(data, 9)) if group in GZIPPED else len(data)) / 1024.0
            s = sizes[group]
            s["kb"] += kb
            s["files"] += 1
            if kb > s["largest_kb"]:
                s["largest_kb"], s["largest"] = kb, os.path.relpath(path, folder).replace(os.sep, "/")
    return sizes


def as_numbers(sizes):
    n = {}
    for g, s in sizes.items():
        n[g + "_kb"] = round(s["kb"], 1)
        n["largest_" + g + "_kb"] = round(s["largest_kb"], 1)
    n["total_kb"] = round(sum(s["kb"] for s in sizes.values()), 1)
    return n


def main():
    ap = argparse.ArgumentParser(description="Compare a build folder with a performance budget.")
    ap.add_argument("folder", help="the build output, for example dist, build, out or public")
    ap.add_argument("--budget", help="path to a budget file made with --init")
    ap.add_argument("--init", action="store_true", help="write budget.json from the current sizes plus 10 percent")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not os.path.isdir(args.folder):
        raise SystemExit("Not a folder: %s" % args.folder)
    sizes = measure(args.folder)
    now = as_numbers(sizes)
    if args.init:
        keys = ("js_kb", "largest_js_kb", "css_kb", "image_kb", "largest_image_kb", "font_kb", "total_kb")
        budget = {k: max(1, int(now[k] * 1.1 + 0.999)) for k in keys}
        with open("budget.json", "w", encoding="utf-8") as fh:
            json.dump(budget, fh, indent=2)
            fh.write("\n")
        print("Wrote budget.json from the current sizes plus 10 percent. Lower any line you plan to improve.")
        print(json.dumps(budget, indent=2))
        return 0
    budget = {}
    if args.budget:
        with open(args.budget, encoding="utf-8") as fh:
            budget = json.load(fh)
    over, lines = [], []
    for key in KEYS:
        limit = budget.get(key)
        status = ""
        if limit is not None:
            status = "OVER" if now[key] > limit else "ok"
            if status == "OVER":
                over.append(key)
        group = key.replace("largest_", "").replace("_kb", "")
        detail = ""
        if key.startswith("largest_") and group in sizes:
            detail = sizes[group]["largest"]
        elif group in sizes:
            detail = "%d files" % sizes[group]["files"]
        lines.append((status, key, now[key], limit, detail))
    if args.json:
        print(json.dumps({"sizes": now, "budget": budget, "over": over}, indent=2))
    else:
        print("%-5s %-18s %10s %10s  %s" % ("", "measure", "now KB", "budget KB", "detail"))
        for status, key, value, limit, detail in lines:
            print("%-5s %-18s %10.1f %10s  %s" % (status, key, value, "" if limit is None else limit, detail))
        print()
        if not budget:
            print("No budget given. Run with --init to write one, then pass it with --budget.")
        elif over:
            print("Over budget on %s. Shrink it, or raise the budget on purpose and say why in the commit." % ", ".join(over))
        else:
            print("Within budget.")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
