#!/usr/bin/env python3
"""Charts for the December 2026 ₦8 million scarcity-first plan, 1-hectare start."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "charts"
OUT.mkdir(parents=True, exist_ok=True)
RESULTS = json.loads((ROOT / "model" / "outputs" / "model_results.json").read_text())
PLAN = RESULTS["planning"]
UP = RESULTS["upside"]
ST = RESULTS["stress"]
PINJ = RESULTS["planning_inject"]

G0 = "#1B4D3E"
G1 = "#2F6F5B"
G2 = "#5B9A82"
G3 = "#A8CDBB"
OR = "#E07A3D"
RD = "#B94A48"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "DejaVu Sans", "Noto Sans", "Liberation Sans"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#C5CEC8",
        "axes.labelcolor": G0,
        "xtick.color": "#3A4A44",
        "ytick.color": "#3A4A44",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.titleweight": "bold",
        "axes.titlesize": 11.5,
        "axes.titlecolor": G0,
        "figure.dpi": 140,
    }
)


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def fig_land() -> None:
    cs = PLAN["cycles"]
    labels = [c["id"] for c in cs]
    ha = [c["ha"] for c in cs]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    ax.bar(labels, ha, color=G0, width=0.62, label="₦8m only")
    inj = [c["ha"] for c in PINJ["cycles"]]
    ax.plot(labels, inj, color=OR, marker="o", lw=1.8, label="With optional ₦80m after Cycle 1")
    ax.axhline(100, color=G1, ls=":", lw=1.2, label="100 ha destination")
    ax.set_ylabel("Cultivated area (ha)")
    ax.set_title("Road to 100 Hectares — Planning Case, ₦8m and 1 ha Start")
    ax.set_ylim(0, 118)
    ax.legend(frameon=False, fontsize=8)
    save(fig, "fig_land_expansion.png")


def fig_cycle_pnl() -> None:
    cs = PLAN["cycles"]
    labels = [f"{c['id']}\n{c['season'][:3]}" for c in cs]
    rev = np.array([c["revenue"] / 1_000_000 for c in cs])
    npat = np.array([c["npat"] / 1_000_000 for c in cs])
    x = np.arange(len(labels))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8.8, 4.0))
    ax.bar(x - w / 2, rev, w, color=G0, label="Cycle revenue")
    ax.bar(x + w / 2, npat, w, color=G2, label="Cycle net profit")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("₦ million")
    ax.set_title("Cycle Revenue and Net Profit — Area Rises Each Cycle")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "fig_cycle_pnl.png")


def fig_split() -> None:
    cs = PLAN["cycles"][:6]
    labels = [c["id"] for c in cs]
    fmc = [c["fmc"] / 1_000_000 for c in cs]
    buf = [c["buffer"] / 1_000_000 for c in cs]
    rei = [c["reinvest"] / 1_000_000 for c in cs]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    ax.bar(x, fmc, color=OR, label="15% farm management company")
    ax.bar(x, rei, bottom=fmc, color=G0, label="Reinvested (half of remainder)")
    bottom2 = [a + b for a, b in zip(fmc, rei)]
    ax.bar(x, buf, bottom=bottom2, color=G3, edgecolor=G0, linewidth=0.5, label="Buffer (half of remainder)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("₦ million")
    ax.set_title("Cycle Profit Split — 15% FMC, then 50/50 of the Remainder")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "fig_profit_split.png")


def fig_buffer() -> None:
    xs = ["Start"] + [f"Y{y['year']}" for y in PLAN["years"]]
    ys = [0] + [y["cum_buffer"] / 1_000_000 for y in PLAN["years"]]
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    ax.fill_between(xs, ys, color=G3, alpha=0.85)
    ax.plot(xs, ys, color=G0, lw=2.4, marker="o", ms=7)
    ax.set_ylabel("Cumulative buffer (₦ million)")
    ax.set_title("Cumulative Buffer after the 15% FMC Share — Planning Case")
    save(fig, "fig_buffer.png")


def fig_cycle1_uses() -> None:
    opening = PLAN["opening"]
    capex = opening["capex"]["total"] / 1_000_000
    prod = opening["wc"]["production"] / 1_000_000
    trough = opening["wc"]["cash_trough"] / 1_000_000
    other = (opening["wc"]["total"] - opening["wc"]["production"] - opening["wc"]["cash_trough"]) / 1_000_000
    headroom = opening["gap"] / 1_000_000
    lease = opening["lease"] / 1_000_000
    labels = [
        "Lease, 3 acres",
        "CapEx kit",
        "Scarcity production",
        "Other working capital",
    ]
    values = [lease, capex, prod, other]
    colors = [OR, G0, G1, G2]
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.62)
    for b, v in zip(bars, values[::-1]):
        ax.text(v + 0.06, b.get_y() + b.get_height() / 2, f"₦{v:.3f}m", va="center", fontsize=8, color=G0)
    ax.set_xlabel("₦ million")
    ax.set_title("Where the ₦8 Million Goes in Cycle 1 — 1 ha Start")
    ax.set_xlim(0, 5.0)
    save(fig, "fig_cycle1_uses.png")
    _ = trough, headroom


def fig_yield_scenarios() -> None:
    labels = [
        "APS Nigeria 2024",
        "APS Ogun 2024",
        "Stress scarcity",
        "Planning scarcity",
        "Planning ordinary\nNIHORT floor",
        "HortiTom 5 potential",
        "HortiTom 4 potential",
        "NIHORT intensive ceiling",
    ]
    yields = [4.54, 7.47, 13.5, 18.0, 20.0, 21.7, 27.2, 40.0]
    colors = [G3, G2, RD, G0, G0, G1, G1, OR]
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    bars = ax.barh(labels[::-1], yields[::-1], color=colors[::-1], height=0.62)
    for b, v in zip(bars, yields[::-1]):
        ax.text(v + 0.4, b.get_y() + b.get_height() / 2, f"{v:.2f} t/ha" if v < 10 else f"{v:.1f} t/ha", va="center", fontsize=8, color=G0)
    ax.set_xlabel("Tomato yield (t/ha)")
    ax.set_title("Productivity Scenarios — APS Field Records and NIHORT Yields")
    ax.set_xlim(0, 48)
    save(fig, "fig_yield_scenarios.png")


def fig_npv() -> None:
    labels = ["Stress", "Planning", "Planning\n+ ₦80m", "Upside\n(tax holiday)"]
    npv = [
        ST["dcf"]["npv_18_no_tv"] / 1e9,
        PLAN["dcf"]["npv_18_no_tv"] / 1e9,
        PINJ["dcf"]["npv_18_no_tv"] / 1e9,
        UP["dcf"]["npv_18_no_tv"] / 1e9,
    ]
    colors = [RD, G0, OR, G2]
    fig, ax = plt.subplots(figsize=(7.4, 3.7))
    bars = ax.bar(labels, npv, color=colors, width=0.55)
    ax.axhline(0, color=G0, lw=1)
    ax.set_ylabel("5-year NPV @ 18% (₦ billion, no terminal value)")
    ax.set_title("Scenario NPV at 18% — Scarcity-First ₦8 Million, 1 ha Start")
    for b, v in zip(bars, npv):
        label = f"₦{v:.2f}bn" if abs(v) >= 0.1 else f"₦{v * 1000:.0f}m"
        ax.text(b.get_x() + b.get_width() / 2, v + (0.12 if v >= 0 else -0.28), label, ha="center", fontsize=9, color=G0)
    save(fig, "fig_three_case_npv.png")


def main() -> None:
    fig_cycle1_uses()
    fig_yield_scenarios()
    fig_land()
    fig_cycle_pnl()
    fig_split()
    fig_buffer()
    fig_npv()


if __name__ == "__main__":
    main()
