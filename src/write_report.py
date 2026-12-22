"""Generate the Arabic report and the Power BI guide for the rebuilt (Kaggle) project."""
import json
import os

BASE = "/workspace/eg-housing"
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

STEP_AR = {
    "buy listings only": "إعلانات البيع فقط",
    "apartments and studios only": "شقق واستوديوهات فقط",
    "with a numeric price and size": "فيها سعر ومساحة رقميين",
    "Greater Cairo (Cairo, Giza, Qalyubia)": "القاهرة الكبرى (القاهرة والجيزة والقليوبية)",
    "plausibility bounds on size, price and price per m2": "استبعاد القيم غير المنطقية (مساحة 25-400 م²، سعر متر 4,000-250,000)",
    "drop duplicate listings": "حذف الإعلانات المكررة",
}
steps = "\n".join(
    f"- {STEP_AR.get(s['step'], s['step'])}: باقي {s['rows']:,} صف"
    + (f" (اتشال {s['dropped']:,})" if s.get("dropped") else "")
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

report = f"""# سوق شقق القاهرة الكبرى: تحليل أسعار الطلب

## السؤال
إيه اللي بيحدد سعر متر الشقة في القاهرة الكبرى؟ هل المنطقة لوحدها كفاية للتقدير، ولا المساحة ونوع الوحدة بيفرقوا؟ وهل نقدر نبني أداة تقدّر سعر شقة بدقة معقولة، ونقارن بيها الإعلانات بالسوق؟

## ليه البيانات دي
المشروع الأول اتبنى على 242 شقة جمعتها بنفسي من موقع RE/MAX مصر. العينة كانت صغيرة ومتحيزة لشبكة مكاتب واحدة، فقررنا نبنيه على أكبر داتاسيت مصري حقيقي متاح. راجعنا ستة مرشحين على Kaggle واتأكدنا من كل واحد من برّه (عدد الصفوف، الأعمدة، تاريخ التحديث، الترخيص، ومصدر البيانات):

| الداتاسيت | الصفوف | الأعمدة | آخر تحديث | الترخيص | الحكم |
|---|---|---|---|---|---|
| **waddahali/real-estate-listings** | **39,713** | 53 | مارس 2026 | CC BY-NC-SA 4.0 | **مختار**: أحدث وأغنى، هيكل مواقع (مدينة/حي/منطقة فرعية)، إحداثيات، تاريخ إعلان |
| hassankhaled21/egyptian-real-estate-listings | ~20,000 | 11 | أغسطس 2025 | CC BY-SA 4.0 | أصغر وأقدم وأعمدة أقل |
| ameribrahim/real-estate-bayot-egypt | 50,000 | 10 | يناير 2025 | MIT | أكبر صفوفًا لكن أقدم بسنتين، بدون هيكل مواقع ولا تواريخ ولا إحداثيات |
| abdelwahabkamal/egypt-housing-prices | ~54,000 | 8 | 2021 | CC0 | أقدم بكتير، OLX، إيجار وبيع مخلوطين |
| mohamedebrahim88/greater-cairo-real-estate-prices | 5,578 | 12 | ديسمبر 2025 | CC BY 4.0 | أصغر، ومُنظّف مسبقًا بدون روابط أو إحداثيات |
| zaherelsiddik/egypt-real-estate-prices-compounds-2026 | 1,000 + 97 | — | نوفمبر 2026 | — | صغير جدًا، أغلب قيمته في جداول الكمبوندات |

الداتاسيت المختار: **Egypt Real Estate Data 2026** لـ Waddah Ali، 39,713 إعلان اتجمعوا من Property Finder مصر في مارس 2026 (18,803 بيع و19,910 إيجار، 53 عمود، إحداثيات لكل إعلان). الترخيص **CC BY-NC-SA 4.0**: استخدام غير تجاري مع ذكر المصدر، وده مذكور هنا.

اللي خسر: بيانات Bayut أكبر فعليًا (50 ألف صف، و26,372 شقة بعد التنظيف) لكنها من يناير 2025، أي أقدم بحوالي 14 شهر في سوق اتحرك كتير، وأسماء المناطق فيها غير متسقة (أسماء كمبوندات في خانة المنطقة، ووسيط سعر متر في المعادي 194,444 جنيه وهو رقم غير معقول). استخدمناها كفحص مستقل (تحت) مش كأساس.

## البيانات والتنظيف
من {log['raw_rows']:,} صف خام:
{steps}

**النتيجة: {n:,} شقة للبيع في القاهرة الكبرى، في {log['final_areas']} منطقة، من {log['final_brokers']:,} مكتب عقاري. تواريخ الإعلانات من {log['listed_date_range'][0]} إلى {log['listed_date_range'][1]}، والجمع في مارس 2026.**

## النتائج

### 1) سعر المتر لكل منطقة (أعلى 14 منطقة، والمناطق اللي فيها 5 شقق أو أكتر)
| المنطقة | عدد الشقق | وسيط سعر المتر (جنيه) | وسيط سعر الشقة | وسيط المساحة (م²) |
|---|---|---|---|---|
{area_rows}

وسيط سعر المتر في العينة كلها **{f(stats['median_ppm2'])} جنيه/م²**، ووسيط سعر الشقة **{f(stats['median_price'])} جنيه**، ووسيط المساحة **{round(stats['median_size'])} م²**.

### 2) السعر مع المساحة
| مدى المساحة (م²) | عدد الشقق | وسيط سعر المتر (جنيه) |
|---|---|---|
{size_rows}

سعر المتر بيقل مع المساحة: من {f(size_b[0]['median_ppm2'])} جنيه/م² للشقق الصغيرة (أقل من 130 م²) لـ {f(size_b[-1]['median_ppm2'])} للشقق الكبيرة (250-400 م²).

### 3) الكمبوند والمدن الجديدة
- داخل كمبوند: وسيط **{f(comp['compound']['median_ppm2'])} جنيه/م²** (عدد {comp['compound']['n']:,}) مقابل **{f(comp['non_compound']['median_ppm2'])}** برة الكمبوند (عدد {comp['non_compound']['n']:,})، فرق **{comp_prem:+.0f}%**.
- المدن الجديدة: **{f(newc['new_city']['median_ppm2'])}** جنيه/م² (عدد {newc['new_city']['n']:,}) مقابل **{f(newc['old_cairo']['median_ppm2'])}** في القاهرة القديمة (عدد {newc['old_cairo']['n']:,})، فرق **{newc_diff:+.0f}%**.

### 4) مين بيبالغ في السعر بالنسبة لمنطقته
**{round(stats['overpriced_share_1_25']*100)}%** من الإعلانات بتطلب 25% أو أكتر فوق وسيط منطقتها، و**{round(stats['underpriced_share_0_8']*100)}%** بتطلب 20% أو أقل من الوسيط.

## النموذج
- **الطريقة:** ريدج على `log(سعر المتر)` بمتغيرات المنطقة، لوغاريتم المساحة، عدد غرف النوم، الحمامات، وهل الشقة داخل كمبوند. بعدها معايرة لكل منطقة بحيث التقدير عند وسيط مساحة المنطقة يساوي وسيط سعر المتر فيها.
- **التقييم:** 80/20 ({model['train_rows']:,} تدريب / {model['test_rows']:,} اختبار) + 5-fold CV لاختيار alpha ({model['ridge_alpha']}).
- **على بيانات ما شافهاش:** وسيط الخطأ **{model['model_test']['median_ape']}%**، متوسط الخطأ المطلق **{f(model['model_test']['mae_ppm2'])} جنيه/م²**، ووسيط الخطأ المطلق **{f(model['model_test']['median_abs_error_ppm2'])} جنيه/م²**.
- **الأساس (وسيط سعر متر المنطقة لوحده):** وسيط خطأ **{model['baseline_test']['median_ape']}%** ومتوسط خطأ مطلق **{f(model['baseline_test']['mae_ppm2'])} جنيه/م²**.
- **القراءة الصريحة:** الفرق بين النموذج والأساس صغير جدًا ({model['model_test']['median_ape']}% مقابل {model['baseline_test']['median_ape']}%). يعني على 6,937 شقة، **المنطقة لوحدها بتفسر أغلب السعر**، والمساحة والكمبوند بيضيفوا هامش بسيط. ده نتيجة مش عيب في النموذج: سعر المتر في القاهرة بيتحدد بالموقع أساسًا.
- **اللي بيحرك السعر:** كل ما المساحة تزيد 10%، سعر المتر يقل حوالي **{abs(model['size_effect_plus_10pct']):.1f}%**. الكمبوند بيضيف حوالي **{model['compound_premium_pct']:.1f}%** بعد التحكم في المنطقة (الفرق الوصفي الخام {comp_prem:+.0f}%).
- **لشقة 150 م²:** متوسط خطأ التقدير حوالي **{f(model['example_150m2_egp_error'])} جنيه** (الأساس {f(model['baseline_150m2_egp_error'])}). عشان كده الداشبورد بيعرض نطاق مش رقم.

## تدقيق: هل جمعنا الصغير يتفق مع السوق؟
جمعت بنفسي 242 شقة من موقع RE/MAX مصر في ديسمبر 2026 (كل إعلانات البيع في الموقع، مفيش عينة). مقارنتها بالداتاسيت الكبير في نفس المناطق:

| المنطقة | شقق جمعنا | وسيط سعر المتر (جمعنا) | شقق الداتاسيت | وسيط سعر المتر (الداتاسيت) | الفرق |
|---|---|---|---|---|---|
{audit_rows}

- **نيو كايرو ومصر الجديدة متطابقين تقريبًا** ({audit['areas'][2]['difference_pct']:+.0f}% و{audit['areas'][3]['difference_pct']:+.0f}%)، وده أقوى دليل إن الأرقام سليمة.
- **الشيخ زايد فيها فرق كبير** ({audit['areas'][0]['difference_pct']:+.0f}%): جمعنا بيسمي المنطقة "الشيخ زايد" وبيخلط شقق قديمة مع كمبوندات، والداتاسيت بيفصل "Sheikh Zayed Compounds" كمنطقة لوحدها فيها الشقق الغالية. يعني الفرق سببه طريقة تقسيم المناطق مش السوق.
- الفروق التانية صغيرة العدد (مدينة نصر 8 شقق عندنا، الشروق 5)، فمش دليل على حاجة.

**فحص تاني مستقل:** داتاسيت Bayut من يناير 2025 ({bayut['clean_rows']:,} شقة بعد التنظيف) بيدي وسيط سعر متر {f(bayut['median_ppm2'])} جنيه ووسيط مساحة {bayut['median_size']} م²، مقابل {f(stats['median_ppm2'])} جنيه و{round(stats['median_size'])} م² عندنا في مارس 2026. نفس المستوى تقريبًا، والفرق البسيط متوقع مع فرق سنة كاملة وموقع مختلف.

| المنطقة | شقق Bayut 2025 | وسيط سعر المتر |
|---|---|---|
{bayut_rows}

## القيود
1. **أسعار طلب، مش صفقات.** داتاسيت Property Finder أسعار إعلانات، فيها هامش تفاوض مش مقاس.
2. **الترخيص CC BY-NC-SA 4.0** يعني استخدام غير تجاري مع ذكر المصدر والمشاركة بنفس الترخيص. المشروع شخصي/بورتفوليو، ومفيش استخدام تجاري.
3. **جمع في نقطة زمنية واحدة** (مارس 2026)، لكن فيه تاريخ إعلان لكل صف، فممكن تحليل الاتجاه لاحقًا.
4. **المناطق غير متساوية:** بعض المناطق فيها آلاف الشقق، وبعضها عشرات. المناطق اللي فيها أقل من 8 شقق مش داخلة في النموذج.
5. **سعر المتر في الداتاسيت مش محسوب من المطوّر**، إحنا اللي حسبناه (السعر ÷ المساحة)، وأي خطأ في المساحة بينتقل للسعر.
6. **جمعنا الصغير (242) مش عينة عشوائية** من شبكة واحدة، فالمقارنة في قسم التدقيق استرشادية.

## الملفات
- `data/clean_apartments.csv` - البيانات النظيفة ({n:,} صف).
- `data/cleaning_log.json` - خطوات التنظيف بأرقامها.
- `data/audit_remax_crawl.csv` - جمعنا الصغير (242 صف) محفوظ للمقارنة.
- `reports/audit_vs_crawl.json` و`reports/audit_bayut_2025.json` - أرقام التدقيق.
- `charts/` - الرسوم. `web/index.html` - الداشبورد. `powerbi/` - ملفات Power BI ودليل البناء.
- `src/` - الكود كله (الجمع، التنظيف، التحليل، النموذج، التوليد).
"""

os.makedirs(os.path.join(BASE, "reports"), exist_ok=True)
open(os.path.join(BASE, "reports/report_ar.md"), "w", encoding="utf-8").write(report)

guide = f"""# دليل بناء داشبورد Power BI

الملفات: `eg_apartments_fact.csv` ({n:,} صف) و`eg_apartments_dim_area.csv` ({len(areas)} منطقة). الملفين UTF-8.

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
- عدد الشقق: **{n:,}**
- وسيط سعر المتر: **{f(stats['median_ppm2'])} جنيه**
- وسيط سعر الشقة: **{f(stats['median_price'])} جنيه**
- نسبة الكمبوند: **{round(comp['compound']['n'] / n * 100)}%**

لو الأرقام مختلفة، العلاقة بين الجدولين أو الفلتر مش مظبوط.
"""
open(os.path.join(BASE, "powerbi/build_guide_ar.md"), "w", encoding="utf-8").write(guide)
print("report", len(report), "guide", len(guide))
