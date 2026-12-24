"""Generate the full report and the Power BI build guide from the project's own numbers."""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
stats = json.load(open(os.path.join(BASE, "reports/stats.json")))
log = json.load(open(os.path.join(BASE, "data/cleaning_log.json")))
model = stats["model"]
audit = json.load(open(os.path.join(BASE, "reports/audit_vs_crawl.json")))
bayut = json.load(open(os.path.join(BASE, "reports/audit_bayut_2025.json")))

n = stats["n"]
f = lambda x: f"{round(x):,}"
areas = stats["areas"]
size_b = stats["size_buckets"]
comp = stats["compound"]
newc = stats["new_city"]

comp_prem = (comp["compound"]["median_ppm2"] / comp["non_compound"]["median_ppm2"] - 1) * 100
newc_diff = (newc["new_city"]["median_ppm2"] / newc["old_cairo"]["median_ppm2"] - 1) * 100

STEP_EN = {
    "buy listings only": "sale listings only",
    "apartments and studios only": "apartments and studios only",
    "with a numeric price and size": "with a numeric price and size",
    "Greater Cairo (Cairo, Giza, Qalyubia)": "Greater Cairo (Cairo, Giza, Qalyubia)",
    "plausibility bounds on size, price and price per m2": "plausibility bounds on size, price and price per m² (size 25-400 m², price per m² 4,000-250,000)",
    "drop duplicate listings": "duplicate listings removed",
}
steps = "\n".join(
    f"- {STEP_EN.get(s['step'], s['step'])}: {s['rows']:,} rows left"
    + (f" ({s['dropped']:,} dropped)" if s.get("dropped") else "")
    for s in log["steps"])

area_rows = "\n".join(
    f"| {a['area']} | {a['n']:,} | {f(a['median_ppm2'])} | {f(a['median_price'])} | {a['median_size']} |"
    for a in areas[:14])
size_rows = "\n".join(f"| {b['bucket']} | {b['n']:,} | {f(b['median_ppm2'])} |" for b in size_b)

audit_rows = "\n".join(
    f"| {a['area']} | {a['crawl_n']} | {f(a['crawl_median_ppm2'])} | {a['big_n']:,} | {f(a['big_median_ppm2'])} | {a['difference_pct']:+.0f}% |"
    for a in audit["areas"])

bayut_rows = "\n".join(
    f"| {k} | {v['n']:,} | {f(v['median_ppm2'])} |" for k, v in bayut["matched"].items())

