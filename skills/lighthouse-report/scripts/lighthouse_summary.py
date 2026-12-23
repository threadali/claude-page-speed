"""Turn a Lighthouse or PageSpeed Insights JSON report into a short fix list.
Standard library only. It reads one file and changes nothing.

Usage:
  python lighthouse_summary.py report.json
  python lighthouse_summary.py report.json --top 12
  python lighthouse_summary.py report.json --json

Make the file with  lighthouse https://example.com --output=json --output-path=report.json
or save the answer of the PageSpeed Insights API. Both shapes are read.
"""
import argparse
import json
import sys

FIELD_NAMES = {"LARGEST_CONTENTFUL_PAINT_MS": ("LCP", "ms"), "INTERACTION_TO_NEXT_PAINT": ("INP", "ms"),
               "CUMULATIVE_LAYOUT_SHIFT_SCORE": ("CLS", "x100"), "FIRST_CONTENTFUL_PAINT_MS": ("FCP", "ms"),
               "EXPERIMENTAL_TIME_TO_FIRST_BYTE": ("TTFB", "ms")}


def plain(text):
    return str(text).replace("\u00a0", " ").encode("ascii", "replace").decode("ascii")


def summarise(data, top):
    field = data.get("loadingExperience") or {}
    lhr = data.get("lighthouseResult") or data
    audits = lhr.get("audits") or {}
    if not audits:
        raise SystemExit("This file has no audits. Is it a Lighthouse or PageSpeed Insights JSON report?")
    perf = (lhr.get("categories") or {}).get("performance") or {}
    out = {"url": lhr.get("finalDisplayedUrl") or lhr.get("finalUrl") or lhr.get("requestedUrl") or "",
           "lighthouse": lhr.get("lighthouseVersion", "?"),
           "device": (lhr.get("configSettings") or {}).get("formFactor", "?"),
           "score": None if perf.get("score") is None else round(perf["score"] * 100),
           "metrics": [], "fixes": [], "facts": [], "field": []}
    refs = [r for r in perf.get("auditRefs", []) if r.get("weight")]
    total = sum(r["weight"] for r in refs) or 1
    for r in refs:
        a = audits.get(r["id"], {})
        score = a.get("score")
        share = 100.0 * r["weight"] / total
        out["metrics"].append({"metric": r.get("acronym") or r["id"], "value": plain(a.get("displayValue", "?")),
                               "score": None if score is None else round(score * 100), "weight": round(share),
                               "points_lost": None if score is None else round(share * (1 - score), 1)})
    out["metrics"].sort(key=lambda m: -(m["points_lost"] or 0))
    for key, a in audits.items():
        score, details = a.get("score"), a.get("details") or {}
        if score is None or score >= 0.9 or a.get("scoreDisplayMode") in ("notApplicable", "manual", "informative"):
            if not (a.get("scoreDisplayMode") in ("informative", "metricSavings") and (a.get("metricSavings") or {})):
                continue
        savings = a.get("metricSavings") or {}
        ms = max([savings.get(k, 0) or 0 for k in ("LCP", "FCP", "TBT", "INP")] + [details.get("overallSavingsMs", 0) or 0])
        cls = savings.get("CLS", 0) or 0
        size = details.get("overallSavingsBytes", 0) or 0
        if not (ms or cls or size):
            continue
        helps = [k for k in ("LCP", "FCP", "TBT", "INP", "CLS") if savings.get(k)]
        out["fixes"].append({"audit": key, "title": plain(a.get("title", key)), "saves_ms": round(ms),
                             "saves_kb": round(size / 1024), "saves_cls": round(cls, 3), "helps": helps,
                             "note": plain(a.get("displayValue", ""))})
    out["fixes"].sort(key=lambda f: (-f["saves_ms"], -f["saves_cls"], -f["saves_kb"]))
    out["fixes"] = out["fixes"][:top]
    for key in ("server-response-time", "total-byte-weight", "dom-size", "dom-size-insight", "bootup-time",
                "mainthread-work-breakdown", "third-party-summary", "third-parties-insight", "network-requests"):
        a = audits.get(key)
        if a and a.get("displayValue"):
            out["facts"].append({"audit": key, "title": plain(a.get("title", key)), "value": plain(a["displayValue"])})
        elif a and key == "network-requests":
            n = len((a.get("details") or {}).get("items") or [])
            if n:
                out["facts"].append({"audit": key, "title": "Network requests", "value": str(n)})
    for key, m in (field.get("metrics") or {}).items():
        if key in FIELD_NAMES:
            name, unit = FIELD_NAMES[key]
            p = m.get("percentile")
            value = ("%.2f" % (p / 100.0)) if unit == "x100" else ("%d ms" % p)
            out["field"].append({"metric": name, "p75": value, "rating": plain(m.get("category", "?"))})
    out["field_overall"] = field.get("overall_category")
    return out


def main():
    ap = argparse.ArgumentParser(description="Turn a Lighthouse JSON report into a short fix list.")
    ap.add_argument("report")
    ap.add_argument("--top", type=int, default=8, help="how many fixes to list (default 8)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    with open(args.report, encoding="utf-8") as fh:
        data = json.load(fh)
    s = summarise(data, args.top)
    if args.json:
        print(json.dumps(s, indent=2))
        return 0
    print("Lighthouse %s, %s run" % (s["lighthouse"], s["device"]))
    print(plain(s["url"]))
    print("Performance score: %s" % ("not scored" if s["score"] is None else s["score"]))
    print()
    print("Where the points go (lab numbers from one run)")
    print("  %-6s %-12s %6s %7s %12s" % ("metric", "value", "score", "weight", "points lost"))
    for m in s["metrics"]:
        print("  %-6s %-12s %6s %6s%% %12s" % (m["metric"], m["value"][:12], "?" if m["score"] is None else m["score"],
                                              m["weight"], "?" if m["points_lost"] is None else m["points_lost"]))
    print()
    if s["fixes"]:
        print("Fixes by estimated saving")
        for n, f in enumerate(s["fixes"], 1):
            parts = []
            if f["saves_ms"]:
                parts.append("%d ms" % f["saves_ms"])
            if f["saves_kb"]:
                parts.append("%d KB" % f["saves_kb"])
            if f["saves_cls"]:
                parts.append("CLS %.3f" % f["saves_cls"])
            helps = (" helps " + ", ".join(f["helps"])) if f["helps"] else ""
            print("  %d. %s (%s)%s  [%s]" % (n, f["title"], ", ".join(parts), helps, f["audit"]))
    else:
        print("No audit in this report carries an estimated saving.")
    if s["facts"]:
        print()
        print("Worth knowing")
        for f in s["facts"]:
            print("  %s: %s" % (f["title"], f["value"]))
    if s["field"]:
        print()
        print("Real users, 75th percentile over the last 28 days (%s)" % (s["field_overall"] or "no overall rating"))
        for f in s["field"]:
            print("  %-5s %-10s %s" % (f["metric"], f["p75"], f["rating"]))
    else:
        print()
        print("No field data in this file. A lab score is not what Google ranks on. Check real user data too.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
