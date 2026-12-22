# دليل بناء داشبورد Power BI

الملفات: `eg_apartments_fact.csv` (6,937 صف) و`eg_apartments_dim_area.csv` (99 منطقة). الملفين UTF-8.

## 1) الاستيراد
1. Power BI Desktop → **Get data** → **Text/CSV** → `eg_apartments_fact.csv` → **Load**.
2. كرر مع `eg_apartments_dim_area.csv`.
3. في **Model view**: اسحب `dim_area[area]` على `fact[area]` → علاقة **One to many** من dim إلى fact.

## 2) تنسيق الأعمدة
- `price_egp`, `price_per_m2`: Decimal number، منزلتين.
- `size_m2`, `bedrooms`, `bathrooms`: Whole number.
- `collected_date`: Date.
- `is_compound`, `is_new_city`: Whole number (0/1) كفلاتر.
- `url`: Web URL.

## 3) المقاييس
```DAX
عدد الشقق = COUNTROWS ( fact )

وسيط سعر المتر = MEDIAN ( fact[price_per_m2] )

متوسط سعر المتر = AVERAGE ( fact[price_per_m2] )

وسيط سعر الشقة = MEDIAN ( fact[price_egp] )

وسيط المساحة = MEDIAN ( fact[size_m2] )

نسبة الشقق في كمبوند =
DIVIDE ( CALCULATE ( COUNTROWS ( fact ), fact[is_compound] = 1 ), COUNTROWS ( fact ) )

سعر المتر داخل كمبوند = CALCULATE ( [وسيط سعر المتر], fact[is_compound] = 1 )

سعر المتر برة الكمبوند = CALCULATE ( [وسيط سعر المتر], fact[is_compound] = 0 )

علاوة الكمبوند % =
DIVIDE ( [سعر المتر داخل كمبوند] - [سعر المتر برة الكمبوند], [سعر المتر برة الكمبوند] )

فارق عن وسيط المنطقة % =
DIVIDE ( [وسيط سعر المتر], CALCULATE ( [وسيط سعر المتر], ALLEXCEPT ( fact, fact[area] ) ) ) - 1

سعر تقديري لشقة 150 م² = [وسيط سعر المتر] * 150
```

## 4) الرسوم المطلوبة
| # | النوع | الحقول | العنوان |
|---|---|---|---|
| 1-4 | Cards | `[عدد الشقق]`, `[وسيط سعر المتر]`, `[وسيط سعر الشقة]`, `[نسبة الشقق في كمبوند]` | المؤشرات |
| 5 | Clustered bar أفقي | Axis: `dim_area[area]` (Top N 12 بالفلتر) / Values: `[وسيط سعر المتر]` | أغلى المناطق |
| 6 | Scatter | X: `fact[size_m2]` / Y: `fact[price_egp]` / Details: `fact[listing_id]` | السعر مع المساحة |
| 7 | Column | Axis: `fact[is_compound]` / Values: `[وسيط سعر المتر]` | كمبوند مقابل مستقل |
| 8 | Histogram | Axis: `fact[price_per_m2]` (Buckets) / Values: `[عدد الشقق]` | توزيع سعر المتر |
| 9 | Table | `fact[area]`, `[عدد الشقق]`, `[وسيط سعر المتر]`, `[فارق عن وسيط المنطقة %]` | أغلى المناطق |
| 10 | Slicers | `dim_area[area]`, `fact[is_compound]`, `fact[size_m2]` | الفلاتر |

## 5) اللمسات الأخيرة
- **View → Page view → Right to left**.
- Cards: Display units = None، منازل = 0.
- الرسم 5: Data labels On وترتيب تنازلي.
- الرسم 9: تنسيق شرطي على `[فارق عن وسيط المنطقة %]`.
- احفظ كـ `eg_apartments_dashboard.pbix`.

## 6) الأرقام للمراجعة
- عدد الشقق: **6,937**
- وسيط سعر المتر: **49,383 جنيه**
- وسيط سعر الشقة: **7,000,000 جنيه**
- نسبة الكمبوند: **56%**

لو الأرقام مختلفة، العلاقة بين الجدولين أو الفلتر مش مظبوط.