report = f"""# Greater Cairo apartment market: asking prices

## The questions
What sets the price per square metre of an apartment in Greater Cairo? Is the area on its own enough to estimate it, or do size and property type matter too? And can we build a tool that estimates an apartment's price to a reasonable accuracy, and use it to compare listings against the market?

## Why this data
The first version of this project was built on 242 apartments I collected myself from RE/MAX Egypt. That sample was small and biased towards one brokerage's network, so I rebuilt the project on the largest real Egyptian listing dataset available. I reviewed six candidates on Kaggle and checked each one from outside (row count, columns, last update, licence and the underlying source):

| Dataset | Rows | Columns | Last update | Licence | Verdict |
|---|---|---|---|---|---|
| **waddahali/real-estate-listings** | **39,713** | 53 | March 2026 | CC BY-NC-SA 4.0 | **chosen**: newest and richest, site hierarchy (city/district/sub-area), coordinates, listing dates |
| hassankhaled21/egyptian-real-estate-listings | ~20,000 | 11 | August 2025 | CC BY-SA 4.0 | smaller, older, fewer columns |
| ameribrahim/real-estate-bayot-egypt | 50,000 | 10 | January 2025 | MIT | more rows but two years older, no site hierarchy, no dates, no coordinates |
| abdelwahabkamal/egypt-housing-prices | ~54,000 | 8 | 2021 | CC0 | much older, OLX, rent and sale mixed together |
| mohamedebrahim88/greater-cairo-real-estate-prices | 5,578 | 12 | December 2025 | CC BY 4.0 | smaller, pre-cleaned, no links or coordinates |
| zaherelsiddik/egypt-real-estate-prices-compounds-2026 | 1,000 + 97 | — | November 2026 | — | very small, most of its value in the compound tables |

The chosen dataset: **Egypt Real Estate Data 2026** by Waddah Ali, 39,713 listings collected from Property Finder Egypt in March 2026 (19,803 for sale and 19,910 for rent, 53 columns, coordinates on every listing). Licence **CC BY-NC-SA 4.0**: non-commercial use with attribution, noted here.

What that costs: the Bayut data is in fact larger (50,000 rows, 26,372 apartments after cleaning) but it is from January 2025, roughly 14 months older in a market that moved a lot, and its area names are inconsistent (compound names in the area column, and a median price per m² in Maadi of EGP 194,444, which is not a credible number). I used it as an independent check (below), not as the base.

## The data and the cleaning
From {log['raw_rows']:,} raw rows:
{steps}

**Result: {n:,} apartments for sale in Greater Cairo across {log['final_areas']} distinct area labels, {len(areas)} of which hold five or more listings (those are the areas analysed below), from {log['final_brokers']:,} brokerages. Listing dates run from {log['listed_date_range'][0]} to {log['listed_date_range'][1]}, and the collection date is March 2026.**

## Results

### 1) Price per m² by area (top 14 areas, areas with 5 or more apartments)
| Area | Apartments | Median price per m² (EGP) | Median price (EGP) | Median size (m²) |
|---|---|---|---|---|
{area_rows}

Across the whole sample the median price per m² is **EGP {f(stats['median_ppm2'])}/m²**, the median apartment price is **EGP {f(stats['median_price'])}**, and the median size is **{round(stats['median_size'])} m²**.

### 2) Price against size
| Size range (m²) | Apartments | Median price per m² (EGP) |
|---|---|---|
{size_rows}

Price per m² falls as size rises: from EGP {f(size_b[0]['median_ppm2'])}/m² for the smallest apartments (under 130 m²) to EGP {f(size_b[-1]['median_ppm2'])} for the largest (250-400 m²).

### 3) Compounds and the new cities
- Inside a compound: median **EGP {f(comp['compound']['median_ppm2'])}/m²** ({comp['compound']['n']:,} apartments) against **{f(comp['non_compound']['median_ppm2'])}** outside ({comp['non_compound']['n']:,}), a gap of **{comp_prem:+.0f}%**.
- New cities: **{f(newc['new_city']['median_ppm2'])}** EGP/m² ({newc['new_city']['n']:,} apartments) against **{f(newc['old_cairo']['median_ppm2'])}** in old Cairo ({newc['old_cairo']['n']:,}), a gap of **{newc_diff:+.0f}%**.

### 4) Who asks well above their area
**{round(stats['overpriced_share_1_25']*100)}%** of listings ask 25% or more above their area's median, and **{round(stats['underpriced_share_0_8']*100)}%** ask 20% or more below it.

## The model
- **Method:** ridge regression on `log(price per m²)` with area, log size, bedrooms, bathrooms and an in-compound flag, then a per-area calibration so the estimate at that area's median size equals its median price per m².
- **Evaluation:** 80/20 split ({model['train_rows']:,} train / {model['test_rows']:,} test) plus 5-fold CV to choose alpha ({model['ridge_alpha']}).
- **On data it has not seen:** median error **{model['model_test']['median_ape']}%**, mean absolute error **EGP {f(model['model_test']['mae_ppm2'])}/m²**, median absolute error **EGP {f(model['model_test']['median_abs_error_ppm2'])}/m²**.
- **Baseline (the area's median price per m² alone):** median error **{model['baseline_test']['median_ape']}%** and mean absolute error **EGP {f(model['baseline_test']['mae_ppm2'])}/m²**.
- **The honest reading:** the gap between the model and the baseline is very small ({model['model_test']['median_ape']}% versus {model['baseline_test']['median_ape']}%). Across 6,937 apartments, **the area alone explains most of the price**, and size and compound add a thin margin. That is a result, not a defect in the model: price per m² in Cairo is set mainly by location.
- **What moves the price:** for every 10% more size, price per m² falls by about **{abs(model['size_effect_plus_10pct']):.1f}%**. A compound adds about **{model['compound_premium_pct']:.1f}%** once area is controlled for (the raw descriptive gap is {comp_prem:+.0f}%).
- **For a 150 m² apartment:** the typical estimate is off by about **EGP {f(model['example_150m2_egp_error'])}** (baseline: {f(model['baseline_150m2_egp_error'])}). That is why the dashboard shows a range rather than a single number.

## Audit: does my small crawl agree with the market?
I collected 242 apartments from RE/MAX Egypt myself in December 2026 (every sale listing on the site, not a sample), and compared them with the large dataset in the same areas:

| Area | My crawl | Median price per m² (crawl) | Dataset apartments | Median price per m² (dataset) | Difference |
|---|---|---|---|---|---|
{audit_rows}

- **New Cairo and Heliopolis agree almost exactly** ({audit['areas'][2]['difference_pct']:+.0f}% and {audit['areas'][3]['difference_pct']:+.0f}%), which is the strongest evidence the numbers are sound.
- **Sheikh Zayed differs a lot** ({audit['areas'][0]['difference_pct']:+.0f}%): my crawl labels the area "Sheikh Zayed" and mixes older apartments with compounds, while the dataset keeps "Sheikh Zayed Compounds" as its own area containing the expensive apartments. The gap comes from how areas are drawn, not from the market.
- The other differences rest on small counts (Nasr City 8 apartments in my crawl, Shorouk 5), so they prove nothing.

**Second independent check:** the Bayut dataset from January 2025 ({bayut['clean_rows']:,} apartments after cleaning) gives a median price per m² of EGP {f(bayut['median_ppm2'])} and a median size of {bayut['median_size']} m², against EGP {f(stats['median_ppm2'])} and {round(stats['median_size'])} m² here in March 2026. The same level, and the small difference is expected across a full year and different coverage.

| Area | Bayut 2025 apartments | Median price per m² |
|---|---|---|
{bayut_rows}

## Limitations
1. **Asking prices, not transactions.** The Property Finder data is asking prices with a negotiating margin that is not measured here.
2. **Licence CC BY-NC-SA 4.0**, meaning non-commercial use with attribution and share-alike. This is a personal portfolio project with no commercial use.
3. **One point in time** (March 2026), though every row carries a listing date, so a trend analysis is possible later.
4. **Areas are uneven:** some hold thousands of apartments and some a few dozen. Areas with fewer than 8 apartments are not in the model.
5. **Price per m² in the dataset is not the developer's own figure**; I computed it (price ÷ size), so any error in size carries into the price.
6. **My small crawl (242) is not a random sample** from a single network, so the audit comparison is indicative.

## Files
- `data/clean_apartments.csv` - the clean data ({n:,} rows).
- `data/cleaning_log.json` - the cleaning steps with their row counts.
- `data/audit_remax_crawl.csv` - my small crawl (242 rows), kept for the comparison.
- `reports/audit_vs_crawl.json` and `reports/audit_bayut_2025.json` - the audit numbers.
- `charts/` - the charts. `web/index.html` - the dashboard. `powerbi/` - Power BI files and the build guide.
- `src/` - all the code (collection, cleaning, analysis, model, generation).
"""

