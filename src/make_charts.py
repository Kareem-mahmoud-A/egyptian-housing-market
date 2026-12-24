"""Draw the results charts from the committed clean data, in the dashboard's own palette.

Two sets are produced:
  charts/0N_*.png   desktop, 960px wide
  charts/m0N_*.png  mobile, drawn at true phone width (372px) so the type stays legible
                    instead of being scaled down into an unreadable thumbnail

Run from the repo root: python3 src/make_charts.py
Reads data/clean_apartments.csv. No in-image titles: the pages supply the headings,
so nothing can be clipped at the canvas edge.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy
import pandas as pd
from matplotlib.ticker import FuncFormatter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "charts")
os.makedirs(OUT, exist_ok=True)

INK = "#1d2a24"
MUTED = "#6b7770"
GRID = "#ece8df"
GREEN = "#2f6f4e"
BRONZE = "#b0763a"
BLUE = "#3c6e9a"
GREY = "#9aa5b1"

thousands = FuncFormatter(lambda v, _: f"{int(v):,}")
compact = FuncFormatter(lambda v, _: "0" if v == 0 else f"{int(round(v / 1000))}k")


def setup(tick, label, annot):
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": tick,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.labelsize": label,
        "axes.edgecolor": GRID,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": tick,
        "ytick.labelsize": tick,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.titlesize": label + 1,
        "axes.titlecolor": INK,
    })
    return annot


def new_fig(w, h, pad):
    fig, ax = plt.subplots(figsize=(w, h), dpi=100)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=pad)
    return fig, ax


df = pd.read_csv(os.path.join(BASE, "data/clean_apartments.csv"))
df["price_per_m2"] = df["price_egp"] / df["size_m2"]

# shared aggregates, so both sets of charts show identical numbers
g = (df.groupby("area")["price_per_m2"]
       .agg(["size", "median"])
       .rename(columns={"size": "n", "median": "med"}))
top_all = g[g["n"] >= 5].sort_values("med", ascending=False)

BUCKETS = [(25, 90), (90, 130), (130, 180), (180, 250), (250, 400)]
bucket_labels, bucket_meds = [], []
for lo, hi in BUCKETS:
    m = df[(df["size_m2"] >= lo) & (df["size_m2"] < hi)]["price_per_m2"]
    bucket_labels.append(f"{lo}-{hi}")
    bucket_meds.append(float(m.median()))

comp_in = float(df[df["is_compound"] == 1]["price_per_m2"].median())
comp_out = float(df[df["is_compound"] == 0]["price_per_m2"].median())
new_city = float(df[df["is_new_city"] == 1]["price_per_m2"].median())
old_city = float(df[df["is_new_city"] == 0]["price_per_m2"].median())


def render(mobile):
    suffix = "m" if mobile else ""
    if mobile:
        annot = setup(tick=7.5, label=8, annot=7)
        top_n, bins = 8, 16
        wide, tall = 3.72, 2.7
        pad = 0.4
    else:
        annot = setup(tick=10.5, label=11, annot=9.5)
        top_n, bins = 12, 26
        wide, tall = 9.6, 5.2
        pad = 1.2

    # 1) median price per m2 by area
    top = top_all.head(top_n).sort_values("med")
    fig, ax = new_fig(wide, tall, pad)
    bars = ax.barh(top.index, top["med"], color=GREEN, height=0.62)
    for bar, (_, row) in zip(bars, top.iterrows()):
        ax.text(bar.get_width() + top["med"].max() * 0.015, bar.get_y() + bar.get_height() / 2,
                f"{int(round(row['med'])):,}", va="center", ha="left", fontsize=annot, color=MUTED)
    ax.set_xlabel("Median asking price per m² (EGP)")
    ax.xaxis.set_major_formatter(compact if mobile else thousands)
    ax.grid(axis="x", color=GRID)
    ax.set_xlim(0, top["med"].max() * (1.30 if mobile else 1.16))
    fig.tight_layout(pad=pad)
    fig.savefig(os.path.join(OUT, f"{suffix}01_ppm2_by_area.png"))
    plt.close(fig)

    # 2) price against size
    fig, ax = new_fig(wide, tall, pad)
    ax.scatter(df["size_m2"], df["price_egp"] / 1e6, s=6 if mobile else 7,
               color=BLUE, alpha=0.35, linewidths=0)
    slope, intercept = [float(v) for v in numpy.polyfit(df["size_m2"], df["price_egp"] / 1e6, 1)]
    xs = [float(df["size_m2"].min()), float(df["size_m2"].max())]
    ax.plot(xs, [slope * x + intercept for x in xs], color=BRONZE, linewidth=2)
    ax.set_xlabel("Size (m²)")
    ax.set_ylabel("Asking price (EGP million)")
    ax.grid(color=GRID)
    fig.tight_layout(pad=pad)
    fig.savefig(os.path.join(OUT, f"{suffix}02_price_vs_size.png"))
    plt.close(fig)

    # 3) median price per m2 by size bucket
    fig, ax = new_fig(wide, tall, pad)
    bars = ax.bar(bucket_labels, bucket_meds, color=BRONZE, width=0.62)
    for bar, v in zip(bars, bucket_meds):
        ax.text(bar.get_x() + bar.get_width() / 2, v + max(bucket_meds) * 0.02, f"{int(round(v)):,}",
                ha="center", va="bottom", fontsize=annot, color=MUTED)
    ax.set_xlabel("Built-up area (m²)")
    ax.set_ylabel("Median price per m² (EGP)")
    ax.yaxis.set_major_formatter(compact if mobile else thousands)
    ax.grid(axis="y", color=GRID)
    ax.set_ylim(0, max(bucket_meds) * 1.14)
    fig.tight_layout(pad=pad)
    fig.savefig(os.path.join(OUT, f"{suffix}03_ppm2_by_size.png"))
    plt.close(fig)

    # 4) compound premium and the new-city premium
    panels = [
        ("Compound premium", ["Inside a compound", "Standalone"], [comp_in, comp_out]),
        ("New city vs old Cairo", ["New city", "Old Cairo"], [new_city, old_city]),
    ]
    if mobile:
        fig, axes = plt.subplots(2, 1, figsize=(wide, 5.0), dpi=100)
    else:
        fig, axes = plt.subplots(1, 2, figsize=(wide, 4.6), dpi=100)
    for ax, (title, names, vals) in zip(axes, panels):
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        bars = ax.bar(names, vals, color=[GREEN, GREY], width=0.5)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + max(vals) * 0.025, f"{int(round(v)):,}",
                    ha="center", va="bottom", fontsize=annot, color=MUTED)
        ax.set_title(title, pad=8 if mobile else 10)
        ax.set_ylabel("Median EGP per m²")
        ax.yaxis.set_major_formatter(compact if mobile else thousands)
        ax.grid(axis="y", color=GRID)
        ax.set_ylim(0, max(vals) * 1.16)
    fig.tight_layout(pad=pad)
    fig.savefig(os.path.join(OUT, f"{suffix}04_premiums.png"))
    plt.close(fig)

    # 5) distribution of price per m2
    fig, ax = new_fig(wide, tall if mobile else 4.8, pad)
    ax.hist(df["price_per_m2"], bins=bins, range=(0, 260000), color=BLUE,
            edgecolor="white", linewidth=0.6)
    ax.set_xlabel("Asking price per m² (EGP)")
    ax.set_ylabel("Apartments")
    ax.xaxis.set_major_formatter(compact if mobile else thousands)
    ax.grid(axis="y", color=GRID)
    fig.tight_layout(pad=pad)
    fig.savefig(os.path.join(OUT, f"{suffix}05_distribution.png"))
    plt.close(fig)

    return top


top_desktop = render(mobile=False)
render(mobile=True)

print("apartments", len(df))
print("top areas:", [(i, int(r["n"]), int(round(r["med"]))) for i, r in top_desktop.iterrows()])
print("size buckets:", list(zip(bucket_labels, [int(round(v)) for v in bucket_meds])))
print("compound", int(comp_in), int(comp_out), "new city", int(new_city), int(old_city))
