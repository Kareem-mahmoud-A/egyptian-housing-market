"""Audit: compare our own RE/MAX crawl with the Kaggle/Property Finder dataset, area by area."""
import csv
import json
import os
import statistics as st

BASE = "/workspace/eg-housing"

MATCH = {
    "Sheikh Zayed": ["sheikh zayed"],
    "6th of October": ["6th of october", "october"],
    "New Cairo": ["new cairo", "5th settlement", "fifth settlement"],
    "Heliopolis": ["heliopolis", "heliopol"],
    "Nasr City": ["nasr city"],
    "El Shorouk": ["shorouk"],
    "Cairo": [],
    "Zamalek": ["zamalek"],
    "Madinaty": ["madinaty"],
    "Nasr city": ["nasr city"],
}


def med(xs):
    return round(st.median(xs)) if xs else None


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


crawl = load(os.path.join(BASE, "data/audit_remax_crawl.csv"))
big = load(os.path.join(BASE, "data/clean_apartments.csv"))

out = {"crawl_rows": len(crawl), "big_rows": len(big), "areas": []}

crawl_by_area = {}
for r in crawl:
    crawl_by_area.setdefault(r["area"], []).append(float(r["price_per_m2"]))

for area, vals in sorted(crawl_by_area.items(), key=lambda kv: -len(kv[1])):
    keys = MATCH.get(area)
    if not keys:
        continue
    big_vals = [float(r["price_per_m2"]) for r in big
                if any(k in r["area"].lower() for k in keys)]
    if not big_vals:
        continue
    cm, bm = med(vals), med(big_vals)
    out["areas"].append({
        "area": area, "crawl_n": len(vals), "crawl_median_ppm2": cm,
        "big_n": len(big_vals), "big_median_ppm2": bm,
        "difference_pct": round((bm / cm - 1) * 100, 1) if cm and bm else None,
    })

out["crawl_median_ppm2"] = med([float(r["price_per_m2"]) for r in crawl])
out["big_median_ppm2"] = med([float(r["price_per_m2"]) for r in big])
json.dump(out, open(os.path.join(BASE, "reports/audit_vs_crawl.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
