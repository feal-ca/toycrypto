"""Figures 3-6 from data/*.csv, plus RESULTS.json with the fitted numbers.

    python3 -m figures.make_figures
"""
from __future__ import annotations

import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from toycrypto.ecc import random_prime_order_curve

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "figures"

INK, MUTED, GRID = "#1f2328", "#6e7781", "#d0d7de"
C1, C2, C3, C4 = "#0b6e99", "#d9480f", "#2b8a3e", "#7048e8"
SEC_PER_YEAR = 365.25 * 24 * 3600
AGE_UNIVERSE_YEARS = 1.38e10

plt.rcParams.update({
    "font.size": 12, "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "figure.dpi": 150, "savefig.bbox": "tight",
})


def load(name):
    with open(DATA / name) as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in ("bits", "seconds", "ops", "ok", "n_bits"):
            if k in r:
                r[k] = float(r[k])
    return rows


def by_bits(rows, method):
    g = defaultdict(list)
    for r in rows:
        if r["method"] == method:
            g[int(r["bits"])].append(r)
    bits = np.array(sorted(g))
    med_t = np.array([np.median([r["seconds"] for r in g[b]]) for b in bits])
    med_ops = np.array([np.median([r["ops"] for r in g[b]]) for b in bits])
    return bits, med_t, med_ops, g


def fit_log2(bits, y, min_bits=0):
    """Least squares on log2(y) = a + s * bits, for bits >= min_bits."""
    m = bits >= min_bits
    s, a = np.polyfit(bits[m], np.log2(y[m]), 1)
    return a, s


def gnfs_log2_ops(nbits):
    """log2 of L_N[1/3, (64/9)^(1/3)], the heuristic GNFS cost, o(1) dropped."""
    lnN = nbits * math.log(2)
    return (64 / 9) ** (1 / 3) * lnN ** (1 / 3) * math.log(lnN) ** (2 / 3) / math.log(2)


def fig_factoring(res):
    rows = load("e1_factoring.csv")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    out = {}
    for method, color, label, min_bits in (("trial", C2, "trial division", 32), ("rho", C1, "Pollard rho", 56)):
        bits, t, _, g = by_bits(rows, method)
        xs = [r["bits"] for b in bits for r in g[b]]
        ys = [r["seconds"] for b in bits for r in g[b]]
        ax.scatter(xs, np.log10(ys), s=10, color=color, alpha=0.35, lw=0)
        ax.plot(bits, np.log10(t), "o", color=color, ms=5, label=f"{label} (median of {len(g[bits[0]])})")
        a, s = fit_log2(bits, t, min_bits)
        out[method] = dict(log2_sec_intercept=a, slope_log2_sec_per_bit=s, fit_from_bits=min_bits,
                           max_bits=int(bits.max()), median_sec_at_max=float(t[-1]))
        xx = np.linspace(min_bits, 2048, 400)
        ax.plot(xx, (a + s * xx) * math.log10(2), "--", color=color, lw=1.2)
    # GNFS anchored to RSA-250 (829 bits): ~2700 core-years (Boudot et al. 2020).
    anchor = math.log2(2700 * SEC_PER_YEAR) - gnfs_log2_ops(829)
    xx = np.linspace(200, 2048, 300)
    ax.plot(xx, [(anchor + gnfs_log2_ops(b)) * math.log10(2) for b in xx], color=C3, lw=2,
            label="number field sieve (scaled to RSA-250 record)")
    ax.plot([829], [math.log10(2700 * SEC_PER_YEAR)], "*", color=C3, ms=12)
    gnfs2048 = anchor + gnfs_log2_ops(2048)
    out["gnfs"] = dict(anchor_core_years_at_829=2700, log2_core_sec_2048=gnfs2048,
                       core_years_2048=2 ** gnfs2048 / SEC_PER_YEAR)
    out["rho_2048_log10_years"] = (out["rho"]["log2_sec_intercept"] + out["rho"]["slope_log2_sec_per_bit"] * 2048) * math.log10(2) - math.log10(SEC_PER_YEAR)
    ax.axhline(math.log10(AGE_UNIVERSE_YEARS * SEC_PER_YEAR), color=MUTED, lw=1)
    ax.text(30, math.log10(AGE_UNIVERSE_YEARS * SEC_PER_YEAR) + 4, "age of the universe", color=MUTED, fontsize=10)
    ax.axvline(2048, color=MUTED, lw=1, ls=":")
    ax.text(2030, -4, "RSA-2048", color=MUTED, fontsize=10, ha="right")
    ax.set_xlim(0, 2100)
    ax.set_ylim(-6, 300)
    ax.set_xlabel("size of N (bits)")
    ax.set_ylabel("log10 seconds on one laptop core")
    ax.set_title("Factoring N = p x q: measured up to ~100 bits, dashed lines extrapolated", loc="left", fontsize=12)
    ax.legend(frameon=False, loc="upper left", fontsize=10)
    fig.savefig(OUT / "fig3_factoring.png")
    plt.close(fig)
    res["factoring"] = out


def fig_curve_points(res):
    rng = random.Random(7)
    while True:
        E, G, n = random_prime_order_curve(9, rng)  # p around 260-510
        if E.p > 400:
            break
    pts = E.points()
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.scatter([x for x, _ in pts], [y for _, y in pts], s=9, color=C1, lw=0)
    walk = [G]
    for _ in range(5):
        walk.append(E.add(walk[-1], G))
    for i in range(len(walk) - 1):
        ax.annotate("", xy=walk[i + 1], xytext=walk[i],
                    arrowprops=dict(arrowstyle="-|>", color=C2, lw=1.3, shrinkA=4, shrinkB=4))
    for i, P in enumerate(walk, 1):
        ax.plot(*P, "o", color=C2, ms=7)
        ax.annotate("G" if i == 1 else f"{i}G", P, textcoords="offset points", xytext=(6, 6),
                    color=C2, fontsize=11, fontweight="bold")
    ax.axhline(E.p / 2, color=GRID, lw=1)
    ax.set_xlim(-5, E.p + 5)
    ax.set_ylim(-5, E.p + 5)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(f"y² = x³ + {E.a}x + {E.b} over the integers mod {E.p}: {n} points (counting ∞)",
                 loc="left", fontsize=11)
    fig.savefig(OUT / "fig4_curve_points.png")
    plt.close(fig)
    res["curve_points"] = dict(p=E.p, a=E.a, b=E.b, order=n, G=list(G), walk=[list(P) for P in walk])


