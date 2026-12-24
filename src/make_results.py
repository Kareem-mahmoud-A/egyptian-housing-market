"""Regenerate web/results.html and dashboard/results.html (the scroll-through results page)."""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = json.load(open(os.path.join(BASE, "reports/stats.json")))
n = s["n"]
f = lambda x: f"{round(x):,}"
b = s["size_buckets"]
all_areas = len({r["area"] for r in __import__("csv").DictReader(open(os.path.join(BASE, "data/clean_apartments.csv"), encoding="utf-8"))})
comp = s["compound"]
m = s["model"]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Greater Cairo apartments: market analysis, December 2026</title>
<style>
  body{{margin:0;background:#f6f4ef;color:#1d2a24;font-family:"Segoe UI",system-ui,-apple-system,sans-serif}}
  .wrap{{max-width:1040px;margin:0 auto;padding:40px 24px 80px}}
  h1{{font-size:30px;margin:0 0 6px}}
  .sub{{color:#6b7770;margin:0 0 28px;font-size:15px}}
  .row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:26px}}
  .k{{background:#fff;border:1px solid #e2ded4;border-radius:12px;padding:16px}}
  .k .l{{font-size:12.5px;color:#6b7770}}
  .k .v{{font-size:24px;font-weight:700;text-align:right}}
  .card{{background:#fff;border:1px solid #e2ded4;border-radius:14px;padding:18px;margin-bottom:22px}}
  .card h2{{font-size:17px;margin:0 0 4px}}
  .card p{{color:#6b7770;font-size:13px;margin:0 0 12px}}
  .card img{{width:100%;display:block}}
  .chartwrap{{overflow-x:auto}}
  .card picture{{display:block}}
  .note{{background:#eef3ee;border:1px solid #cfe3d7;border-radius:12px;padding:16px 18px;font-size:14px;line-height:1.7}}
</style>
</head>
<body>
<div class="wrap">
  <h1>Greater Cairo apartments: market analysis, December 2026</h1>
  <p class="sub">{n:,} apartments for sale across {all_areas} areas, of which {s['areas'].__len__()} hold five or more listings, Property Finder Egypt data (March 2026)</p>
  <div class="row">
    <div class="k"><div class="l">Apartments</div><div class="v">{n:,}</div></div>
    <div class="k"><div class="l">Median price per m²</div><div class="v">{f(s['median_ppm2'])}</div></div>
    <div class="k"><div class="l">Median apartment price</div><div class="v">{s['median_price']/1e6:.2f}M</div></div>
    <div class="k"><div class="l">Median size</div><div class="v">{round(s['median_size'])} m²</div></div>
  </div>

  <div class="card">
    <h2>1. Price per m² by area</h2>
    <p>The most expensive areas in the sample: {s['areas'][0]['area']} at EGP {f(s['areas'][0]['median_ppm2'])}/m², then {s['areas'][1]['area']} at {f(s['areas'][1]['median_ppm2'])}.</p>
    <div class="chartwrap"><picture><source media="(max-width:700px)" srcset="../charts/m01_ppm2_by_area.png"><img src="../charts/01_ppm2_by_area.png" alt=""></picture></div>
  </div>
  <div class="card">
    <h2>2. Price against size</h2>
    <p>One dot per apartment. Smaller apartments ask a higher price per m².</p>
    <div class="chartwrap"><picture><source media="(max-width:700px)" srcset="../charts/m02_price_vs_size.png"><img src="../charts/02_price_vs_size.png" alt=""></picture></div>
  </div>
  <div class="card">
    <h2>3. Price per m² by size</h2>
    <p>EGP {f(b[0]['median_ppm2'])}/m² for apartments under 90 m², against {f(b[-1]['median_ppm2'])} for apartments of 250-400 m².</p>
    <div class="chartwrap"><picture><source media="(max-width:700px)" srcset="../charts/m03_ppm2_by_size.png"><img src="../charts/03_ppm2_by_size.png" alt=""></picture></div>
  </div>
  <div class="card">
    <h2>4. Compounds and the new cities</h2>
    <p>Inside a compound EGP {f(comp['compound']['median_ppm2'])}/m² against {f(comp['non_compound']['median_ppm2'])} outside.</p>
    <div class="chartwrap"><picture><source media="(max-width:700px)" srcset="../charts/m04_premiums.png"><img src="../charts/04_premiums.png" alt=""></picture></div>
  </div>
  <div class="card">
    <h2>5. Price per m² distribution</h2>
    <p>How the listings spread across the range of price per m².</p>
    <div class="chartwrap"><picture><source media="(max-width:700px)" srcset="../charts/m05_distribution.png"><img src="../charts/05_distribution.png" alt=""></picture></div>
  </div>
  <div class="note">
    <b>What it adds up to:</b> the area is what sets price per m². A model using area, size and compound has a median error of {m['model_test']['median_ape']}% on data it has not seen, against {m['baseline_test']['median_ape']}% for the area median alone, so the gap is small and location is the dominant factor. The sample is {n:,} apartments, and these are asking prices, not transactions.
  </div>
</div>
</body>
</html>
"""
open(os.path.join(BASE, "web/results.html"), "w", encoding="utf-8").write(html)
# both copies point at the one set of charts in charts/, so a regenerated chart
# can never leave a stale duplicate behind in dashboard/
open(os.path.join(BASE, "dashboard/results.html"), "w", encoding="utf-8").write(html)
print("results.html", len(html))
