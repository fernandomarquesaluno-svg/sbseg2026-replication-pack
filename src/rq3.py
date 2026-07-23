#!/usr/bin/env python3
"""RQ3 — ECDF: how much execution time is needed to find each gov.br bug
(reproduces Figure 2 of the paper).

Derives, from data/errors.csv, one row per DISTINCT JCA MOP violation (canonical
key incl. `source`; 424 bugs across 30 apps) with its first-detection second
(min `time` per key), and draws an ECDF: x = elapsed execution time (log),
y = % of distinct bugs detected by time t. Faint per-app ECDFs sit behind the
aggregate. `time` is seconds since each app's first error (see data/dataset.md).

Usage: uv run src/rq3.py
"""
import csv
import os

import govdata
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator

OUT = os.path.join("outputs", "time_to_first_ecdf.png")

FLOOR = 0.5          # log axis can't show t=0; integer 0s => "<1s" bin at 0.5s
BUDGET = 3600        # 1h/app execution budget
INK = "#1a1a1a"
MUTED = "#6b7280"
GRID = "#e5e7eb"
ACCENT = "#2f56c7"   # single strong accessible blue for the aggregate curve
APP_LINE = "#c9ced6" # recessive gray for per-app curves


def _first_times(errors_csv):
    """canonical key -> (first-detection second, apk)"""
    govdata.ensure_csv()
    first = {}
    with open(errors_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            k = tuple(r[c] for c in govdata.CANONICAL_KEY)
            t = int(r["time"])
            if k not in first or t < first[k][0]:
                first[k] = (t, r["apk"])
    return first


def time_to_first(errors_csv):
    return [t for t, _apk in _first_times(errors_csv).values()]


def by_app(errors_csv):
    by = {}
    for t, apk in _first_times(errors_csv).values():
        by.setdefault(apk, []).append(t)
    return by


def ecdf(times):
    """Return (xs, ys%) step coordinates for the empirical CDF of `times`."""
    xs = sorted(max(t, FLOOR) for t in times)
    n = len(xs)
    ys = [100.0 * (i + 1) / n for i in range(n)]
    return xs, ys


def main():
    src = os.path.join("data", "errors.csv")
    times = time_to_first(src)
    n = len(times)
    per_app = by_app(src)

    fig, ax = plt.subplots(figsize=(9.2, 5.6), dpi=150)

    # --- per-app ECDFs, recessive, behind ---
    for _app, ts in per_app.items():
        xs, ys = ecdf(ts)
        ax.step([FLOOR] + xs, [0] + ys, where="post",
                color=APP_LINE, lw=0.8, alpha=0.55, zorder=1)

    # --- aggregate ECDF, foreground ---
    xs, ys = ecdf(times)
    ax.step([FLOOR] + xs, [0] + ys, where="post",
            color=ACCENT, lw=2.2, zorder=4, solid_capstyle="round",
            label=f"All distinct bugs (n={n})")
    ax.plot([], [], color=APP_LINE, lw=0.9, alpha=0.8,
            label=f"Per app ({len(per_app)} apps)")

    # --- 1h budget marker ---
    ax.axvline(BUDGET, color=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=2)
    ax.text(BUDGET * 0.94, 34, "1h/app budget", rotation=90,
            ha="right", va="bottom", color=MUTED, fontsize=8.5)

    # --- selective milestone annotations ---
    def frac_le(thr):
        return 100.0 * sum(1 for t in times if t <= thr) / n
    milestones = [
        (1, "<1s: {:.0f}%".format(frac_le(1)), 8, 12),
        (30, "30s: {:.0f}%".format(frac_le(30)), 10, -22),
        (600, "10min: {:.0f}%".format(frac_le(600)), 10, -22),
    ]
    for x, txt, dx, dy in milestones:
        y = frac_le(x)
        ax.plot(max(x, FLOOR), y, "o", color=ACCENT, ms=5, zorder=5)
        ax.annotate(txt, (max(x, FLOOR), y), textcoords="offset points",
                    xytext=(dx, dy), fontsize=9, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    last = max(times)
    ax.annotate("last bug: {:.0f} min".format(last / 60),
                (max(last, FLOOR), 100), textcoords="offset points",
                xytext=(-12, -16), ha="right", fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))

    # --- axes ---
    ax.set_xscale("log")
    ax.set_xlim(FLOOR, BUDGET * 1.15)
    ax.set_ylim(0, 103)
    ticks = [FLOOR, 1, 10, 60, 600, 3600]
    labels = ["<1s", "1s", "10s", "1min", "10min", "1h"]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticklabels(labels)
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([f"{y}%" for y in range(0, 101, 20)])

    ax.set_xlabel("Elapsed execution time to first detection (log scale)",
                  fontsize=10.5, color=INK)
    ax.set_ylabel("Distinct bugs detected", fontsize=10.5, color=INK)
    ax.set_title("Time to find each gov.br bug — RV4Android + APE (1h/app, JCA specs)",
                 fontsize=12, color=INK, pad=12)

    ax.grid(True, which="major", color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9.5)
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_color(INK)

    leg = ax.legend(loc="lower center", bbox_to_anchor=(0.55, 0.02),
                    frameon=False, fontsize=9.5)
    for t in leg.get_texts():
        t.set_color(INK)

    fig.text(0.99, 0.01,
             "Caveat: app19 logcat truncated (~3.6 min span); its tail may be understated.",
             ha="right", va="bottom", fontsize=7, color=MUTED)

    fig.tight_layout()
    os.makedirs("outputs", exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    print(f"n={n} bugs, {len(per_app)} apps  ->  {OUT}")


if __name__ == "__main__":
    main()
