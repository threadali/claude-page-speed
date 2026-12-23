"""Rate Core Web Vitals numbers against the official thresholds and say what to fix first.
Standard library only.

Usage:
  python vitals_verdict.py --lcp 3100 --inp 180 --cls 0.02
  python vitals_verdict.py --lcp 3100 --inp 180 --cls 0.02 --ttfb 1400 --fcp 2100
  python vitals_verdict.py --file crux.json        a saved Chrome UX Report API answer
  python vitals_verdict.py --file psi.json         a saved PageSpeed Insights API answer

Times are in milliseconds. Give the 75th percentile of real visits, not a lab run.
"""
import argparse
import json
import sys

# metric: (label, good up to, poor above, unit, is a Core Web Vital)
RULES = {"lcp": ("Largest Contentful Paint", 2500, 4000, "ms", True),
         "inp": ("Interaction to Next Paint", 200, 500, "ms", True),
         "cls": ("Cumulative Layout Shift", 0.1, 0.25, "", True),
         "ttfb": ("Time to First Byte", 800, 1800, "ms", False),
         "fcp": ("First Contentful Paint", 1800, 3000, "ms", False)}
CRUX = {"largest_contentful_paint": "lcp", "interaction_to_next_paint": "inp", "cumulative_layout_shift": "cls",
        "experimental_time_to_first_byte": "ttfb", "first_contentful_paint": "fcp"}
PSI = {"LARGEST_CONTENTFUL_PAINT_MS": "lcp", "INTERACTION_TO_NEXT_PAINT": "inp", "CUMULATIVE_LAYOUT_SHIFT_SCORE": "cls",
       "EXPERIMENTAL_TIME_TO_FIRST_BYTE": "ttfb", "FIRST_CONTENTFUL_PAINT_MS": "fcp"}
PARTS = {"largest_contentful_paint_image_time_to_first_byte": "waiting for the server",
         "largest_contentful_paint_image_resource_load_delay": "delay before the image starts to download",
         "largest_contentful_paint_image_resource_load_duration": "downloading the image",
         "largest_contentful_paint_image_element_render_delay": "delay between download and paint"}
NEXT = {"lcp": "fix-lcp", "inp": "fix-inp", "cls": "fix-cls", "ttfb": "server-response-time", "fcp": "render-blocking-css"}


def from_file(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    values, parts, scope = {}, {}, ""
    record = data.get("record")
    if record:  # Chrome UX Report API
        key = record.get("key", {})
        scope = "%s, %s" % (key.get("url") or key.get("origin") or "?", key.get("formFactor", "all devices"))
        for name, m in (record.get("metrics") or {}).items():
            p75 = (m.get("percentiles") or {}).get("p75")
            if p75 is None:
                continue
            if name in CRUX:
                values[CRUX[name]] = float(p75)
            elif name in PARTS:
                parts[PARTS[name]] = float(p75)
    else:  # PageSpeed Insights API
        le = data.get("loadingExperience") or {}
        scope = "%s, page level data" % (le.get("id") or data.get("id") or "?")
        if not le.get("metrics"):
            le = data.get("originLoadingExperience") or {}
            scope = "%s, whole site because the page has too few visits" % (le.get("id") or "?")
        for name, m in (le.get("metrics") or {}).items():
            if name in PSI and m.get("percentile") is not None:
                p = float(m["percentile"])
                values[PSI[name]] = p / 100.0 if PSI[name] == "cls" else p
    return values, parts, scope


def rate(key, value):
    _, good, poor, _, _ = RULES[key]
    return "good" if value <= good else ("needs improvement" if value <= poor else "poor")


def main():
    ap = argparse.ArgumentParser(description="Rate Core Web Vitals numbers and say what to fix first.")
    for key in RULES:
        ap.add_argument("--" + key, type=float, help="%s at the 75th percentile" % RULES[key][0])
    ap.add_argument("--file", help="a saved Chrome UX Report or PageSpeed Insights API answer")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    values, parts, scope = ({}, {}, "numbers given by hand")
    if args.file:
        values, parts, scope = from_file(args.file)
    for key in RULES:
        if getattr(args, key) is not None:
            values[key] = getattr(args, key)
    if not values:
        raise SystemExit("No numbers found. Give --lcp, --inp and --cls, or a --file with field data.")
    rows = []
    for key in ("lcp", "inp", "cls", "ttfb", "fcp"):
        if key not in values:
            continue
        label, good, poor, unit, core = RULES[key]
        v = values[key]
        rows.append({"metric": key.upper(), "name": label, "p75": v, "unit": unit, "rating": rate(key, v),
                     "good_up_to": good, "over_by_percent": round(max(0.0, (v - good) / good * 100)), "core": core})
    core = [r for r in rows if r["core"]]
    have = {r["metric"] for r in core}
    if not {"LCP", "CLS"} <= have:
        verdict = "not enough data (LCP and CLS are both needed)"
    elif all(r["rating"] == "good" for r in core):
        verdict = "PASSED" + ("" if "INP" in have else " (no INP data, which is normal for pages with few interactions)")
    else:
        verdict = "FAILED"
    failing = sorted([r for r in rows if r["rating"] != "good"], key=lambda r: (not r["core"], -r["over_by_percent"]))
    advice = []
    for r in failing:
        advice.append("%s is %s%% over the good line. Use the %s skill." % (r["metric"], r["over_by_percent"], NEXT[r["metric"].lower()]))
    if "lcp" in values and "ttfb" in values and values["lcp"] > 2500 and values["ttfb"] > 800:
        advice = [line for line in advice if not line.startswith("TTFB ")]
        advice.insert(0, "The server takes %d%% of the LCP time. Start with server-response-time, because no front end fix can win that back."
                      % round(values["ttfb"] / values["lcp"] * 100))
    if parts and values.get("lcp", 0) > 2500:
        worst = max(parts, key=parts.get)
        advice.append("Largest part of LCP for image pages: %s (%d ms)." % (worst, parts[worst]))
    if args.json:
        print(json.dumps({"scope": scope, "assessment": verdict, "metrics": rows, "advice": advice, "lcp_parts_ms": parts}, indent=2))
        return 0
    print("Core Web Vitals assessment: %s" % verdict)
    print("Data: %s" % scope)
    print()
    print("  %-5s %-10s %-18s %-12s %s" % ("", "p75", "rating", "good up to", "over by"))
    for r in rows:
        value = ("%.2f" % r["p75"]) if r["metric"] == "CLS" else ("%d ms" % r["p75"])
        good = ("%.1f" % r["good_up_to"]) if r["metric"] == "CLS" else ("%d ms" % r["good_up_to"])
        print("  %-5s %-10s %-18s %-12s %s" % (r["metric"], value, r["rating"], good,
                                              ("%d%%" % r["over_by_percent"]) if r["over_by_percent"] else "-"))
    print()
    if advice:
        print("What to do first")
        for n, line in enumerate(advice, 1):
            print("  %d. %s" % (n, line))
    else:
        print("Nothing to fix. Keep it this way with a performance budget.")
    print("TTFB and FCP are not Core Web Vitals. They explain a slow LCP.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