def fig_ecdlp(res):
    rows = load("e2_ecdlp.csv")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    out = {}
    for method, color, label in (("bsgs", C4, "baby-step giant-step"), ("rho", C1, "Pollard rho")):
        bits, t, ops, g = by_bits(rows, method)
        xs = [r["bits"] for b in bits for r in g[b]]
        ys = [r["seconds"] for b in bits for r in g[b]]
        xo = [r["ops"] for b in bits for r in g[b]]
        ax.scatter(xs, np.log2(xo), s=12, color=color, alpha=0.35, lw=0)
        ax.plot(bits, np.log2(ops), "o", color=color, ms=6, label=f"{label} (median of {len(g[bits[0]])})")
        a, s = fit_log2(bits, t, 24)
        ao, so = fit_log2(bits, ops, 24)
        xx = np.linspace(16, bits.max(), 50)
        ax.plot(xx, ao + so * xx, "--", color=color, lw=1.2)
        allops = np.array([r["ops"] for r in rows if r["method"] == method and r["bits"] >= 24])
        allsec = np.array([r["seconds"] for r in rows if r["method"] == method and r["bits"] >= 24])
        out[method] = dict(slope_log2_sec_per_bit=s, log2_sec_intercept=a, slope_log2_ops_per_bit=so,
                           max_bits=int(bits.max()), median_sec_at_max=float(t[-1]),
                           median_ops_at_max=float(ops[-1]),
                           us_per_op=float(np.median(allsec / allops) * 1e6))
    tp = json.loads((DATA / "throughput.json").read_text())
    ax.set_xlabel("size of the group order n (bits)")
    ax.set_ylabel("log2 point additions")
    s = out["rho"]["slope_log2_ops_per_bit"]
    ax.set_title(f"Elliptic-curve discrete log: work doubles every ~{1 / s:.1f} bits (slope {s:.2f})",
                 loc="left", fontsize=12)
    sec = ax.secondary_yaxis("right", functions=(
        lambda y: y - math.log2(tp["single_core_ops_per_sec"]),
        lambda y: y + math.log2(tp["single_core_ops_per_sec"])))
    sec.set_ylabel("log2 seconds, one core")
    out["throughput"] = tp
    ax.legend(frameon=False, loc="upper left", fontsize=10)
    fig.savefig(OUT / "fig5_ecdlp.png")
    plt.close(fig)
    res["ecdlp"] = out


def fig_margin(res):
    """Years for Pollard rho at a given security level, at our measured rate."""
    tp = res["ecdlp"]["throughput"]
    rate_all = tp["all_cpus_ops_per_sec"]  # point additions per second, whole laptop, this Python code
    # Pollard rho needs about sqrt(pi n / 2) steps; the bar for "2^b" uses 2^b additions.
    levels = [(64, "2^64"), (80, "2^80"), (100, "2^100"), (112, "2^112\n(RSA-2048)"),
              (128, "2^128\n(P-256 as believed)"), (192, "2^192\n(P-384)")]
    years = [2 ** b / rate_all / SEC_PER_YEAR for b, _ in levels]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = np.arange(len(levels))
    colors = [C2 if b == 128 else C1 for b, _ in levels]
    ax.barh(y, np.log10(years), color=colors, height=0.6)
    for yi, yr in zip(y, years):
        ax.text(max(np.log10(yr), 0) + 0.8, yi, human_years(yr), va="center", fontsize=10)
    ax.axvline(math.log10(AGE_UNIVERSE_YEARS), color=MUTED, lw=1)
    ax.text(math.log10(AGE_UNIVERSE_YEARS) + 0.5, -0.58, "age of the universe",
            color=MUTED, fontsize=9, va="bottom")
    ax.set_yticks(y, [l for _, l in levels])
    ax.invert_yaxis()
    ax.set_xlabel(f"log10 years on this laptop, at {rate_all / 1e6:.1f} million operations per second")
    ax.grid(axis="y", visible=False)
    ax.set_title("What a security level buys: the same attack at different sizes", loc="left", fontsize=12, pad=18)
    fig.savefig(OUT / "fig6_security_margin.png")
    plt.close(fig)
    res["margin"] = dict(laptop_ops_per_sec=rate_all,
                         years={lab.split("\n")[0]: yr for (_, lab), yr in zip(levels, years)})


def human_years(y):
    if y < 1 / 365.25:
        return f"{y * 365.25 * 24:.1f} hours"
    if y < 1:
        return f"{y * 365.25:.0f} days"
    if y < 1e4:
        return f"{y:,.0f} years"
    return f"10^{math.log10(y):.0f} years"


def lwe_summary(res):
    rows = list(csv.DictReader(open(DATA / "e3_lwe.csv")))
    res["lwe"] = [dict(sigma=float(r["sigma"]), error_rate=int(r["errors"]) / int(r["trials"])) for r in rows]


def main():
    res = {}
    fig_factoring(res)
    fig_curve_points(res)
    fig_ecdlp(res)
    fig_margin(res)
    lwe_summary(res)
    (ROOT / "RESULTS.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
