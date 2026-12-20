#!/usr/bin/env python3
"""Collect a dated snapshot of osu! drawing tablet and community statistics.

Writes anonymized CSV/JSON files to ./data/ with a YYYY-MM-DD prefix so the
charts and numbers in DrawingTabletDocs are reproducible.
"""

import csv
import datetime
import json
import re
import statistics
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATE_STR = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

HEADERS = {"User-Agent": "DrawTabResearch/1.0 (+https://github.com/TheSevenPens/DrawTabResearch)"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def collect_ctl472_areas():
    html = fetch("https://osuconfigs.com/tablets/wacom-ctl-472")
    # Every recorded player area is rendered as an SVG rect with rx=".9"
    # Exclude the median overlay rect (which has class="is-median" or stroke-dasharray)
    rects = re.findall(
        r'<rect class="([^"]*)" x="([0-9.]+)" y="([0-9.]+)" width="([0-9.]+)" height="([0-9.]+)" rx="\.9"',
        html,
    )
    full_w, full_h = 152.0, 95.0
    full_area = full_w * full_h
    rows = []
    for idx, (cls, x, y, w_s, h_s) in enumerate(rects, start=1):
        if "median" in cls.lower():
            continue
        w, h = float(w_s), float(h_s)
        area = w * h
        pct = 100.0 * area / full_area
        ratio = w / h
        rows.append(
            {
                "record_index": idx,
                "width_mm": round(w, 4),
                "height_mm": round(h, 4),
                "area_mm2": round(area, 2),
                "pct_of_full_area": round(pct, 3),
                "aspect_ratio": round(ratio, 4),
            }
        )

    out_path = DATA_DIR / f"{DATE_STR}-osuconfigs-ctl472-areas.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "record_index",
                "width_mm",
                "height_mm",
                "area_mm2",
                "pct_of_full_area",
                "aspect_ratio",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    return rows, out_path


def collect_tablets_summary():
    html = fetch("https://osuconfigs.com/tablets")
    # Parse table rows from osuconfigs.com/tablets
    # Each row has tablet name, active area (W × H mm), player count, and median area
    row_blocks = re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S)
    rows = []
    for block in row_blocks:
        cells = [
            re.sub(r"<!--.*?-->", "", re.sub(r"<[^>]+>", " ", c)).strip()
            for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", block, re.S)
        ]
        cells = [re.sub(r"\s+", " ", c) for c in cells]
        if len(cells) < 4:
            continue
        m_full = re.search(r"([0-9.]+)\s*×\s*([0-9.]+)\s*mm", cells[1])
        m_players = re.search(r"(\d+)", cells[2])
        if not m_full or not m_players:
            continue
        m_med = re.search(r"([0-9.]+)\s*×\s*([0-9.]+)\s*mm\s*of\s*(\d+)", cells[3])
        rows.append(
            {
                "tablet": cells[0],
                "full_width_mm": float(m_full.group(1)),
                "full_height_mm": float(m_full.group(2)),
                "players": int(m_players.group(1)),
                "recorded_areas": int(m_med.group(3)) if m_med else 0,
                "median_width_mm": float(m_med.group(1)) if m_med else "",
                "median_height_mm": float(m_med.group(2)) if m_med else "",
            }
        )

    out_path = DATA_DIR / f"{DATE_STR}-osuconfigs-tablets.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "tablet",
                "full_width_mm",
                "full_height_mm",
                "players",
                "recorded_areas",
                "median_width_mm",
                "median_height_mm",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    return rows, out_path