os.makedirs(os.path.join(BASE, "reports"), exist_ok=True)
open(os.path.join(BASE, "reports/report.md"), "w", encoding="utf-8").write(report)

guide = f"""# Power BI dashboard build guide

Files: `eg_apartments_fact.csv` ({n:,} rows) and `eg_apartments_dim_area.csv` ({len(areas)} areas). Both are UTF-8.

## 1) Import
1. Power BI Desktop -> **Get data** -> **Text/CSV** -> `eg_apartments_fact.csv` -> **Load**.
2. Repeat with `eg_apartments_dim_area.csv`.
3. In **Model view**, drag `dim_area[area]` onto `fact[area]` -> a **one to many** relationship from dim to fact.

## 2) Column formatting
- `price_egp`, `price_per_m2`: Decimal number, two places.
- `size_m2`, `bedrooms`, `bathrooms`: Whole number.
- `collected_date`: Date.
- `is_compound`, `is_new_city`: Whole number (0/1) for filters.
- `url`: Web URL.

## 3) Measures
```DAX
Apartments = COUNTROWS ( fact )

Median price per m2 = MEDIAN ( fact[price_per_m2] )

Average price per m2 = AVERAGE ( fact[price_per_m2] )

Median apartment price = MEDIAN ( fact[price_egp] )

Median size = MEDIAN ( fact[size_m2] )

Share of apartments in a compound =
DIVIDE ( CALCULATE ( COUNTROWS ( fact ), fact[is_compound] = 1 ), COUNTROWS ( fact ) )

Price per m2 inside a compound = CALCULATE ( [Median price per m2], fact[is_compound] = 1 )

Price per m2 outside a compound = CALCULATE ( [Median price per m2], fact[is_compound] = 0 )

Compound premium % =
DIVIDE ( [Price per m2 inside a compound] - [Price per m2 outside a compound], [Price per m2 outside a compound] )

Gap to the area median % =
DIVIDE ( [Median price per m2], CALCULATE ( [Median price per m2], ALLEXCEPT ( fact, fact[area] ) ) ) - 1

Estimated price for a 150 m2 apartment = [Median price per m2] * 150
```

## 4) The ten visuals
| # | Type | Fields | Title |
|---|---|---|---|
| 1-4 | Cards | `[Apartments]`, `[Median price per m2]`, `[Median apartment price]`, `[Share of apartments in a compound]` | Key figures |
| 5 | Clustered bar (horizontal) | Axis: `dim_area[area]` (Top N 12 filter) / Values: `[Median price per m2]` | Most expensive areas |
| 6 | Scatter | X: `fact[size_m2]` / Y: `fact[price_egp]` / Details: `fact[listing_id]` | Price against size |
| 7 | Column | Axis: `fact[is_compound]` / Values: `[Median price per m2]` | Compound against standalone |
| 8 | Histogram | Axis: `fact[price_per_m2]` (Buckets) / Values: `[Apartments]` | Price per m² distribution |
| 9 | Table | `fact[area]`, `[Apartments]`, `[Median price per m2]`, `[Gap to the area median %]` | Priciest against the sample |
| 10 | Slicers | `dim_area[area]`, `fact[is_compound]`, `fact[size_m2]` | Filters |

## 5) Final touches
- Cards: Display units = None, decimals = 0.
- Visual 5: Data labels on, sorted descending.
- Visual 9: conditional formatting on `[Gap to the area median %]`.
- Save as `eg_apartments_dashboard.pbix`.

## 6) Numbers to check against
- Apartments: **{n:,}**
- Median price per m²: **EGP {f(stats['median_ppm2'])}**
- Median apartment price: **EGP {f(stats['median_price'])}**
- Share in a compound: **{round(comp['compound']['n'] / n * 100)}%**

If your figures differ, the relationship between the two tables or a filter is off.
"""
open(os.path.join(BASE, "powerbi/build_guide.md"), "w", encoding="utf-8").write(guide)
print("report", len(report), "guide", len(guide))
