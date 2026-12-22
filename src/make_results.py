"""Regenerate web/results.html (the scroll-through results page used for the second clip)."""
import json

BASE = "/workspace/eg-housing"
s = json.load(open(f"{BASE}/reports/stats.json"))
n = s["n"]
f = lambda x: f"{round(x):,}"
b = s["size_buckets"]
comp = s["compound"]
newc = s["new_city"]
m = s["model"]

html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>نتائج تحليل سوق شقق القاهرة الكبرى</title>
<style>
  body{{margin:0;background:#f6f4ef;color:#1d2a24;font-family:"Segoe UI","Noto Kufi Arabic",Tahoma,sans-serif}}
  .wrap{{max-width:1040px;margin:0 auto;padding:40px 24px 80px}}
  h1{{font-size:30px;margin:0 0 6px}}
  .sub{{color:#6b7770;margin:0 0 28px;font-size:15px}}
  .row{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:26px}}
  .k{{background:#fff;border:1px solid #e2ded4;border-radius:12px;padding:16px}}
  .k .l{{font-size:12.5px;color:#6b7770}}
  .k .v{{font-size:24px;font-weight:700;direction:ltr;text-align:right}}
  .card{{background:#fff;border:1px solid #e2ded4;border-radius:14px;padding:18px;margin-bottom:22px}}
  .card h2{{font-size:17px;margin:0 0 4px}}
  .card p{{color:#6b7770;font-size:13px;margin:0 0 12px}}
  .card img{{width:100%;display:block}}
  .note{{background:#eef3ee;border:1px solid #cfe3d7;border-radius:12px;padding:16px 18px;font-size:14px;line-height:1.7}}
</style>
</head>
<body>
<div class="wrap">
  <h1>سوق شقق القاهرة الكبرى — نتائج التحليل</h1>
  <p class="sub">{n:,} شقة معروضة للبيع، من {s['areas'].__len__()} منطقة، بيانات Property Finder مصر (مارس 2026)</p>
  <div class="row">
    <div class="k"><div class="l">عدد الشقق</div><div class="v">{n:,}</div></div>
    <div class="k"><div class="l">وسيط سعر المتر</div><div class="v">{f(s['median_ppm2'])}</div></div>
    <div class="k"><div class="l">وسيط سعر الشقة</div><div class="v">{s['median_price']/1e6:.2f}M</div></div>
    <div class="k"><div class="l">وسيط المساحة</div><div class="v">{round(s['median_size'])} م²</div></div>
  </div>

  <div class="card">
    <h2>1. سعر المتر لكل منطقة</h2>
    <p>أغلى المناطق في العينة: {s['areas'][0]['area']} بـ {f(s['areas'][0]['median_ppm2'])} جنيه/م²، بعدها {s['areas'][1]['area']} بـ {f(s['areas'][1]['median_ppm2'])}.</p>
    <img src="../charts/01_ppm2_by_area.png">
  </div>
  <div class="card">
    <h2>2. السعر مع المساحة</h2>
    <p>كل نقطة شقة. الشقق الصغيرة بتطلب سعر متر أعلى.</p>
    <img src="../charts/02_price_vs_size.png">
  </div>
  <div class="card">
    <h2>3. سعر المتر حسب المساحة</h2>
    <p>{f(b[0]['median_ppm2'])} جنيه/م² للشقق أقل من 90 م²، مقابل {f(b[-1]['median_ppm2'])} للشقق 250-400 م².</p>
    <img src="../charts/03_ppm2_by_size.png">
  </div>
  <div class="card">
    <h2>4. الكمبوند والمدن الجديدة</h2>
    <p>داخل الكمبوند {f(comp['compound']['median_ppm2'])} جنيه/م² مقابل {f(comp['non_compound']['median_ppm2'])} برة الكمبوند.</p>
    <img src="../charts/04_premiums.png">
  </div>
  <div class="card">
    <h2>5. توزيع سعر المتر</h2>
    <p>توزيع الإعلانات على مدى سعر المتر.</p>
    <img src="../charts/05_distribution.png">
  </div>
  <div class="note">
    <b>الخلاصة:</b> المنطقة هي اللي بتحدد سعر المتر أساسًا. النموذج اللي بيستخدم المنطقة والمساحة والكمبوند وسيط خطأه {m['model_test']['median_ape']}% على بيانات ما شافهاش، مقابل {m['baseline_test']['median_ape']}% لو استخدمنا وسيط المنطقة لوحده — يعني الفرق صغير، والموقع هو العامل الأكبر. العينة {n:,} شقة، والأسعار أسعار طلب مش صفقات.
  </div>
</div>
</body>
</html>
"""
open(f"{BASE}/web/results.html", "w", encoding="utf-8").write(html)
print("results.html", len(html))
