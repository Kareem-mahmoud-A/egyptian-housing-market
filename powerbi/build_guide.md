# Power BI dashboard build guide

Files: `eg_apartments_fact.csv` (6,937 rows) and `eg_apartments_dim_area.csv` (99 areas). Both are UTF-8.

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
- Apartments: **6,937**
- Median price per m²: **EGP 49,383**
- Median apartment price: **EGP 7,000,000**
- Share in a compound: **56%**

If your figures differ, the relationship between the two tables or a filter is off.
