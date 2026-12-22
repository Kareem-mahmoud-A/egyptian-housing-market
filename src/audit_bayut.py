"""Second audit: a 50k Bayut Egypt sample (Kaggle ameribrahim, January 2025) as an independent check."""
import json
import os
import re
import statistics as st

import pandas as pd

BASE = "/workspace/eg-housing"
SRC = os.path.join(BASE, "kaggle/amer/real_estate_data_bayut_full.csv")
GOVS = {"Cairo", "Giza", "Qalyubia"}


def num(x):
    if pd.isna(x):
        return None
    m = re.search(r"[\d,]+(?:\.\d+)?", str(x))
    return float(m.group(0).replace(",", "")) if m else None


def main():
    df = pd.read_csv(SRC, low_memory=False)
    out = {"raw_rows": len(df), "steps": []}
    df["price_egp"] = df["price"].map(num)
    df["size_m2"] = df["area"].map(num)
    df = df[df["type"].astype(str).str.strip().eq("Apartment")]
    out["steps"].append({"step": "apartments only", "rows": len(df)})
    df = df[df["price_egp"].notna() & df["size_m2"].notna()]
    out["steps"].append({"step": "with price and area", "rows": len(df)})

    loc = df["location"].astype(str).str.split(",").str[-1].str.strip()
    df = df.assign(gov=loc)
    df = df[df["gov"].isin(GOVS)]
    out["steps"].append({"step": "Greater Cairo", "rows": len(df)})

    df = df[(df["size_m2"] >= 25) & (df["size_m2"] <= 400)
            & (df["price_egp"] >= 500_000) & (df["price_egp"] <= 200_000_000)]
    df["ppm2"] = df["price_egp"] / df["size_m2"]
    df = df[(df["ppm2"] >= 4_000) & (df["ppm2"] <= 250_000)]
    out["steps"].append({"step": "plausibility bounds", "rows": len(df)})

    out["clean_rows"] = len(df)
    out["median_ppm2"] = round(st.median(df["ppm2"]))
    out["median_price"] = round(st.median(df["price_egp"]))
    out["median_size"] = round(st.median(df["size_m2"]))

    df["area"] = df["location"].astype(str).str.split(",").str[0].str.strip()
    by = {}
    for a, g in df.groupby("area"):
        if len(g) >= 20:
            by[a] = {"n": int(len(g)), "median_ppm2": round(st.median(g["ppm2"]))}
    out["top_areas"] = dict(sorted(by.items(), key=lambda kv: -kv[1]["median_ppm2"])[:10])

    # same six areas as the crawl audit
    keys = {"Sheikh Zayed": "sheikh zayed", "6th of October": "6th of october", "New Cairo": "new cairo",
            "Heliopolis": "heliopolis", "Nasr City": "nasr city", "El Shorouk": "shorouk"}
    out["matched"] = {}
    for label, k in keys.items():
        vals = [v for a, g in df.groupby("area") if k in str(a).lower() for v in g["ppm2"]]
        if vals:
            out["matched"][label] = {"n": len(vals), "median_ppm2": round(st.median(vals))}

    json.dump(out, open(os.path.join(BASE, "reports/audit_bayut_2025.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:1800])


if __name__ == "__main__":
    main()
