# Greater Cairo apartment market — asking prices (2026)

A data analysis of **6,937 apartments for sale** in Greater Cairo, built on the largest recent listing-level Egyptian dataset available (39,713 Property Finder Egypt listings), together with an **independent audit** on 242 apartments I collected myself from RE/MAX Egypt and a second check on 26,372 apartments from Bayut (2025).

![The price dashboard: filters and median price per square metre by area.](https://kareem-mahmoud-a.github.io/shot-housing.png)

*The interactive price dashboard.*

**Interactive dashboard:** open `dashboard/index.html` (or `web/index.html`). It runs with no server and needs internet only to load Chart.js from a CDN.

## The questions
1. What is the median price per square metre in each Greater Cairo area?
2. How does price change with size?
3. How much do compounds and the new cities add?
4. Who is asking far above their area's median?
5. Can we estimate price per m² from area, size and features? How accurate is it, and does the model beat "the area median"?

## Key results
| Metric | Value |
|---|---|
| Apartments (after cleaning) | **6,937** |
| Areas | **236** distinct area labels, of which **99** hold 5 or more listings (those are the areas analysed) |
| Median price per m² | **EGP 49,383/m²** |
| Median apartment price | **EGP 7,000,000** |
| Median size | **154 m²** |

- **Most expensive areas:** Uptown Cairo EGP 98,000/m² (n=59), North Investors Area 96,113 (68), New Zayed City 72,576 (231), Hyde Park 71,034 (179), Cairo Alexandria Desert Road 69,751 (70).
- **Price per m² falls as size rises:** EGP 61,628/m² below 90 m², 46,727 at 130-180 m², 45,317 at 180-250 m².
- **Compound premium:** 53,121 versus 43,491 EGP/m², i.e. **+22%**.
- **New cities are clearly dearer:** 53,500 versus 38,784 in old Cairo, **+38%**.
- **26.6%** of listings ask 25% or more above their area's median, and **26%** ask 20% or more below it.

## The data: source and selection
I reviewed six Egyptian datasets on Kaggle and checked each one from outside (row count, columns, last update, licence and where the data came from):

| Dataset | Rows | Columns | Updated | Licence | Verdict |
|---|---|---|---|---|---|
| **waddahali/real-estate-listings** | **39,713** | 53 | March 2026 | CC BY-NC-SA 4.0 | **chosen** |
| hassankhaled21/egyptian-real-estate-listings | ~20,000 | 11 | August 2025 | CC BY-SA 4.0 | smaller and older |
| ameribrahim/real-estate-bayot-egypt | 50,000 | 10 | January 2025 | MIT | more rows, two years older, no site hierarchy and no dates |
| abdelwahabkamal/egypt-housing-prices | ~54,000 | 8 | 2021 | CC0 | much older, OLX, rent and sale mixed together |
| mohamedebrahim88/greater-cairo-real-estate-prices | 5,578 | 12 | December 2025 | CC BY 4.0 | smaller and pre-cleaned |
| zaherelsiddik/egypt-real-estate-prices-compounds-2026 | 1,000 + 97 | — | November 2026 | — | very small |

- **Chosen:** Egypt Real Estate Data 2026 (Waddah Ali), 39,713 listings from Property Finder Egypt, March 2026, 53 columns, coordinates on every listing, a site hierarchy (city → district → sub-area → compound) and listing dates from 2024-05 to 2026-03.
- **Licence:** CC BY-NC-SA 4.0, non-commercial use with attribution. This is a personal portfolio project with no commercial use.
- **Why not the biggest one:** the Bayut dataset is larger (50,000 rows, 26,372 apartments after cleaning) but it is from January 2025 and its area names are inconsistent (compound names sitting in the area column, and a median price per m² in Maadi of EGP 194,444, which is not credible). I used it as an independent check, not as the base.
- **My own small crawl:** 242 apartments from RE/MAX Egypt (every sale listing on the site, December 2026), kept in `data/audit_remax_crawl.csv` and used in the audit section.

## Cleaning
| Step | Rows |
|---|---|
| Raw data | 39,713 |
| Sale listings only | 19,803 |
| Apartments and studios only | 10,509 |
| With a numeric price and size | 10,509 |
| Cairo, Giza and Qalyubia | 9,078 |
| Plausibility bounds (size 25-400 m², price per m² 4,000-250,000) | 8,215 (863 dropped) |
| Duplicates removed | **6,937** (1,278 dropped) |

Every step and its row count is in `data/cleaning_log.json`.

## The model
- **Method:** ridge regression on `log(price per m²)` with area, log size, bedrooms, bathrooms and an in-compound flag. Each area is then calibrated so the estimate at that area's median size equals its observed median price per m².
- **Evaluation:** 80/20 split (5,227 train / 1,307 test) plus 5-fold CV to pick alpha.
- **On data it has not seen:** median error **23.3%**, mean absolute error **EGP 16,983/m²**, median absolute error **EGP 11,859/m²**.
- **Baseline (the area's median price per m² on its own):** median error **23.5%** and mean absolute error **EGP 17,513/m²**.
- **The honest reading:** the gap between the model and the baseline is **small** (23.3% versus 23.5%). Across 6,937 apartments, **location on its own explains most of the price per m²**, and size and compound add only a thin margin. That is a finding, not a flaw in the code: anyone claiming a model that predicts Cairo property prices to high accuracy is overstating it.
- **What moves the price:** +10% in size gives **-2.4%** in price per m²; a compound adds **+44.8%** once area is controlled for (the raw gap is +22%).
- **For a 150 m² apartment:** the typical estimate is off by about **EGP 2.55 million**, which is why the dashboard shows a range rather than a single number.

## Audit: does my small crawl agree with the market?
242 apartments from my own crawl (December 2026) against the large dataset in the same areas:

| Area | My crawl | Median price per m² | Dataset | Median price per m² | Difference |
|---|---|---|---|---|---|
| Sheikh Zayed | 106 | 36,000 | 658 | 60,987 | +69% |
| 6 October | 61 | 37,079 | 518 | 46,419 | +25% |
| New Cairo | 33 | 57,143 | 2,100 | 58,494 | +2% |
| Heliopolis | 17 | 40,134 | 25 | 40,714 | +1% |
| Nasr City | 8 | 34,333 | 21 | 23,125 | -33% |
| Shorouk | 5 | 31,250 | 138 | 42,164 | +35% |

- **New Cairo and Heliopolis agree almost exactly** (+2% and +1%), and that is the strongest evidence the numbers are sound.
- **Sheikh Zayed differs a lot** (+69%) because of how areas are drawn: my crawl mixes older apartments and compounds under the single name "Sheikh Zayed", while the dataset keeps "Sheikh Zayed Compounds" as its own area.
- Where my counts are small (Nasr City 8, Shorouk 5) the differences prove nothing.

**Third independent check (Bayut, January 2025):** 26,372 apartments after cleaning, a median price per m² of EGP 51,912 and a median size of 150 m², the same level as my results (EGP 49,383 and 154 m²), with a small difference that is expected given a different year and different coverage.

## Files
```
data/clean_apartments.csv        the clean data (6,937 rows)
data/cleaning_log.json           cleaning steps and their row counts
data/audit_remax_crawl.csv       my small crawl (242 rows) for the comparison
data/model_web.json              model coefficients for the dashboard
reports/report.md                the full report
reports/stats.json               every number
reports/audit_vs_crawl.json      RE/MAX comparison numbers
reports/audit_bayut_2025.json    Bayut comparison numbers
src/big_pipeline.py              cleaning + analysis + model on the large dataset
src/scrape_remax.py, scrape_details.py, dom.py   my own crawl (242 apartments)
src/pipeline.py, calibrated.py   shared analysis and model
src/audit.py, audit_bayut.py     the audits
src/build_web.py, build_powerbi.py, write_report.py, make_mock.py, make_charts.py
charts/*.png                     the charts
web/index.html, dashboard/       the interactive dashboard (ready for GitHub Pages)
powerbi/                         import files + build guide + dashboard mock
kaggle/waddahali/propertyfinder.csv  the raw dataset (72MB, not in the repo: download it with the command below)
```

## Running it
```bash
python3 src/big_pipeline.py    # cleaning + analysis + model + charts on the large dataset
python3 src/build_web.py       # generates web/data.js
python3 src/make_charts.py     # redraws charts/*.png from data/clean_apartments.csv
python3 src/build_powerbi.py   # Power BI files
python3 src/audit.py && python3 src/audit_bayut.py
python3 src/write_report.py && python3 src/make_mock.py
```
Needs `pandas` and `matplotlib`. My own crawl (optional): `python3 src/scrape_remax.py 1 100` then `python3 src/scrape_details.py refs.txt`.

## Power BI
`powerbi/eg_apartments_fact.csv` and `powerbi/eg_apartments_dim_area.csv` import as a star schema. The guide with the measures (DAX) and the ten visuals is in `powerbi/build_guide.md`, and the target page looks like `powerbi/dashboard_mock.png`.

## Limitations
1. **Asking prices, not transactions.**
2. **Licence CC BY-NC-SA 4.0:** non-commercial, with attribution.
3. **A single snapshot** (March 2026); listing dates exist, but the analysis is not a time series.
4. **Areas are uneven**; areas with fewer than 8 apartments are not in the model.
5. **Price per m² is computed here** (price ÷ size), so any error in size carries into the price.
6. **My small crawl is not a random sample**, so the audit comparison is indicative.
