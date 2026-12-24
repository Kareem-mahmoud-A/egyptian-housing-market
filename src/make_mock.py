"""Regenerate the Power BI page mock from the current stats."""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = json.load(open(os.path.join(BASE, "reports/stats.json")))
n = s["n"]
f = lambda x: f"{round(x):,}"
areas = s["areas"][:6]
rows = "\n".join(
    f"      <tr><td>{a['area']}</td><td>{a['n']:,}</td><td>{f(a['median_ppm2'])}</td>"
    f"<td><span class=\"pill\">{a['median_ppm2']/s['median_ppm2']-1:+.0%}</span></td></tr>"
    for a in areas)
comp = s["compound"]
share = round(comp["compound"]["n"] / n * 100)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  :root{{--bg:#eef1f5;--card:#fff;--ink:#20232a;--muted:#6a7280;--line:#dfe3e8}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);font-family:"Segoe UI",system-ui,-apple-system,sans-serif;color:var(--ink)}}
  .topbar{{height:34px;background:#f5c518;display:flex;align-items:center;padding:0 14px;font-size:12px;color:#3b3b3b}}
  .wrap{{display:flex;min-height:816px}}
  .side{{width:58px;background:#2b3138;color:#fff;display:flex;flex-direction:column;align-items:center;padding-top:14px;gap:18px;font-size:11px}}
  .side div{{opacity:.75;text-align:center}}
  .main{{flex:1;padding:12px 14px}}
  .title{{font-size:17px;font-weight:700;margin:0 0 2px}}
  .sub{{font-size:11.5px;color:var(--muted);margin:0 0 10px}}
  .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:10px}}
  .kpi{{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:10px 12px}}
  .kpi .l{{font-size:10.5px;color:var(--muted)}}
  .kpi .v{{font-size:22px;font-weight:700;text-align:right}}
  .grid{{display:grid;grid-template-columns:1.25fr 1fr;gap:10px}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:10px}}
  .card h3{{font-size:12px;margin:0 0 6px;font-weight:600;color:#333}}
  .card img{{width:100%;display:block}}
  .tbl{{width:100%;border-collapse:collapse;font-size:11px}}
  .tbl th{{text-align:right;color:var(--muted);font-weight:600;border-bottom:1px solid var(--line);padding:4px 3px}}
  .tbl td{{padding:4px 3px;border-bottom:1px solid #f0f2f5}}
  .pill{{background:#fdf1d6;color:#8a5a00;border-radius:3px;padding:1px 6px;font-size:10px}}
  .footer{{margin-top:8px;font-size:10px;color:var(--muted)}}
</style>
</head>
<body>
<div class="topbar">Power BI Desktop - mock of the target page (not a real .pbix export)</div>
<div class="wrap">
  <div class="side"><div>Over<br>view</div><div>Areas</div><div>Model</div></div>
  <div class="main">
    <p class="title">Greater Cairo apartment market - asking prices, March 2026</p>
    <p class="sub">{n:,} apartments for sale | Source: Property Finder Egypt via Kaggle | Licence CC BY-NC-SA 4.0</p>
    <div class="kpis">
      <div class="kpi"><div class="l">Apartments</div><div class="v">{n:,}</div></div>
      <div class="kpi"><div class="l">Median price per m²</div><div class="v">{f(s['median_ppm2'])}</div></div>
      <div class="kpi"><div class="l">Median apartment price</div><div class="v">{s['median_price']/1e6:.2f}M</div></div>
      <div class="kpi"><div class="l">Share of apartments in a compound</div><div class="v">{share}%</div></div>
    </div>
    <div class="grid">
      <div class="card"><h3>Median price per m² by area</h3><img src="../charts/01_ppm2_by_area.png" alt=""></div>
      <div class="card"><h3>Price against size</h3><img src="../charts/02_price_vs_size.png" alt=""></div>
    </div>
    <div class="grid" style="margin-top:10px">
      <div class="card">
        <h3>Priciest areas against the sample median</h3>
        <table class="tbl">
          <tr><th>Area</th><th>n</th><th>EGP/m²</th><th>Gap</th></tr>
{rows}
        </table>
      </div>
      <div class="card"><h3>Compound against standalone</h3><img src="../charts/04_premiums.png" alt=""></div>
    </div>
    <div class="footer">Filters: area / size / inside a compound, and every figure follows them.</div>
  </div>
</div>
</body>
</html>
"""
open(os.path.join(BASE, "powerbi/dashboard_mock.html"), "w", encoding="utf-8").write(html)
print("mock written", len(html))
