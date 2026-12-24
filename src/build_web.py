import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Generate web/data.js (the dataset and model the dashboard reads) from the clean CSV."""
import csv
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
with open(os.path.join(BASE, "data/clean_apartments.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        try:
            rows.append({
                "a": r["area"],
                "s": round(float(r["size_m2"])),
                "p": round(float(r["price_egp"])),
                "b": (int(float(r["bedrooms"])) if r["bedrooms"].replace(".", "", 1).isdigit() else None),
                "c": int(r["is_compound"]),
            })
        except ValueError:
            continue

model = json.load(open(os.path.join(BASE, "data/model_web.json")))
stats = json.load(open(os.path.join(BASE, "reports/stats.json")))
payload = {
    "generated": "2026-12-22",
    "source": "kaggle:waddahali/real-estate-listings",
    "listings": rows,
    "model": model,
    "stats": {
        "n": stats["n"],
        "median_price": stats["median_price"],
        "median_ppm2": stats["median_ppm2"],
        "median_size": stats["median_size"],
        "areas": stats["areas"],
        "compound": stats["compound"],
        "new_city": stats["new_city"],
        "size_buckets": stats["size_buckets"],
        "model": stats["model"],
    },
}
os.makedirs(os.path.join(BASE, "web"), exist_ok=True)
with open(os.path.join(BASE, "web/data.js"), "w", encoding="utf-8") as f:
    f.write("window.DATA = ")
    json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")
print("rows", len(rows), "bytes", os.path.getsize(os.path.join(BASE, "web/data.js")))