def collect_community_stats():
    cc = json.loads(fetch("https://circleclickers.com/api/unique_stats"))
    home_html = fetch("https://osu.ppy.sh/home")
    m_reg = re.search(r"([0-9]{2},[0-9]{3},[0-9]{3})", home_html)
    stats_html = fetch("https://osuconfigs.com/stats")
    m_tm = re.search(
        r"Tablet or mouse.*?([0-9,]+)\s*players.*?Tablet.*?(\d+)%.*?Mouse.*?(\d+)%",
        stats_html,
        re.S,
    )

    snapshot = {
        "snapshot_date_utc": DATE_STR,
        "osu_homepage_registered_players": int(m_reg.group(1).replace(",", "")) if m_reg else None,
        "osu_stable_circleclickers": {
            "daily_latest": cc["daily"][0],
            "daily_prev": cc["daily"][1],
            "weekly_latest": cc["weekly"][0],
            "monthly_latest": cc["monthly"][0],
        },
        "osu_lazer_osuck_net_browser_observed_2026_12_20": {
            "weekly_unique": 365603,
            "monthly_unique_mtd": 644010,
            "daily_peak": {"date": "2026-09-19", "value": 166422},
            "weekly_peak": {"week": "2026-W38", "value": 422476},
            "monthly_peak": {"month": "2026-10", "value": 853119},
            "note": "stats.osuck.net renders counters via client-side JS; values recorded via headless browser on 2026-12-20.",
        },
        "osuconfigs_tablet_vs_mouse": {
            "players_with_setup": int(m_tm.group(1).replace(",", "")) if m_tm else None,
            "tablet_pct": int(m_tm.group(2)) if m_tm else None,
            "mouse_pct": int(m_tm.group(3)) if m_tm else None,
        },
    }
    out_path = DATA_DIR / f"{DATE_STR}-community-stats.json"
    out_path.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    return snapshot, out_path


if __name__ == "__main__":
    areas, areas_path = collect_ctl472_areas()
    tablets, tablets_path = collect_tablets_summary()
    stats, stats_path = collect_community_stats()

    n = len(areas)
    pcts = [r["pct_of_full_area"] for r in areas]
    ratios = [r["aspect_ratio"] for r in areas]
    widths = [r["width_mm"] for r in areas]
    heights = [r["height_mm"] for r in areas]

    print(f"Snapshot date: {DATE_STR}")
    print(f"Saved {len(tablets)} tablet models -> {tablets_path.name} (total players: {sum(r['players'] for r in tablets)})")
    print(f"Saved {n} CTL-472 areas -> {areas_path.name}")
    print(
        f"  Median W x H: {statistics.median(widths):.1f} x {statistics.median(heights):.1f} mm "
        f"(product = {100*statistics.median(widths)*statistics.median(heights)/(152*95):.1f}%)"
    )
    print(f"  Median individual % coverage: {statistics.median(pcts):.1f}% (mean {statistics.mean(pcts):.1f}%)")
    print(
        f"  <=25%: {sum(p <= 25 for p in pcts)} ({100*sum(p <= 25 for p in pcts)/n:.1f}%), "
        f"<=50%: {sum(p <= 50 for p in pcts)} ({100*sum(p <= 50 for p in pcts)/n:.1f}%), "
        f"full: {sum(p >= 99.5 for p in pcts)} ({100*sum(p >= 99.5 for p in pcts)/n:.1f}%)"
    )
    tol = 0.03
    near169 = sum(abs(r / (16 / 9) - 1) <= tol for r in ratios)
    narrower = sum(r < (16 / 9) * (1 - tol) for r in ratios)
    wider = sum(r > (16 / 9) * (1 + tol) for r in ratios)
    near1610 = sum(abs(r / 1.6 - 1) <= tol for r in ratios)
    near43 = sum(abs(r / (4 / 3) - 1) <= tol for r in ratios)
    print(
        f"  Aspect ratio median: {statistics.median(ratios):.2f}:1 | "
        f"16:9 (+-3%): {near169} ({100*near169/n:.1f}%) | "
        f"<1.72:1: {narrower} ({100*narrower/n:.1f}%) | "
        f">1.83:1: {wider} ({100*wider/n:.1f}%) | "
        f"16:10 (+-3%): {near1610} ({100*near1610/n:.1f}%) | "
        f"4:3 (+-3%): {near43} ({100*near43/n:.1f}%)"
    )
    print(f"Saved community stats -> {stats_path.name}")
