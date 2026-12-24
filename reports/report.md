# Greater Cairo apartment market: asking prices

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
From 39,713 raw rows:
- sale listings only: 19,803 rows left
- apartments and studios only: 10,509 rows left
- with a numeric price and size: 10,509 rows left
- Greater Cairo (Cairo, Giza, Qalyubia): 9,078 rows left
- plausibility bounds on size, price and price per m² (size 25-400 m², price per m² 4,000-250,000): 8,215 rows left (863 dropped)
- duplicate listings removed: 6,937 rows left (1,278 dropped)

**Result: 6,937 apartments for sale in Greater Cairo across 236 distinct area labels, 99 of which hold five or more listings (those are the areas analysed below), from 519 brokerages. Listing dates run from 2024-05-19 to 2026-03-04, and the collection date is March 2026.**

## Results

### 1) Price per m² by area (top 14 areas, areas with 5 or more apartments)
| Area | Apartments | Median price per m² (EGP) | Median price (EGP) | Median size (m²) |
|---|---|---|---|---|
| Uptown Cairo | 59 | 98,000 | 16,400,000 | 179 |
| North Investors Area | 68 | 96,113 | 14,150,000 | 176 |
| New Zayed City | 231 | 72,576 | 9,000,000 | 135 |
| Hyde Park | 179 | 71,034 | 10,200,000 | 147 |
| Cairo Alexandria Desert Road | 70 | 69,751 | 12,378,600 | 188 |
| South Dahshur Link | 70 | 64,820 | 8,660,000 | 154 |
| South Investors Area | 128 | 63,754 | 9,000,000 | 150 |
| Sheikh Zayed Compounds | 652 | 61,451 | 7,250,000 | 144 |
| Tag Sultan | 13 | 61,111 | 9,500,000 | 160 |
| Green Belt | 6 | 60,946 | 8,542,732 | 145 |
| Mohamed Mazhar St. | 5 | 60,377 | 18,000,000 | 270 |
| Garden Residence | 5 | 58,801 | 9,000,000 | 192 |
| The 5th Settlement | 2,100 | 58,494 | 9,000,000 | 160 |
| Al Rehab | 49 | 55,556 | 7,000,000 | 121 |

Across the whole sample the median price per m² is **EGP 49,383/m²**, the median apartment price is **EGP 7,000,000**, and the median size is **154 m²**.

### 2) Price against size
| Size range (m²) | Apartments | Median price per m² (EGP) |
|---|---|---|
| 25-90 | 609 | 61,628 |
| 90-130 | 1,281 | 53,719 |
| 130-180 | 3,112 | 46,727 |
| 180-250 | 1,636 | 45,317 |
| 250-400 | 291 | 45,370 |

Price per m² falls as size rises: from EGP 61,628/m² for the smallest apartments (under 130 m²) to EGP 45,370 for the largest (250-400 m²).

### 3) Compounds and the new cities
- Inside a compound: median **EGP 53,121/m²** (3,883 apartments) against **43,491** outside (3,054), a gap of **+22%**.
- New cities: **53,500** EGP/m² (4,875 apartments) against **38,784** in old Cairo (2,062), a gap of **+38%**.

### 4) Who asks well above their area
**27%** of listings ask 25% or more above their area's median, and **26%** ask 20% or more below it.

