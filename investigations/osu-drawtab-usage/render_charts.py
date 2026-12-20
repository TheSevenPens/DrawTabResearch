#!/usr/bin/env python3
"""Generate all osu! drawing tablet analysis charts from the dated snapshot CSVs.

Reads data/2026-12-20-osuconfigs-tablets.csv and
data/2026-12-20-osuconfigs-ctl472-areas.csv and writes 2x-retina PNGs to the
target assets directory (default: DrawingTabletDocs/drawtab/.gitbook/assets).
"""

import csv
import html
import math
import statistics
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
SNAPSHOT_DATE = "2026-12-20"
DEFAULT_OUT = Path("/home/antigravity/TheSevenPens/DrawingTabletDocs/drawtab/.gitbook/assets")
OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_tablets():
    with (DATA_DIR / f"{SNAPSHOT_DATE}-osuconfigs-tablets.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["tablet"] = html.unescape(r["tablet"])
        r["players"] = int(r["players"])
        r["recorded_areas"] = int(r["recorded_areas"])
        r["full_width_mm"] = float(r["full_width_mm"])
        r["full_height_mm"] = float(r["full_height_mm"])
    return rows


def load_ctl472_areas():
    with (DATA_DIR / f"{SNAPSHOT_DATE}-osuconfigs-ctl472-areas.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("width_mm", "height_mm", "area_mm2", "pct_of_full_area", "aspect_ratio"):
            r[k] = float(r[k])
    return rows


COMMON_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Liberation Sans", sans-serif;
    color: #0f172a;
    overflow: hidden;
  }
  .card {
    padding: 28px 36px 22px 36px;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    background: #ffffff;
    position: relative;
  }
  h1 {
    font-size: 23.5px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #0f172a;
    margin-bottom: 4px;
  }
  .subtitle {
    font-size: 13.2px;
    color: #475569;
    margin-bottom: 18px;
  }
  .takeaways {
    position: absolute;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 13px 15px;
  }
  .takeaways h2 {
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 7px;
  }
  .takeaways ul {
    list-style: none;
    font-size: 11.8px;
    line-height: 1.5;
    color: #334155;
  }
  .takeaways li {
    margin-bottom: 4px;
    padding-left: 11px;
    position: relative;
  }
  .takeaways li::before {
    content: "•";
    position: absolute;
    left: 0;
    color: #334155;
    font-weight: 700;
  }
  .takeaways strong { color: #0f172a; }
"""


def build_top6_html(tablets):
    total_players = sum(r["players"] for r in tablets)
    top6 = tablets[:6]
    other_players = total_players - sum(r["players"] for r in top6)
    other_models = len(tablets) - 6
    top6_pct = 100.0 * sum(r["players"] for r in top6) / total_players
    wacom5_pct = 100.0 * sum(r["players"] for r in top6 if "Wacom" in r["tablet"]) / total_players
    ctl472_pct = 100.0 * top6[0]["players"] / total_players

    display_names = [
        ("One by Wacom Small (CTL-472)", "Wacom · Small", "#1d4ed8"),
        ("Intuos Pen & Touch Small (CTH-480)", "Wacom · Small", "#2563eb"),
        ("One by Wacom Medium (CTL-672)", "Wacom · Medium", "#2563eb"),
        ("Intuos Pen Small (CTL-480)", "Wacom · Small", "#2563eb"),
        ("Gaomon S620", "Only non-Wacom in top 6", "#0d9488"),
        ("Intuos Pro Small 2025 (PTK-470)", "Wacom · Small", "#2563eb"),
    ]

    bars_svg = []
    for i, (row, (title, sub, color)) in enumerate(zip(top6, display_names)):
        pct = 100.0 * row["players"] / total_players
        w = round(pct * 11.4, 2)  # 50% = 570px
        y = 16 + i * 43
        weight = "700" if i == 0 else "600"
        bars_svg.append(f"""
        <g>
          <text x="260" y="{y+15}" font-size="12.5" font-weight="{weight}" fill="#0f172a" text-anchor="end">{html.escape(title)}</text>
          <text x="260" y="{y+29}" font-size="10.2" fill="#64748b" text-anchor="end">{html.escape(sub)}</text>
          <rect x="270" y="{y}" width="{w}" height="28" rx="4" fill="{color}" />
          <text x="{278 + w}" y="{y+18}" font-size="12.2" font-weight="{weight}" fill="#0f172a">{pct:.1f}% ({row['players']})</text>
        </g>""")

    other_pct = 100.0 * other_players / total_players
    other_w = round(other_pct * 11.4, 2)
    other_y = 282
    bars_svg.append(f"""
        <line x1="30" y1="272" x2="840" y2="272" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="3,3" />
        <g>
          <text x="260" y="{other_y+15}" font-size="12.5" font-weight="600" fill="#475569" text-anchor="end">Other {other_models} models</text>
          <text x="260" y="{other_y+29}" font-size="10.2" fill="#64748b" text-anchor="end">Combined</text>
          <rect x="270" y="{other_y}" width="{other_w}" height="28" rx="4" fill="#94a3b8" />
          <text x="{278 + other_w}" y="{other_y+18}" font-size="12.2" font-weight="600" fill="#475569">{other_pct:.1f}% ({other_players})</text>
        </g>""")

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      {COMMON_CSS}
      body, .card {{ width: 960px; height: 500px; }}
      .chart-area {{ position: relative; width: 100%; height: 370px; }}
      .takeaways {{ right: 2px; top: 82px; width: 268px; }}
    </style></head><body>
      <div class="card">
        <h1>Most Popular Drawing Tablets Among osu! Players</h1>
        <div class="subtitle">Share of {total_players} players with a tablet model on record · {len(tablets)} models total · osuconfigs.com ({SNAPSHOT_DATE})</div>
        <div class="chart-area">
          <svg width="888" height="365" viewBox="0 0 888 365">
            <g stroke="#e2e8f0" stroke-width="1" stroke-dasharray="4,4">
              <line x1="384" y1="8" x2="384" y2="322" />
              <line x1="498" y1="8" x2="498" y2="322" />
              <line x1="612" y1="8" x2="612" y2="322" />
              <line x1="726" y1="8" x2="726" y2="322" />
              <line x1="840" y1="8" x2="840" y2="322" />
            </g>
            <line x1="270" y1="8" x2="270" y2="322" stroke="#94a3b8" stroke-width="1.2" />
            <line x1="270" y1="322" x2="840" y2="322" stroke="#94a3b8" stroke-width="1.2" />
            <g font-size="11.5" fill="#475569" text-anchor="middle">
              <text x="270" y="340">0%</text>
              <text x="384" y="340">10%</text>
              <text x="498" y="340">20%</text>
              <text x="612" y="340">30%</text>
              <text x="726" y="340">40%</text>
              <text x="840" y="340">50%</text>
            </g>
            <text x="555" y="360" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle">Share of {total_players} players with a tablet model on record</text>
            {''.join(bars_svg)}
          </svg>
          <div class="takeaways">
            <h2>Key takeaways (n = {total_players})</h2>
            <ul>
              <li><strong>Top 6 models = {top6_pct:.1f}%</strong> of players ({sum(r['players'] for r in top6)} of {total_players})</li>
              <li><strong>CTL-472 alone = {ctl472_pct:.1f}%</strong> (more than #2-#6 combined)</li>
              <li><strong>5 of the top 6 are Wacom</strong> ({wacom5_pct:.1f}% combined); Gaomon S620 is the only non-Wacom model in the top 6</li>
            </ul>
          </div>
        </div>
      </div>
    </body></html>"""


def build_ctl472_histogram_html(areas):
    n = len(areas)
    pcts = [r["pct_of_full_area"] for r in areas]
    med_pct = statistics.median(pcts)
    mean_pct = statistics.mean(pcts)
    q1 = statistics.quantiles(pcts, n=4)[0]
    q3 = statistics.quantiles(pcts, n=4)[2]
    le25 = sum(p <= 25.0 for p in pcts)
    le50 = sum(p <= 50.0 for p in pcts)
    full100 = sum(p >= 99.5 for p in pcts)

    # 2% bins (50 bins from 0 to 100%) - much less noisy than 1% bins on n=212
    bins = [0] * 50
    for p in pcts:
        idx = min(49, int(p // 2))
        bins[idx] += 1
    max_b = max(bins)
    y_max = int(math.ceil(max_b / 4.0) * 4)

    x0, x1 = 64, 854  # width = 790px -> 7.9px per 1%
    y0, y1 = 28, 342  # height = 314px
    bar_w = (x1 - x0) / 50.0

    bars = []
    for i, c in enumerate(bins):
        if c == 0:
            continue
        bx = x0 + i * bar_w + 1.2
        bh = (c / y_max) * (y1 - y0)
        by = y1 - bh
        bars.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bar_w - 2.4:.2f}" height="{bh:.2f}" rx="2.5" fill="#2563eb" />')

    grid_lines = []
    for val in range(0, y_max + 1, 4):
        gy = y1 - (val / y_max) * (y1 - y0)
        if val > 0:
            grid_lines.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x1}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="4,4" />')
        grid_lines.append(f'<text x="{x0 - 10}" y="{gy + 4:.1f}" font-size="11.5" fill="#475569" text-anchor="end">{val}</text>')

    x_ticks = []
    for pct_tick in range(0, 101, 10):
        tx = x0 + (pct_tick / 100.0) * (x1 - x0)
        x_ticks.append(f'<line x1="{tx:.1f}" y1="{y1}" x2="{tx:.1f}" y2="{y1+5}" stroke="#94a3b8" stroke-width="1.2" />')
        x_ticks.append(f'<text x="{tx:.1f}" y="{y1+21}" font-size="11.5" fill="#475569" text-anchor="middle">{pct_tick}%</text>')

    med_x = x0 + (med_pct / 100.0) * (x1 - x0)

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      {COMMON_CSS}
      body, .card {{ width: 960px; height: 500px; }}
      .chart-area {{ position: relative; width: 100%; height: 390px; }}
      .takeaways {{ right: 24px; top: 36px; width: 280px; }}
    </style></head><body>
      <div class="card">
        <h1>One by Wacom Small (CTL-472): Mapped Area Distribution (2% bins)</h1>
        <div class="subtitle">Individual player coverage as % of full 152 × 95 mm active area · {n} players · osuconfigs.com ({SNAPSHOT_DATE})</div>
        <div class="chart-area">
          <svg width="888" height="390" viewBox="0 0 888 390">
            {''.join(grid_lines)}
            <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#94a3b8" stroke-width="1.2" />
            {''.join(bars)}
            <line x1="{med_x:.1f}" y1="{y0}" x2="{med_x:.1f}" y2="{y1}" stroke="#dc2626" stroke-width="2" stroke-dasharray="5,4" />
            <rect x="{med_x + 7:.1f}" y="{y0 + 2}" width="132" height="24" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1" />
            <text x="{med_x + 73:.1f}" y="{y0 + 18}" font-size="11.8" font-weight="700" fill="#b91c1c" text-anchor="middle">Median: {med_pct:.1f}%</text>
            {''.join(x_ticks)}
            <text x="18" y="185" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle" transform="rotate(-90 18 185)">Number of players</text>
            <text x="{(x0+x1)/2:.1f}" y="382" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle">Mapped area (% of full 152 × 95 mm active area)</text>
          </svg>
          <div class="takeaways">
            <h2>Key takeaways (n = {n})</h2>
            <ul>
              <li><strong>{100*le25/n:.1f}%</strong> use ≤ 25% of the tablet ({le25} players)</li>
              <li><strong>{100*le50/n:.1f}%</strong> use ≤ 50% of the tablet ({le50} players)</li>
              <li>Median: <strong>{med_pct:.1f}%</strong> · Mean: <strong>{mean_pct:.1f}%</strong> · IQR: {q1:.1f}%-{q3:.1f}%</li>
              <li>Full area (100%): <strong>{full100} players ({100*full100/n:.1f}%)</strong></li>
            </ul>
          </div>
        </div>
      </div>
    </body></html>"""


def build_ctl472_aspect_html(areas):
    n = len(areas)
    ratios = [r["aspect_ratio"] for r in areas]
    med_r = statistics.median(ratios)
    tol = 0.03
    near169 = sum(abs(r / (16 / 9) - 1) <= tol for r in ratios)
    narrower = sum(r < (16 / 9) * (1 - tol) for r in ratios)
    wider = sum(r > (16 / 9) * (1 + tol) for r in ratios)
    near1610 = sum(abs(r / 1.6 - 1) <= tol for r in ratios)
    near43 = sum(abs(r / (4 / 3) - 1) <= tol for r in ratios)

    # 0.05-wide bins from 0.70 to 2.00 (26 bins)
    lo, hi, step = 0.70, 2.00, 0.05
    nbins = int(round((hi - lo) / step))
    bins = [0] * nbins
    for r in ratios:
        if lo <= r < hi:
            bins[int((r - lo) / step)] += 1
    max_b = max(bins)
    y_max = int(math.ceil(max_b / 10.0) * 10)

    x0, x1 = 64, 854
    y0, y1 = 30, 340
    bw = (x1 - x0) / nbins

    def rx(val):
        return x0 + ((val - lo) / (hi - lo)) * (x1 - x0)

    bars = []
    for i, c in enumerate(bins):
        if c == 0:
            continue
        b_center = lo + (i + 0.5) * step
        bx = x0 + i * bw + 2.5
        bh = (c / y_max) * (y1 - y0)
        by = y1 - bh
        if abs(b_center - 16 / 9) < 0.03:
            fill = "#0d9488"
        elif abs(b_center - 4 / 3) < 0.04:
            fill = "#4f46e5"
        else:
            fill = "#2563eb"
        bars.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw - 5:.2f}" height="{bh:.2f}" rx="3" fill="{fill}" />')
        if c >= 10:
            bars.append(f'<text x="{bx + (bw-5)/2:.1f}" y="{by - 5:.1f}" font-size="11" font-weight="600" fill="#1e293b" text-anchor="middle">{c}</text>')

    grid_lines = []
    for val in range(0, y_max + 1, 10):
        gy = y1 - (val / y_max) * (y1 - y0)
        if val > 0:
            grid_lines.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x1}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="4,4" />')
        grid_lines.append(f'<text x="{x0 - 10}" y="{gy + 4:.1f}" font-size="11.5" fill="#475569" text-anchor="end">{val}</text>')

    x_ticks = []
    for tick in [0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0]:
        tx = rx(tick)
        x_ticks.append(f'<line x1="{tx:.1f}" y1="{y1}" x2="{tx:.1f}" y2="{y1+5}" stroke="#94a3b8" stroke-width="1.2" />')
        x_ticks.append(f'<text x="{tx:.1f}" y="{y1+21}" font-size="11.5" fill="#475569" text-anchor="middle">{tick:.1f}:1</text>')

    x_43 = rx(4 / 3)
    x_med = rx(med_r)
    x_1610 = rx(1.60)
    x_169 = rx(16 / 9)

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      {COMMON_CSS}
      body, .card {{ width: 960px; height: 500px; }}
      .chart-area {{ position: relative; width: 100%; height: 390px; }}
      .takeaways {{ left: 74px; top: 38px; width: 292px; }}
    </style></head><body>
      <div class="card">
        <h1>One by Wacom Small (CTL-472): Mapped Aspect Ratio Distribution</h1>
        <div class="subtitle">Width ÷ height of mapped area · {n} players · 0.05-wide bins · osuconfigs.com ({SNAPSHOT_DATE})</div>
        <div class="chart-area">
          <svg width="888" height="390" viewBox="0 0 888 390">
            {''.join(grid_lines)}
            <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#94a3b8" stroke-width="1.2" />
            {''.join(bars)}
            <!-- Reference lines: 4:3, Median, 16:10, 16:9 -->
            <line x1="{x_43:.1f}" y1="{y0+58}" x2="{x_43:.1f}" y2="{y1}" stroke="#4f46e5" stroke-width="1.6" stroke-dasharray="4,3" />
            <rect x="{x_43 - 56:.1f}" y="{y0+36}" width="112" height="22" rx="4" fill="#eef2ff" stroke="#a5b4fc" stroke-width="1" />
            <text x="{x_43:.1f}" y="{y0+51}" font-size="10.8" font-weight="700" fill="#3730a3" text-anchor="middle">4:3 playfield (1.33)</text>

            <line x1="{x_med:.1f}" y1="{y0}" x2="{x_med:.1f}" y2="{y1}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5,4" />
            <rect x="{x_med - 55:.1f}" y="{y0-2}" width="110" height="23" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1" />
            <text x="{x_med:.1f}" y="{y0+13}" font-size="11.2" font-weight="700" fill="#b91c1c" text-anchor="middle">Median: {med_r:.2f}:1</text>

            <line x1="{x_1610:.1f}" y1="{y0+40}" x2="{x_1610:.1f}" y2="{y1}" stroke="#64748b" stroke-width="1.4" stroke-dasharray="3,3" />
            <text x="{x_1610 + 4:.1f}" y="{y0+52}" font-size="10.5" font-weight="600" fill="#475569">16:10 (1.60)</text>

            <line x1="{x_169:.1f}" y1="{y0}" x2="{x_169:.1f}" y2="{y1}" stroke="#0f766e" stroke-width="1.8" stroke-dasharray="5,4" />
            <rect x="{x_169 + 14:.1f}" y="{y0-2}" width="110" height="23" rx="5" fill="#f0fdfa" stroke="#5eead4" stroke-width="1" />
            <text x="{x_169 + 69:.1f}" y="{y0+13}" font-size="11.2" font-weight="700" fill="#0f766e" text-anchor="middle">16:9 (1.78:1)</text>

            {''.join(x_ticks)}
            <text x="18" y="185" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle" transform="rotate(-90 18 185)">Number of players</text>
            <text x="{(x0+x1)/2:.1f}" y="382" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle">Mapped area aspect ratio (width ÷ height)</text>
          </svg>
          <div class="takeaways">
            <h2>Key takeaways (n = {n})</h2>
            <ul>
              <li><strong>{100*near169/n:.1f}%</strong> within ±3% of 16:9 ({near169} players)</li>
              <li><strong>{100*narrower/n:.1f}%</strong> narrower than 16:9 (&lt; 1.72:1), including <strong>{100*near1610/n:.1f}%</strong> near 16:10 ({near1610}) and <strong>{100*near43/n:.1f}%</strong> near 4:3 ({near43})</li>
              <li>Only <strong>{100*wider/n:.1f}%</strong> wider than 16:9 ({wider} players)</li>
            </ul>
          </div>
        </div>
      </div>
    </body></html>"""


def build_ctl472_scatter_html(areas):
    """NEW: Width x Height scatter of all 212 CTL-472 areas with aspect ratio rays."""
    n = len(areas)
    x0, x1 = 68, 848  # width = 780px -> 0 to 160 mm
    y0, y1 = 24, 344  # height = 320px -> 0 to 100 mm
    max_w, max_h = 160.0, 100.0

    def sx(w):
        return x0 + (w / max_w) * (x1 - x0)

    def sy(h):
        return y1 - (h / max_h) * (y1 - y0)

    # Full CTL-472 active area box (152 x 95 mm)
    full_box = f'<rect x="{sx(0):.1f}" y="{sy(95):.1f}" width="{sx(152)-sx(0):.1f}" height="{sy(0)-sy(95):.1f}" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="5,4" />'

    # Aspect ratio rays from (0,0)
    rays = []
    ray_specs = [
        (16 / 9, "16:9 (1.78)", "#0f766e", 152, 152 / (16 / 9)),
        (1.6, "16:10 (1.60)", "#64748b", 152, 95),
        (4 / 3, "4:3 playfield (1.33)", "#4f46e5", 95 * (4 / 3), 95),
        (1.0, "1:1 square", "#94a3b8", 95, 95),
    ]
    for ratio, label, col, ex, ey in ray_specs:
        rays.append(f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{sx(ex):.1f}" y2="{sy(ey):.1f}" stroke="{col}" stroke-width="1.4" stroke-dasharray="5,4" opacity="0.85" />')
        # Place label cleanly near end of ray
        lx, ly = sx(ex) - 6, sy(ey) - 6
        anchor = "end"
        if label.startswith("16:9"):
            lx, ly, anchor = sx(152) - 6, sy(85.5) + 14, "end"
        elif label.startswith("16:10"):
            lx, ly, anchor = sx(152) - 6, sy(95) + 14, "end"
        elif label.startswith("4:3"):
            lx, ly, anchor = sx(126.7) - 4, sy(95) - 6, "middle"
        elif label.startswith("1:1"):
            lx, ly, anchor = sx(95) - 4, sy(95) - 6, "end"
        rays.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="10.8" font-weight="700" fill="{col}" text-anchor="{anchor}">{label}</text>')

    # Plot dots
    dots = []
    for r in areas:
        cx, cy = sx(r["width_mm"]), sy(r["height_mm"])
        ar = r["aspect_ratio"]
        if abs(ar / (16 / 9) - 1) <= 0.03:
            fill = "#0d9488"
        elif abs(ar / (4 / 3) - 1) <= 0.03:
            fill = "#4f46e5"
        else:
            fill = "#2563eb"
        dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.0" fill="{fill}" fill-opacity="0.72" stroke="#ffffff" stroke-width="0.7" />')

    # Credit card reference point (85.6 x 54 mm)
    cc_x, cc_y = sx(85.6), sy(54.0)
    cc_marker = f"""
      <circle cx="{cc_x:.1f}" cy="{cc_y:.1f}" r="5.5" fill="#f59e0b" stroke="#ffffff" stroke-width="1.5" />
      <line x1="{cc_x+5:.1f}" y1="{cc_y-4:.1f}" x2="{cc_x+32:.1f}" y2="{cc_y-22:.1f}" stroke="#b45309" stroke-width="1.2" />
      <rect x="{cc_x+30:.1f}" y="{cc_y-36:.1f}" width="142" height="22" rx="4" fill="#fffbeb" stroke="#fcd34d" stroke-width="1" />
      <text x="{cc_x+101:.1f}" y="{cc_y-21:.1f}" font-size="10.8" font-weight="700" fill="#92400e" text-anchor="middle">Credit card (85.6 × 54)</text>
    """

    # Grid & ticks
    grid = []
    for w_tick in range(0, 161, 20):
        tx = sx(w_tick)
        if w_tick > 0:
            grid.append(f'<line x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y1}" stroke="#e2e8f0" stroke-width="1" />')
        grid.append(f'<text x="{tx:.1f}" y="{y1+19}" font-size="11.2" fill="#475569" text-anchor="middle">{w_tick}</text>')
    for h_tick in range(0, 101, 20):
        ty = sy(h_tick)
        if h_tick > 0:
            grid.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x1}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="1" />')
        grid.append(f'<text x="{x0-10}" y="{ty+4:.1f}" font-size="11.2" fill="#475569" text-anchor="end">{h_tick}</text>')

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      {COMMON_CSS}
      body, .card {{ width: 960px; height: 520px; }}
      .chart-area {{ position: relative; width: 100%; height: 410px; }}
      .legend {{
        position: absolute; right: 20px; bottom: 72px;
        background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px;
        padding: 10px 12px; font-size: 11px; color: #334155; line-height: 1.6;
      }}
      .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }}
    </style></head><body>
      <div class="card">
        <h1>One by Wacom Small (CTL-472): Mapped Width vs. Height</h1>
        <div class="subtitle">Every recorded CTL-472 active area ({n} players) with aspect-ratio reference lines · osuconfigs.com ({SNAPSHOT_DATE})</div>
        <div class="chart-area">
          <svg width="888" height="400" viewBox="0 0 888 400">
            {full_box}
            {''.join(grid)}
            <line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#94a3b8" stroke-width="1.2" />
            <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#94a3b8" stroke-width="1.2" />
            {''.join(rays)}
            {''.join(dots)}
            {cc_marker}
            <text x="18" y="185" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle" transform="rotate(-90 18 185)">Mapped height (mm)</text>
            <text x="{(x0+x1)/2:.1f}" y="384" font-size="12.2" font-weight="600" fill="#334155" text-anchor="middle">Mapped width (mm) · Dashed box = full CTL-472 active area (152 × 95 mm)</text>
          </svg>
          <div class="legend">
            <div><span class="dot" style="background:#0d9488"></span><strong>16:9</strong> (±3%, n = 62)</div>
            <div><span class="dot" style="background:#4f46e5"></span><strong>4:3 playfield</strong> (±3%, n = 25)</div>
            <div><span class="dot" style="background:#2563eb"></span><strong>Other ratios</strong> (n = 125)</div>
            <div><span class="dot" style="background:#f59e0b"></span><strong>Credit card</strong> (85.6 × 54 mm)</div>
          </div>
        </div>
      </div>
    </body></html>"""


def build_distortion_example_html():
    """NEW: Worked circle-to-ellipse distortion diagram (proportional 16:9 vs 68x45 mm on 1920x1080)."""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      {COMMON_CSS}
      body, .card {{ width: 960px; height: 500px; }}
      .panels {{ display: flex; gap: 24px; margin-top: 4px; }}
      .panel {{
        flex: 1; background: #f8fafc; border: 1px solid #cbd5e1;
        border-radius: 10px; padding: 16px 18px 14px 18px;
      }}
      .ptitle {{ font-size: 14.5px; font-weight: 700; color: #0f172a; margin-bottom: 3px; }}
      .psub {{ font-size: 11.5px; color: #475569; margin-bottom: 12px; }}
      .stats {{
        margin-top: 10px; background: #ffffff; border: 1px solid #e2e8f0;
        border-radius: 7px; padding: 9px 12px; font-size: 11.4px; color: #334155; line-height: 1.5;
      }}
      .stats strong {{ color: #0f172a; }}
    </style></head><body>
      <div class="card">
        <h1>What a Narrower-Than-16:9 Mapping Does on a Full 16:9 Screen</h1>
        <div class="subtitle">Worked example: mapping to a full 1920 × 1080 display without Force Proportions vs. with a proportional 16:9 area</div>
        <div class="panels">
          <!-- LEFT: Proportional 16:9 mapping -->
          <div class="panel">
            <div class="ptitle" style="color:#0f766e;">Proportional 16:9 mapping (80 × 45 mm)</div>
            <div class="psub">Same sensitivity in both axes · Circles stay circular</div>
            <svg width="396" height="236" viewBox="0 0 396 236">
              <!-- Tablet area box -->
              <text x="86" y="16" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">Tablet area (16:9)</text>
              <rect x="16" y="26" width="140" height="78.75" rx="4" fill="#1e293b" stroke="#0d9488" stroke-width="2" />
              <circle cx="86" cy="65.4" r="24" fill="none" stroke="#5eead4" stroke-width="2.5" />
              <text x="86" y="122" font-size="10.8" fill="#475569" text-anchor="middle">80 × 45 mm</text>
              <text x="86" y="136" font-size="10.2" fill="#64748b" text-anchor="middle">Pen traces a true circle</text>

              <!-- Arrow -->
              <line x1="168" y1="65" x2="206" y2="65" stroke="#64748b" stroke-width="2" />
              <polygon points="206,60 216,65 206,70" fill="#64748b" />
              <text x="190" y="54" font-size="9.5" fill="#64748b" text-anchor="middle">maps to</text>

              <!-- 16:9 Monitor -->
              <text x="305" y="16" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">1920 × 1080 monitor (16:9)</text>
              <rect x="224" y="26" width="162" height="91.1" rx="4" fill="#0f172a" stroke="#64748b" stroke-width="1.8" />
              <circle cx="305" cy="71.5" r="27.8" fill="#0d9488" fill-opacity="0.22" stroke="#2dd4bf" stroke-width="2.5" />
              <text x="305" y="75" font-size="10.5" font-weight="700" fill="#ccfbf1" text-anchor="middle">1.00 : 1</text>
              <text x="305" y="135" font-size="10.8" font-weight="600" fill="#0f766e" text-anchor="middle">True circle on screen</text>

              <!-- Sensitivity bar comparison -->
              <rect x="16" y="162" width="370" height="62" rx="6" fill="#ffffff" stroke="#e2e8f0" />
              <text x="28" y="182" font-size="11" font-weight="700" fill="#0f172a">Effective cursor speed:</text>
              <text x="28" y="200" font-size="11" fill="#334155">Horizontal: <tspan font-weight="700" fill="#0f766e">24.0 px/mm</tspan> (1920 ÷ 80)</text>
              <text x="28" y="216" font-size="11" fill="#334155">Vertical: <tspan font-weight="700" fill="#0f766e">24.0 px/mm</tspan> (1080 ÷ 45)</text>
            </svg>
            <div class="stats">
              <strong>Result:</strong> 1:1 physical-to-screen proportions. Preferred by digital artists so hand motion matches on-screen geometry.
            </div>
          </div>

          <!-- RIGHT: Median CTL-472 mapping (68 x 45 mm -> 1920 x 1080) -->
          <div class="panel">
            <div class="ptitle" style="color:#1d4ed8;">Typical osu! mapping (68 × 45 mm, 1.51:1)</div>
            <div class="psub">Faster horizontal movement · Circle stretches ~18% wider</div>
            <svg width="396" height="236" viewBox="0 0 396 236">
              <!-- Tablet area box (narrower: 68/80 * 140 = 119px) -->
              <text x="86" y="16" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">Tablet area (1.51:1)</text>
              <rect x="26.5" y="26" width="119" height="78.75" rx="4" fill="#1e293b" stroke="#3b82f6" stroke-width="2" />
              <circle cx="86" cy="65.4" r="24" fill="none" stroke="#93c5fd" stroke-width="2.5" />
              <text x="86" y="122" font-size="10.8" fill="#475569" text-anchor="middle">68 × 45 mm</text>
              <text x="86" y="136" font-size="10.2" fill="#64748b" text-anchor="middle">Pen traces the same circle</text>

              <!-- Arrow -->
              <line x1="168" y1="65" x2="206" y2="65" stroke="#64748b" stroke-width="2" />
              <polygon points="206,60 216,65 206,70" fill="#64748b" />
              <text x="190" y="54" font-size="9.5" fill="#64748b" text-anchor="middle">maps to</text>

              <!-- 16:9 Monitor with stretched ellipse (rx = 27.8 * 1.176 = 32.7, ry = 27.8) -->
              <text x="305" y="16" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">1920 × 1080 monitor (16:9)</text>
              <rect x="224" y="26" width="162" height="91.1" rx="4" fill="#0f172a" stroke="#64748b" stroke-width="1.8" />
              <circle cx="305" cy="71.5" r="27.8" fill="none" stroke="#475569" stroke-width="1.2" stroke-dasharray="3,3" />
              <ellipse cx="305" cy="71.5" rx="32.7" ry="27.8" fill="#2563eb" fill-opacity="0.28" stroke="#60a5fa" stroke-width="2.5" />
              <text x="305" y="75" font-size="10.5" font-weight="700" fill="#dbeafe" text-anchor="middle">1.18 : 1</text>
              <text x="305" y="135" font-size="10.8" font-weight="600" fill="#1d4ed8" text-anchor="middle">Ellipse (~18% wider than tall)</text>

              <!-- Sensitivity bar comparison -->
              <rect x="16" y="162" width="370" height="62" rx="6" fill="#ffffff" stroke="#e2e8f0" />
              <text x="28" y="182" font-size="11" font-weight="700" fill="#0f172a">Effective cursor speed:</text>
              <text x="28" y="200" font-size="11" fill="#334155">Horizontal: <tspan font-weight="700" fill="#1d4ed8">28.2 px/mm</tspan> (1920 ÷ 68) — +17.6% faster</text>
              <text x="28" y="216" font-size="11" fill="#334155">Vertical: <tspan font-weight="700" fill="#334155">24.0 px/mm</tspan> (1080 ÷ 45)</text>
            </svg>
            <div class="stats">
              <strong>Note:</strong> This distortion only happens if mapped to the <em>full</em> 16:9 screen. If mapped to a 4:3 playfield, a 4:3 tablet area stays 1:1.
            </div>
          </div>
        </div>
      </div>
    </body></html>"""


def main():
    tablets = load_tablets()
    areas = load_ctl472_areas()

    jobs = [
        ("osu-drawtab-usage-analysis-top6-tablets.png", 960, 500, build_top6_html(tablets)),
        ("osu-drawtab-usage-analysis-ctl472-histogram.png", 960, 500, build_ctl472_histogram_html(areas)),
        ("osu-drawtab-usage-analysis-ctl472-aspect-ratio.png", 960, 500, build_ctl472_aspect_html(areas)),
        ("osu-drawtab-usage-analysis-ctl472-scatter.png", 960, 520, build_ctl472_scatter_html(areas)),
        ("osu-drawtab-usage-analysis-distortion-example.png", 960, 500, build_distortion_example_html()),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 960, "height": 500}, device_scale_factor=2)
        for filename, w, h, content in jobs:
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(content)
            out_path = OUT_DIR / filename
            page.screenshot(path=str(out_path))
            print(f"Rendered {out_path.name} ({w*2}x{h*2})")
        browser.close()


if __name__ == "__main__":
    main()
