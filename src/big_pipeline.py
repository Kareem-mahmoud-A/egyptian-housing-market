"""Rebuild the project on the largest legitimate Egyptian listing dataset (Kaggle).

Source: Kaggle dataset waddahali/real-estate-listings ("Egypt Real Estate Data 2026"),
39,713 listings scraped from Property Finder Egypt in March 2026, CC BY-NC-SA 4.0.

Outputs the same files the rest of the project consumes:
  data/clean_apartments.csv, data/cleaning_log.json, reports/stats.json,
  data/model_web.json, charts/*.png
and keeps the RE/MAX crawl comparison in reports/audit_vs_crawl.json
"""
import csv
import json
import os
import re
import statistics as st
from collections import Counter

import pandas as pd

import calibrated
import pipeline

BASE = "/workspace/eg-housing"
SRC = os.path.join(BASE, "kaggle/waddahali/propertyfinder.csv")
GOVS = {"Cairo", "Giza", "Qalyubia"}
NEW_CITIES = {
    "New Cairo City", "6th of October City", "Sheikh Zayed City", "Madinaty", "El Shorouk City",
    "New Capital City", "Mostakbal City", "Al Rehab", "Obour", "Badr City", "New Heliopolis",
    "New Alamein", "North Coast",
}


def to_num(x):
    try:
        if pd.isna(x):
            return None
        return float(str(x).replace(",", "").split()[0])
    except Exception:
        return None


def main():
    df = pd.read_csv(SRC, low_memory=False)
    total = len(df)
    log = {"source": "kaggle waddahali/real-estate-listings (Property Finder Egypt, March 2026)",
           "raw_rows": total, "steps": []}

    df = df[df["category"] == "buy"]
    log["steps"].append({"step": "buy listings only", "rows": len(df)})

    df = df[df["property_type"].isin(["Apartment", "Studio"])]
    log["steps"].append({"step": "apartments and studios only", "rows": len(df)})

    df["price_egp"] = pd.to_numeric(df["price_egp"], errors="coerce")
    df["size_m2"] = pd.to_numeric(df["area_value"], errors="coerce")
    sqft = df["area_unit"].astype(str).str.lower().eq("sqft")
    df.loc[sqft, "size_m2"] = df.loc[sqft, "size_m2"] * 0.092903
    df = df[df["price_egp"].notna() & df["size_m2"].notna()]
    log["steps"].append({"step": "with a numeric price and size", "rows": len(df)})

    df = df[df["city"].isin(GOVS)]
    log["steps"].append({"step": "Greater Cairo (Cairo, Giza, Qalyubia)", "rows": len(df)})

    before = len(df)
    df = df[(df["size_m2"] >= 25) & (df["size_m2"] <= 400)
            & (df["price_egp"] >= 500_000) & (df["price_egp"] <= 200_000_000)]
    df = df[(df["price_egp"] / df["size_m2"] >= 4_000) & (df["price_egp"] / df["size_m2"] <= 250_000)]
    log["steps"].append({"step": "plausibility bounds on size, price and price per m2",
                         "dropped": before - len(df), "rows": len(df)})

    before = len(df)
    df = df.drop_duplicates(subset=["listing_id"])
    df = df.drop_duplicates(subset=["district", "size_m2", "price_egp", "bedrooms"])
    log["steps"].append({"step": "drop duplicate listings", "dropped": before - len(df), "rows": len(df)})

    rows = []
    for r in df.itertuples(index=False):
        district = (r.district if isinstance(r.district, str) and r.district else None)
        town = (r.town if isinstance(r.town, str) and r.town else None)
        area = district or town or r.city
        loc = " ".join(str(x) for x in (r.subdistrict, r.location_full, r.title) if isinstance(x, str)).lower()
        compound = 1 if ("compound" in loc or "كمبوند" in loc) else 0
        rows.append({
            "listing_id": r.listing_id,
            "source": "kaggle:waddahali/real-estate-listings",
            "url": r.detail_url,
            "title": re.sub(r"\s+", " ", str(r.title))[:200],
            "area": area,
            "governorate": r.city,
            "compound": "Compound" if compound else "",
            "is_compound": compound,
            "is_new_city": 1 if (town in NEW_CITIES or area in NEW_CITIES) else 0,
            "property_type": "Apartment",
            "bedrooms": to_num(r.bedrooms),
            "bathrooms": to_num(r.bathrooms),
            "size_m2": round(float(r.size_m2), 1),
            "price_egp": float(r.price_egp),
            "price_per_m2": round(float(r.price_egp) / float(r.size_m2), 1),
            "agent_office": str(r.broker_name) if isinstance(r.broker_name, str) else "",
            "collected_at": str(r.scraped_at)[:10],
            "listed_date": str(r.listed_date)[:10],
            "description": str(r.description)[:400] if isinstance(r.description, str) else "",
        })

    log["final_rows"] = len(rows)
    log["final_areas"] = len({r["area"] for r in rows})
    log["final_brokers"] = len({r["agent_office"] for r in rows})
    log["listed_date_range"] = [min(r["listed_date"] for r in rows), max(r["listed_date"] for r in rows)]
    json.dump(log, open(os.path.join(BASE, "data/cleaning_log.json"), "w"), ensure_ascii=False, indent=1)

    # keep the previous (RE/MAX crawl) clean file as the audit baseline before overwriting
    cur = os.path.join(BASE, "data/clean_apartments.csv")
    audit_path = os.path.join(BASE, "data/audit_remax_crawl.csv")
    if os.path.exists(cur) and not os.path.exists(audit_path):
        with open(cur, "rb") as f, open(audit_path, "wb") as g:
            g.write(f.read())

    pipeline.write_csv(rows, cur)

    stats = pipeline.analyse(rows)
    model, web = calibrated.calibrated_model(rows)
    stats["model"] = model
    stats["source"] = log["source"]
    stats["listed_date_range"] = log["listed_date_range"]
    json.dump(stats, open(os.path.join(BASE, "reports/stats.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(web, open(os.path.join(BASE, "data/model_web.json"), "w"), ensure_ascii=False, indent=1)
    pipeline.charts(rows, stats, os.path.join(BASE, "charts"))

    print(json.dumps({"rows": len(rows), "areas": len(stats["areas"]),
                      "median_ppm2": stats["median_ppm2"], "median_price": stats["median_price"],
                      "median_size": stats["median_size"],
                      "model": model["model_test"], "baseline": model["baseline_test"]}, ensure_ascii=False, indent=1))
    print("CLEANING", json.dumps(log["steps"], ensure_ascii=False))


if __name__ == "__main__":
    main()