## The model
- **Method:** ridge regression on `log(price per m²)` with area, log size, bedrooms, bathrooms and an in-compound flag, then a per-area calibration so the estimate at that area's median size equals its median price per m².
- **Evaluation:** 80/20 split (5,227 train / 1,307 test) plus 5-fold CV to choose alpha (0.03).
- **On data it has not seen:** median error **23.3%**, mean absolute error **EGP 16,983/m²**, median absolute error **EGP 11,859/m²**.
- **Baseline (the area's median price per m² alone):** median error **23.5%** and mean absolute error **EGP 17,513/m²**.
- **The honest reading:** the gap between the model and the baseline is very small (23.3% versus 23.5%). Across 6,937 apartments, **the area alone explains most of the price**, and size and compound add a thin margin. That is a result, not a defect in the model: price per m² in Cairo is set mainly by location.
- **What moves the price:** for every 10% more size, price per m² falls by about **2.4%**. A compound adds about **44.8%** once area is controlled for (the raw descriptive gap is +22%).
- **For a 150 m² apartment:** the typical estimate is off by about **EGP 2,547,450** (baseline: 2,626,950). That is why the dashboard shows a range rather than a single number.

## Audit: does my small crawl agree with the market?
I collected 242 apartments from RE/MAX Egypt myself in December 2026 (every sale listing on the site, not a sample), and compared them with the large dataset in the same areas:

| Area | My crawl | Median price per m² (crawl) | Dataset apartments | Median price per m² (dataset) | Difference |
|---|---|---|---|---|---|
| Sheikh Zayed | 106 | 36,000 | 658 | 60,987 | +69% |
| 6th of October | 61 | 37,079 | 518 | 46,419 | +25% |
| New Cairo | 33 | 57,143 | 2,100 | 58,494 | +2% |
| Heliopolis | 17 | 40,134 | 25 | 40,714 | +1% |
| Nasr City | 8 | 34,333 | 21 | 23,125 | -33% |
| El Shorouk | 5 | 31,250 | 138 | 42,164 | +35% |
| Zamalek | 1 | 41,284 | 2 | 94,183 | +128% |

- **New Cairo and Heliopolis agree almost exactly** (+2% and +1%), which is the strongest evidence the numbers are sound.
- **Sheikh Zayed differs a lot** (+69%): my crawl labels the area "Sheikh Zayed" and mixes older apartments with compounds, while the dataset keeps "Sheikh Zayed Compounds" as its own area containing the expensive apartments. The gap comes from how areas are drawn, not from the market.
- The other differences rest on small counts (Nasr City 8 apartments in my crawl, Shorouk 5), so they prove nothing.

**Second independent check:** the Bayut dataset from January 2025 (26,372 apartments after cleaning) gives a median price per m² of EGP 51,912 and a median size of 150 m², against EGP 49,383 and 154 m² here in March 2026. The same level, and the small difference is expected across a full year and different coverage.

| Area | Bayut 2025 apartments | Median price per m² |
|---|---|---|
| Sheikh Zayed | 292 | 46,667 |
| 6th of October | 315 | 36,967 |
| New Cairo | 1,690 | 56,222 |
| Heliopolis | 225 | 31,000 |
| Nasr City | 330 | 23,735 |
| El Shorouk | 167 | 32,000 |

## Limitations
1. **Asking prices, not transactions.** The Property Finder data is asking prices with a negotiating margin that is not measured here.
2. **Licence CC BY-NC-SA 4.0**, meaning non-commercial use with attribution and share-alike. This is a personal portfolio project with no commercial use.
3. **One point in time** (March 2026), though every row carries a listing date, so a trend analysis is possible later.
4. **Areas are uneven:** some hold thousands of apartments and some a few dozen. Areas with fewer than 8 apartments are not in the model.
5. **Price per m² in the dataset is not the developer's own figure**; I computed it (price ÷ size), so any error in size carries into the price.
6. **My small crawl (242) is not a random sample** from a single network, so the audit comparison is indicative.

## Files
- `data/clean_apartments.csv` - the clean data (6,937 rows).
- `data/cleaning_log.json` - the cleaning steps with their row counts.
- `data/audit_remax_crawl.csv` - my small crawl (242 rows), kept for the comparison.
- `reports/audit_vs_crawl.json` and `reports/audit_bayut_2025.json` - the audit numbers.
- `charts/` - the charts. `web/index.html` - the dashboard. `powerbi/` - Power BI files and the build guide.
- `src/` - all the code (collection, cleaning, analysis, model, generation).
