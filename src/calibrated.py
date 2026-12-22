import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Price-per-m2 estimator: ridge regression on log(price per m2) with area fixed
effects, size, bedrooms, bathrooms and a compound flag, then a per-area
calibration factor so that at an area's median size the estimate lands on that
area's observed median price per m2.

Error is measured on a held-out 20% split, against the plain "area median" rule
as the baseline.
"""
import math
import random

from pipeline import ols_fit, median


def calibrated_model(rows):
    by_area = {}
    for r in rows:
        by_area.setdefault(r["area"], []).append(r)
    keep = sorted([a for a, rs in by_area.items() if len(rs) >= 8])

    data = [r for r in rows if r["area"] in keep]
    random.Random(7).shuffle(data)
    cut = int(len(data) * 0.8)
    train, test = data[:cut], data[cut:]

    beds_med = median([r["bedrooms"] for r in train if r["bedrooms"] is not None]) or 3

    def vector(r):
        v = [1.0, math.log(r["size_m2"]),
             (r["bedrooms"] if r["bedrooms"] is not None else beds_med),
             (r["bathrooms"] if r["bathrooms"] is not None else 2),
             r["is_compound"]]
        v += [1.0 if r["area"] == a else 0.0 for a in keep]
        return v

    X = [vector(r) for r in train]
    y = [math.log(r["price_per_m2"]) for r in train]

    best = None
    for lam in (0.03, 0.1, 0.3, 1.0, 3.0, 10.0):
        errs = []
        for f in range(5):
            tr = [i for i in range(len(train)) if i % 5 != f]
            te = [i for i in range(len(train)) if i % 5 == f]
            w = ols_fit([X[i] for i in tr], [y[i] for i in tr], lam)
            for i in te:
                pred = sum(w[j] * X[i][j] for j in range(len(w)))
                errs.append(abs(pred - y[i]))
        mae = sum(errs) / len(errs)
        if best is None or mae < best[1]:
            best = (lam, mae)
    lam = best[0]
    w = ols_fit(X, y, lam)

    def raw(r):
        v = vector(r)
        return math.exp(sum(w[j] * v[j] for j in range(len(w))))

    # per-area calibration on the training split only: anchor the estimate at the
    # area's own median size, bedrooms, bathrooms and compound share
    calib = {}
    anchors = {}
    for a in keep:
        rs = [r for r in train if r["area"] == a]
        anchor = {
            "area": a,
            "size_m2": median([r["size_m2"] for r in rs]),
            "bedrooms": median([r["bedrooms"] for r in rs if r["bedrooms"] is not None]),
            "bathrooms": median([r["bathrooms"] for r in rs if r["bathrooms"] is not None]),
            "is_compound": 1 if sum(r["is_compound"] for r in rs) * 2 >= len(rs) else 0,
        }
        target_ppm2 = median([r["price_per_m2"] for r in rs])
        anchors[a] = (anchor["bedrooms"] or beds_med, anchor["bathrooms"] or 2,
                      target_ppm2, anchor["size_m2"])
        base_pred = raw(anchor)
        calib[a] = (target_ppm2 / base_pred) if base_pred else 1.0

    glob = median([r["price_per_m2"] for r in train])

    def predict(r):
        return raw(r) * calib.get(r["area"], 1.0)

    def baseline(r):
        rs = [x["price_per_m2"] for x in train if x["area"] == r["area"]]
        return median(rs) if rs else glob

    def evaluate(rs, fn):
        ae, ape = [], []
        for r in rs:
            p = fn(r)
            ae.append(abs(p - r["price_per_m2"]))
            ape.append(abs(p - r["price_per_m2"]) / r["price_per_m2"])
        return {"mae_ppm2": round(sum(ae) / len(ae)), "mape": round(100 * sum(ape) / len(ape), 1),
                "median_ape": round(100 * median(ape), 1), "median_abs_error_ppm2": round(median(ae))}

    res = {
        "estimator": "ridge on log(price per m2): area, log size, bedrooms, bathrooms, compound; per-area calibration to the observed area median",
        "train_rows": len(train), "test_rows": len(test), "areas_modelled": len(keep),
        "cv_folds": 5, "ridge_alpha": lam, "cv_mae_log": round(best[1], 4),
        "size_elasticity": round(w[1], 3),
        "compound_premium_pct": round((math.exp(w[4]) - 1) * 100, 1),
        "size_effect_plus_10pct": round((1.1 ** w[1] - 1) * 100, 1),
        "beds_effect_per_bedroom_pct": round((math.exp(w[2]) - 1) * 100, 1),
        "model_test": evaluate(test, predict),
        "baseline_test": evaluate(test, baseline),
        "baseline_note": "median price per m2 of the same area in the training set",
    }
    res["example_150m2_egp_error"] = round(res["model_test"]["mae_ppm2"] * 150)
    res["baseline_150m2_egp_error"] = round(res["baseline_test"]["mae_ppm2"] * 150)

    # export for the web page: coefficients + calibration
    web = {
        "areas": {a: {"coef": round(w[5 + i], 4), "calib": round(calib[a], 4),
                      "anchor_beds": anchors[a][0], "anchor_baths": anchors[a][1],
                      "median_ppm2": round(anchors[a][2]),
                      "median_size": round(anchors[a][3]),
                      "n": len(by_area[a])} for i, a in enumerate(keep)},
        "base": {"intercept": round(w[0], 4), "log_size": round(w[1], 4), "beds": round(w[2], 4),
                 "baths": round(w[3], 4), "compound": round(w[4], 4), "beds_median": beds_med},
        "error": {"mae_ppm2": res["model_test"]["mae_ppm2"], "mape": res["model_test"]["mape"],
                  "median_ape": res["model_test"]["median_ape"]},
        "holdout": res["model_test"],
        "baseline": res["baseline_test"],
    }
    return res, web
