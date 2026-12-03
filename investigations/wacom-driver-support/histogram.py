#!/usr/bin/env python3
"""Reproduce the audit's 2-year histograms, with optional PNG output."""
import argparse
import json
import math
import statistics
from pathlib import Path

PLATFORMS = ("Windows", "macOS")
POSSIBLE_DUPLICATE = "wacom.tablet.dtz1200"


def summarize(audit, explicit_only=False):
    values = {os: [] for os in PLATFORMS}
    seen = set()
    for model in audit["Models"]:
        entity = model["EntityId"]
        if entity in seen:
            raise ValueError(f"Duplicate EntityId: {entity}")
        seen.add(entity)
        if entity == POSSIBLE_DUPLICATE:
            continue
        for os in PLATFORMS:
            assessment = model[os]
            span = assessment["ObservedYears"]
            if assessment["Status"] != "Ended" or not span or span["LowerBoundOnly"]:
                continue
            if explicit_only and not assessment["FirstExplicitDropNoteFound"]:
                continue
            lo, hi = span["Min"], span["Max"]
            if not 0 <= lo <= hi < math.inf:
                raise ValueError(f"Invalid duration interval for {entity} ({os})")
            values[os].append((lo + hi) / 2)
    if not any(values.values()):
        raise ValueError("No completed, dated lifespans in this cohort")
    first = 0 if not explicit_only else 2 * int(min(v for x in values.values() for v in x) // 2)
    last = 2 * (1 + int(max(v for x in values.values() for v in x) // 2))
    edges = list(range(first, last + 1, 2))
    bins = {os: [sum(a <= v < b for v in seq) for a, b in zip(edges, edges[1:])] for os, seq in values.items()}
    assert all(sum(bins[os]) == len(values[os]) for os in PLATFORMS)
    return edges, bins, values


def plot(output, edges, bins, values, checked, explicit):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as e:
        raise SystemExit("Install matplotlib to use --png; the tabular histogram needs only Python.") from e

    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=160)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.78, bottom=0.23)
    fig.text(0.10, 0.92, "Wacom driver support by model", fontsize=21, fontweight="bold")
    cohort = "Explicit drop notes only" if explicit else "All dated, completed endpoints"
    fig.text(0.10, 0.86, f"{cohort}, audit {checked}", fontsize=11)
    x = list(range(len(edges) - 1))
    for os, offset, color in zip(PLATFORMS, (-0.19, 0.19), ("#176681", "#7953a2")):
        bars = ax.bar([i + offset for i in x], bins[os], width=0.37, color=color, label=f"{os}  (n = {len(values[os])})")
        ax.bar_label(bars, labels=[str(n) if n else "" for n in bins[os]], padding=3, fontsize=9)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color="#e3ebef")
    ax.set_xticks(x, [f"{lo}–<{hi}" for lo, hi in zip(edges, edges[1:])])
    ax.set_xlabel("Years from tablet release to last compatible driver release")
    ax.set_ylabel("Catalog records")
    ax.legend(frameon=False, ncol=2, loc="upper right")
    ax.margins(y=0.18)
    for name in ("top", "right"):
        ax.spines[name].set_visible(False)
    fig.text(0.10, 0.06, "Partial dates use interval midpoints. One likely duplicate is excluded.", fontsize=9)
    fig.savefig(output, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=Path(__file__).with_name("audit-2026-12-03.json"))
    parser.add_argument("--explicit-only", action="store_true")
    parser.add_argument("--png", type=Path)
    args = parser.parse_args()
    with args.audit.open(encoding="utf-8") as f:
        audit = json.load(f)
    edges, bins, values = summarize(audit, args.explicit_only)
    print("Years\tWindows\tmacOS")
    for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
        print(f"{lo}–<{hi}\t{bins['Windows'][i]}\t{bins['macOS'][i]}")
    for os in PLATFORMS:
        if values[os]:
            print(f"{os}: n={len(values[os])}; median (midpoint estimates)={statistics.median(values[os]):.3f} y")
    if args.png:
        plot(args.png, edges, bins, values, audit["Audit"]["AsOfUtc"], args.explicit_only)


if __name__ == "__main__":
    main()
