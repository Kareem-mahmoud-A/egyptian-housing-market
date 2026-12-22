import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Build the clean dataset from the collected RE/MAX Egypt listings, run the analysis and the model.

Inputs : raw/remax/details.jsonl, raw/remax/listings.jsonl
Outputs: data/clean_apartments.csv, data/cleaning_log.json, reports/stats.json,
         reports/model.json, charts/*.png
"""
import json
import math
import os
import re
import random
import statistics as st
from collections import Counter, defaultdict

BASE = "/workspace/eg-housing"
DATA = os.path.join(BASE, "data")
REP = os.path.join(BASE, "reports")
CH = os.path.join(BASE, "charts")
for d in (DATA, REP, CH):
    os.makedirs(d, exist_ok=True)

GOVS = {"Cairo", "Giza", "Qalyubia", "Alexandria", "Matrouh", "Red Sea", "Suez", "Ismailia",
        "Port Said", "Dakahlia", "Sharqia", "Beheira", "Fayoum", "Minya", "Assiut"}

NEW_CITIES = {
    "New Cairo", "6th of October", "Sheikh Zayed", "Madinaty", "El Shorouk", "New Capital City",
    "Mostakbal City", "Al Rehab", "Rehab", "Obour", "Badr", "Badr City", "5th Settlement",
    "New Heliopolis", "Al Burouj", "Sarai", "New Alamein", "North Coast", "New Mansoura",
    "El Shorouk City", "Hadayek October", "October Gardens", "New Obour", "Al Shorouk",
}

COMPOUNDS = [
    "carnell", "new giza", "vye", "sodic", "mountain view", "palm hills", "hyde park", "mivida",
    "madinty", "madinaty", "al rehab", "rehab", "swan lake", "zayed dunes", "beverly hills",
    "gardenia", "cairo festival city", "sarai", "taj city", "bloomfields", "biltmore", "riverside",
    "zed", "o west", "al burouj", "burouj", "la vista", "la vista city", "etapa", "oracle",
    "palm valley", "palm hills new cairo", "westown", "sodic west", "allegria", "il monte galala",
    "hacienda bay", "marassi", "telal", "katameya dunes", "katameya heights", "moon valley",
    "granada", "sahara", "al yosr", "al khamayel", "dar misr", "janna", "al maqsad", "district 5",
    "city view", "upville", "the square", "one katameya", "nile boulevard", "capital heights",
    "pyramids heights", "dreamland", "royal city", "al motamayez", "villette", "al andalus",
    "the waterway", "waterway", "soul", "ashgar city", "sky condos", "park view", "creek town",
    "helio park", "al nasr plaza", "al reem", "al dau", "the 1", "one55", "makadi", "salt",
]

EXCLUDE_AREA_WORDS = ("compound",)


def num(x):
    try:
        return float(x)
    except Exception:
        return None


def load():
    det = [json.loads(l) for l in open(os.path.join(BASE, "raw/remax/details.jsonl"))]
    lst = {}
    for l in open(os.path.join(BASE, "raw/remax/listings.jsonl")):
        r = json.loads(l)
        lst[r["ref"]] = r
    return det, lst


def price_of(r):
    raw = r.get("price_raw")
    if not raw:
        return None
    m = re.search(r"[\d,]+(?:\.\d+)?", str(raw))
    if not m:
        return None
    v = float(m.group(0).replace(",", ""))
    return v


def split_location(loc):
    if not loc or not isinstance(loc, str):
        return None, None
    parts = [p.strip() for p in loc.split(" - ") if p.strip()]
    if len(parts) == 1:
        p = parts[0]
        return p, (p if p in GOVS else None)
    gov = parts[-1]
    area = " - ".join(parts[:-1])
    if gov not in GOVS:
        # e.g. "New Cairo" wrongly in governorate slot
        return " - ".join(parts), None
    return area, gov


def detect_compound(text):
    t = (text or "").lower()
    for c in COMPOUNDS:
        if c in t:
            return c.title()
    if "compound" in t or "كمبوند" in t:
        return "Compound (unnamed)"
    return ""


TYPE_ORDER = ["Twin House", "Townhouse", "Whole Building", "Penthouse", "Duplex", "Chalet", "Villa",
              "Office", "Clinic", "Retail", "Commercial Floor", "Land", "Studio", "Apartment"]


def detect_type(title, list_type):
    if list_type in TYPE_ORDER:
        return "Apartment" if list_type == "Studio" else list_type
    t = (title or "").lower()
    for ty in TYPE_ORDER:
        if ty.lower() in t:
            return "Apartment" if ty == "Studio" else ty
    return None


def build():
    det, lst = load()
    log = {"collected_detail_rows": len(det), "steps": []}
    rows = []
    for r in det:
        price = price_of(r)
        size = num(r.get("size_m2"))
        beds = num(r.get("beds"))
        baths = num(r.get("baths"))
        area, gov = split_location(r.get("location"))
        title = r.get("title") or ""
        paras = " ".join(r.get("paragraphs") or [])
        status = r.get("status_tags") or []
        list_type = (lst.get(r["ref"]) or {}).get("property_type")
        rows.append({
            "listing_id": r["ref"],
            "source": "remax.com.eg",
            "url": r.get("url"),
            "title": re.sub(r"\s+", " ", title)[:300],
            "location_raw": r.get("location"),
            "area": area,
            "governorate": gov,
            "compound": detect_compound(title + " " + paras),
            "property_type": detect_type(title, list_type),
            "bedrooms": beds,
            "bathrooms": baths,
            "size_m2": size,
            "price_egp": price,
            "is_sale": "PROPERTY_STATUS_FOR_SALE" in status,
            "agent_office": r.get("office"),
            "collected_at": (r.get("fetched_at") or "")[:10],
            "description": re.sub(r"\s+", " ", paras)[:600],
        })
    log["steps"].append({"step": "parsed detail pages", "rows": len(rows)})

    # 1. sale only
    rows = [x for x in rows if x["is_sale"]]
    log["steps"].append({"step": "keep listings tagged for sale", "rows": len(rows)})

    # 1b. apartments only (studios count as apartments)
    type_counts = Counter(x["property_type"] for x in rows)
    log["type_breakdown"] = dict(type_counts)
    rows = [x for x in rows if x["property_type"] == "Apartment"]
    log["steps"].append({"step": "keep apartments only", "rows": len(rows)})

    # 2. need price and size
    rows = [x for x in rows if x["price_egp"] and x["size_m2"]]
    log["steps"].append({"step": "keep rows with a price and a size", "rows": len(rows)})

    # 3. location known
    rows = [x for x in rows if x["area"] and x["governorate"]]
    log["steps"].append({"step": "keep rows with a parsable area and governorate", "rows": len(rows)})

    # 4. Cairo / Giza / Qalyubia only (the brief's scope: Cairo and the surrounding new cities)
    rows = [x for x in rows if x["governorate"] in {"Cairo", "Giza", "Qalyubia"}]
    log["steps"].append({"step": "keep Greater Cairo (Cairo, Giza, Qalyubia)", "rows": len(rows)})

    # 5. plausibility bounds
    def ok(x):
        s, p = x["size_m2"], x["price_egp"]
        if not (25 <= s <= 400):
            return False
        if p < 500_000 or p > 200_000_000:
            return False
        ppm = p / s
        return 4_000 <= ppm <= 250_000

    before = len(rows)
    rows = [x for x in rows if ok(x)]
    log["steps"].append({"step": "drop implausible size/price/price-per-m2", "dropped": before - len(rows), "rows": len(rows)})

    # 6. bedrooms sanity
    for x in rows:
        if x["bedrooms"] is not None and not (0 <= x["bedrooms"] <= 12):
            x["bedrooms"] = None
        if x["bathrooms"] is not None and not (0 <= x["bathrooms"] <= 12):
            x["bathrooms"] = None

    # 7. duplicates: same area, size, price, bedrooms
    seen = set()
    dedup = []
    for x in rows:
        k = (x["area"], x["size_m2"], x["price_egp"], x["title"][:60])
        if k in seen:
            continue
        seen.add(k)
        dedup.append(x)
    log["steps"].append({"step": "drop duplicate (area, size, price, title) rows", "dropped": len(rows) - len(dedup), "rows": len(dedup)})
    rows = dedup

    for x in rows:
        x["price_per_m2"] = round(x["price_egp"] / x["size_m2"], 1)
        x["is_compound"] = 1 if x["compound"] else 0
        x["is_new_city"] = 1 if x["area"] in NEW_CITIES else 0

    log["final_rows"] = len(rows)
    log["final_areas"] = len({x["area"] for x in rows})
    log["final_offices"] = len({x["agent_office"] for x in rows})
    return rows, log


def write_csv(rows, path):
    cols = ["listing_id", "source", "url", "area", "governorate", "compound", "is_compound",
            "is_new_city", "property_type", "bedrooms", "bathrooms", "size_m2", "price_egp",
            "price_per_m2", "agent_office", "collected_at", "title"]
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(cols) + "\n")
        for r in rows:
            vals = []
            for c in cols:
                v = r.get(c, "")
                if v is None:
                    v = ""
                s = str(v).replace('"', "'").replace("\n", " ").replace(",", ";")
                vals.append(s)
            f.write(",".join(vals) + "\n")


# ---------------- analysis ----------------

def median(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def q(xs, p):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    k = (len(xs) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return xs[int(k)]
    return xs[lo] * (hi - k) + xs[hi] * (k - lo)


def analyse(rows):
    stats = {"n": len(rows)}
    stats["median_price"] = round(median([r["price_egp"] for r in rows]))
    stats["median_ppm2"] = round(median([r["price_per_m2"] for r in rows]))
    stats["median_size"] = round(median([r["size_m2"] for r in rows]))
    stats["median_beds"] = median([r["bedrooms"] for r in rows if r["bedrooms"] is not None])

    by_area = defaultdict(list)
    for r in rows:
        by_area[r["area"]].append(r)
    areas = []
    for a, rs in by_area.items():
        if len(rs) < 5:
            continue
        areas.append({
            "area": a,
            "n": len(rs),
            "median_ppm2": round(median([x["price_per_m2"] for x in rs])),
            "median_price": round(median([x["price_egp"] for x in rs])),
            "median_size": round(median([x["size_m2"] for x in rs])),
            "governorate": rs[0]["governorate"],
            "compound_share": round(sum(x["is_compound"] for x in rs) / len(rs), 2),
        })
    areas.sort(key=lambda d: -d["median_ppm2"])
    stats["areas"] = areas

    # price per m2 by size bucket
    buckets = [(25, 90), (90, 130), (130, 180), (180, 250), (250, 400)]
    size_b = []
    for lo, hi in buckets:
        xs = [r["price_per_m2"] for r in rows if lo <= r["size_m2"] < hi]
        if len(xs) >= 5:
            size_b.append({"bucket": f"{lo}-{hi}", "n": len(xs), "median_ppm2": round(median(xs))})
    stats["size_buckets"] = size_b

    # compound / new city premium
    def grp(pred):
        xs = [r["price_per_m2"] for r in rows if pred(r)]
        return {"n": len(xs), "median_ppm2": round(median(xs)) if xs else None}

    stats["compound"] = {"compound": grp(lambda r: r["is_compound"] == 1),
                         "non_compound": grp(lambda r: r["is_compound"] == 0)}
    stats["new_city"] = {"new_city": grp(lambda r: r["is_new_city"] == 1),
                         "old_cairo": grp(lambda r: r["is_new_city"] == 0)}

    # overpriced listings relative to their own area median
    area_med = {a: median([x["price_per_m2"] for x in rs]) for a, rs in by_area.items() if len(rs) >= 5}
    over = []
    for r in rows:
        m = area_med.get(r["area"])
        if m and m > 0:
            over.append({**r, "ratio": r["price_per_m2"] / m})
    stats["overpriced_share_1_25"] = round(sum(1 for x in over if x["ratio"] >= 1.25) / len(over), 3) if over else None
    stats["underpriced_share_0_8"] = round(sum(1 for x in over if x["ratio"] <= 0.8) / len(over), 3) if over else None
    stats["top_overpriced"] = [
        {"area": x["area"], "size": x["size_m2"], "price": round(x["price_egp"]), "ppm2": round(x["price_per_m2"]),
         "ratio": round(x["ratio"], 2), "title": x["title"][:90], "url": x["url"]}
        for x in sorted(over, key=lambda y: -y["ratio"])[:8]
    ]
    return stats


def ols_fit(X, y, lam):
    n, k = len(X), len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k)]
    for a in range(k):
        XtX[a][a] += lam
    # gaussian elimination
    M = [row[:] + [Xty[a]] for a, row in enumerate(XtX)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        inv = 1.0 / M[c][c]
        M[c] = [v * inv for v in M[c]]
        for r in range(k):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [M[r][j] - f * M[c][j] for j in range(k + 1)]
    return [M[a][k] for a in range(k)]


def model(rows):
    areas = Counter(r["area"] for r in rows)
    keep_areas = {a for a, c in areas.items() if c >= 8}
    feats_areas = sorted(keep_areas)
    beds_med = median([r["bedrooms"] for r in rows if r["bedrooms"] is not None]) or 3

    def vector(r):
        v = [1.0, math.log(r["size_m2"]), (r["bedrooms"] if r["bedrooms"] is not None else beds_med),
             (r["bathrooms"] if r["bathrooms"] is not None else 2), r["is_compound"]]
        v += [1.0 if r["area"] == a else 0.0 for a in feats_areas]
        return v

    data = [r for r in rows if r["area"] in keep_areas]
    random.Random(7).shuffle(data)
    cut = int(len(data) * 0.8)
    train, test = data[:cut], data[cut:]
    y = [math.log(r["price_per_m2"]) for r in train]
    X = [vector(r) for r in train]

    alphas = [0.03, 0.1, 0.3, 1.0, 3.0, 10.0]
    folds = 5
    best = None
    for lam in alphas:
        errs = []
        for f in range(folds):
            tr = [i for i in range(len(train)) if i % folds != f]
            te = [i for i in range(len(train)) if i % folds == f]
            w = ols_fit([X[i] for i in tr], [y[i] for i in tr], lam)
            for i in te:
                pred = sum(w[j] * X[i][j] for j in range(len(w)))
                errs.append(abs(pred - y[i]))
        mae = sum(errs) / len(errs)
        if best is None or mae < best[1]:
            best = (lam, mae)
    lam = best[0]
    w = ols_fit(X, y, lam)
    # remove the log-space bias so predictions are centred on the observed data
    bias = sum(y[i] - sum(w[j] * X[i][j] for j in range(len(w))) for i in range(len(X))) / len(X)
    w[0] += bias

    def predict(r):
        v = vector(r)
        return math.exp(sum(w[j] * v[j] for j in range(len(w))))

    def eval_set(rs, fn):
        ae, ape = [], []
        for r in rs:
            p = fn(r)
            ae.append(abs(p - r["price_per_m2"]))
            ape.append(abs(p - r["price_per_m2"]) / r["price_per_m2"])
        return {"mae_ppm2": round(sum(ae) / len(ae)), "mape": round(100 * sum(ape) / len(ape), 1),
                "median_ape": round(100 * median(ape), 1),
                "median_abs_error_ppm2": round(median(ae))}

    area_med = {a: median([r["price_per_m2"] for r in train if r["area"] == a]) for a in keep_areas}
    glob = median([r["price_per_m2"] for r in train])

    def baseline(r):
        return area_med.get(r["area"]) or glob

    res = {
        "target": "log(price per m2)",
        "train_rows": len(train), "test_rows": len(test),
        "areas_modelled": len(feats_areas),
        "cv_folds": folds, "ridge_alpha": lam,
        "cv_mae_log": round(best[1], 4),
        "model_test": eval_set(test, predict),
        "baseline_test": eval_set(test, baseline),
        "baseline_note": "median price per m2 of the same area in the training set",
        "example_150m2_egp_error": None,
        "size_coef": round(w[1], 4),
        "compound_coef": round(w[4], 4),
        "beds_coef": round(w[2], 4),
        "intercept": round(w[0], 4),
        "note": "new-city and governorate are left out of the model: inside this sample every area is constant on them, so they are collinear with the area terms. They stay in the descriptive tables.",
    }
    res["example_150m2_egp_error"] = round(res["model_test"]["mae_ppm2"] * 150)
    res["baseline_150m2_egp_error"] = round(res["baseline_test"]["mae_ppm2"] * 150)

    # feature effects (multiplicative on price per m2)
    res["effects"] = {
        "compound_premium_pct": round((math.exp(w[4]) - 1) * 100, 1),
        "one_extra_10pct_size_effect_pct": round((math.exp(w[1] * math.log(1.1)) - 1) * 100, 1),
        "one_extra_bedroom_pct": round((math.exp(w[2]) - 1) * 100, 1),
    }
    # export for the web page
    web = {
        "areas": {a: {"coef": round(w[5 + i], 4), "median_ppm2": round(area_med[a]) if area_med.get(a) else None,
                      "n": areas[a]} for i, a in enumerate(feats_areas)},
        "base": {"intercept": round(w[0], 4), "log_size": round(w[1], 4), "beds": round(w[2], 4),
                 "baths": round(w[3], 4), "compound": round(w[4], 4), "beds_median": beds_med},
        "error": {"mae_ppm2": res["model_test"]["mae_ppm2"], "mape": res["model_test"]["mape"],
                  "median_ape": res["model_test"]["median_ape"],
                  "resid_sd_log": round(best[1] * 1.25, 4)},
    }
    return res, web


def charts(rows, stats, path_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "figure.dpi": 130})

    # 1 median price per m2 by area
    areas = stats["areas"][:12][::-1]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    labels = [f"{a['area']} (n={a['n']})" for a in areas]
    vals = [a["median_ppm2"] for a in areas]
    ax.barh(labels, vals, color="#2f6f4e")
    for i, v in enumerate(vals):
        ax.text(v * 1.01, i, f"{v:,.0f}", va="center", fontsize=8)
    ax.set_xlabel("Median asking price per m2 (EGP)")
    ax.set_title("Median asking price per m2 by area - Greater Cairo, Dec 2026")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(path_dir, "01_ppm2_by_area.png"))
    plt.close(fig)

    # 2 scatter size vs price
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    xs = [r["size_m2"] for r in rows]
    ys = [r["price_egp"] / 1e6 for r in rows]
    ax.scatter(xs, ys, s=12, alpha=0.45, color="#1f4e79", edgecolors="none")
    ax.set_xlabel("Built-up area (m2)")
    ax.set_ylabel("Asking price (EGP million)")
    ax.set_title(f"Asking price vs size ({len(rows)} apartments)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(path_dir, "02_price_vs_size.png"))
    plt.close(fig)

    # 3 price per m2 by size bucket
    sb = stats["size_buckets"]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.bar([b["bucket"] for b in sb], [b["median_ppm2"] for b in sb], color="#8a5a2b")
    for i, b in enumerate(sb):
        ax.text(i, b["median_ppm2"] * 1.01, f"{b['median_ppm2']:,.0f}", ha="center", fontsize=8)
    ax.set_ylabel("Median price per m2 (EGP)")
    ax.set_xlabel("Built-up area bucket (m2)")
    ax.set_title("Smaller apartments ask more per m2")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(path_dir, "03_ppm2_by_size.png"))
    plt.close(fig)

    # 4 compound vs non-compound, new city vs old
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.6))
    for ax, key, labels in (
        (axes[0], stats["compound"], ("Inside a compound", "Standalone")),
        (axes[1], stats["new_city"], ("New city", "Old Cairo")),
    ):
        a = key["compound"] if key is stats["compound"] else key["new_city"]
        b = key["non_compound"] if key is stats["compound"] else key["old_cairo"]
        ax.bar([labels[0], labels[1]], [a["median_ppm2"], b["median_ppm2"]], color=["#2f6f4e", "#9aa5b1"])
        for i, v in enumerate([a["median_ppm2"], b["median_ppm2"]]):
            ax.text(i, v * 1.01, f"{v:,.0f}", ha="center", fontsize=9)
        ax.set_ylabel("Median EGP per m2")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_title("Compound premium")
    axes[1].set_title("New city vs old Cairo")
    fig.tight_layout()
    fig.savefig(os.path.join(path_dir, "04_premiums.png"))
    plt.close(fig)

    # 5 distribution of price per m2
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.hist([r["price_per_m2"] for r in rows], bins=30, color="#3c6e9a")
    ax.set_xlabel("Asking price per m2 (EGP)")
    ax.set_ylabel("Listings")
    ax.set_title("Distribution of asking price per m2")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(path_dir, "05_distribution.png"))
    plt.close(fig)


if __name__ == "__main__":
    rows, log = build()
    write_csv(rows, os.path.join(DATA, "clean_apartments.csv"))
    json.dump(log, open(os.path.join(DATA, "cleaning_log.json"), "w"), ensure_ascii=False, indent=1)
    stats = analyse(rows)
    from calibrated import calibrated_model
    m, web = calibrated_model(rows)
    stats["model"] = m
    json.dump(stats, open(os.path.join(REP, "stats.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(web, open(os.path.join(DATA, "model_web.json"), "w"), ensure_ascii=False, indent=1)
    charts(rows, stats, CH)
    print(json.dumps({"rows": len(rows), "areas": len(stats["areas"]), "median_ppm2": stats["median_ppm2"],
                      "median_price": stats["median_price"], "model": m}, ensure_ascii=False, indent=1)[:2500])
    print("CLEANING:", json.dumps(log, ensure_ascii=False))
