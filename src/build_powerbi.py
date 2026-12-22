import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Build the Power BI import files (a small star schema) from the clean dataset."""
import csv
import json
import os
import statistics as st
from collections import defaultdict

BASE = "/workspace/eg-housing"
OUT = os.path.join(BASE, "powerbi")
os.makedirs(OUT, exist_ok=True)

rows = []
with open(os.path.join(BASE, "data/clean_apartments.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append(r)

fact_cols = ["listing_id", "area", "governorate", "is_compound", "is_new_city", "bedrooms",
             "bathrooms", "size_m2", "price_egp", "price_per_m2", "collected_date", "agent_office", "url"]

with open(os.path.join(OUT, "eg_apartments_fact.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(fact_cols)
    for r in rows:
        w.writerow([r["listing_id"], r["area"], r["governorate"], r["is_compound"], r["is_new_city"],
                    r["bedrooms"], r["bathrooms"], r["size_m2"], r["price_egp"], r["price_per_m2"],
                    r["collected_at"], r["agent_office"], r["url"]])

by_area = defaultdict(list)
for r in rows:
    by_area[r["area"]].append(r)

with open(os.path.join(OUT, "eg_apartments_dim_area.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["area", "governorate", "is_new_city", "listings", "median_ppm2", "median_size_m2"])
    for a, rs in sorted(by_area.items()):
        w.writerow([a, rs[0]["governorate"], rs[0]["is_new_city"], len(rs),
                    round(st.median(float(x["price_per_m2"]) for x in rs)),
                    round(st.median(float(x["size_m2"]) for x in rs))])

print("fact rows", len(rows), "dim areas", len(by_area))
print(sorted(os.listdir(OUT)))
