# osu! Drawing Tablet Usage Analysis

Supporting datasets, collection scripts, and chart-rendering scripts for the [Analysis of drawing tablet usage with osu!](https://docs.sevenpens.com/drawtab/guides/gaming/osu-drawtab-usage-analysis) page in DrawingTabletDocs.

## Snapshot

* **Snapshot date:** `2026-12-20` (UTC)
* **Files in `data/`:**
  * [`2026-12-20-osuconfigs-tablets.csv`](data/2026-12-20-osuconfigs-tablets.csv) - All 52 tablet models and 667 players on record from [osuconfigs.com/tablets](https://osuconfigs.com/tablets).
  * [`2026-12-20-osuconfigs-ctl472-areas.csv`](data/2026-12-20-osuconfigs-ctl472-areas.csv) - Anonymized individual mapped areas (`n = 212`) extracted from [osuconfigs.com/tablets/wacom-ctl-472](https://osuconfigs.com/tablets/wacom-ctl-472).
  * [`2026-12-20-community-stats.json`](data/2026-12-20-community-stats.json) - Dated counters from `osu.ppy.sh/home`, `stats.circleclickers.com` (`osu!stable`), `stats.osuck.net` (`osu!lazer`), and `osuconfigs.com/stats`.

## Definitions and formulas

* **Full active area:** Physical digitizer sensing area of the tablet (`width × height` in mm). For the One by Wacom Small (`CTL-472`), this is `152 × 95 mm` (`14,440 mm²`).
* **Individual % coverage:** `100 × (mapped_width_mm × mapped_height_mm) / (full_width_mm × full_height_mm)`. Summary coverage statistics (median **21.9%**, mean **25.4%**, IQR **16.6%-28.4%**) are computed across individual players rather than multiplying median width by median height (`67.8 × 45.2 mm` = 21.3%; `osuconfigs.com/tablets` lists a representative `67.0 × 44.4 mm` = 20.6% across 213 areas).
* **Aspect ratio tolerance (±3%):** A mapping with ratio `r = width_mm / height_mm` is counted as matching target ratio `T` (such as `16/9`, `16/10`, or `4/3`) when `abs(r / T - 1) <= 0.03`.
  * Narrower than `16:9` (`r < 1.724`): `147 / 212` (**69.3%**), which includes `16:10` (`28 / 212`, **13.2%**) and `4:3` (`25 / 212`, **11.8%**).
  * Within ±3% of `16:9`: `62 / 212` (**29.2%**).
  * Wider than `16:9` (`r > 1.831`): `3 / 212` (**1.4%**).

## Reproducing

```bash
# 1. Collect a fresh dated snapshot into ./data/
python3 collect_snapshot.py

# 2. Render all charts from the snapshot CSVs (pass output dir, or omit for DrawingTabletDocs default)
python3 render_charts.py [output_assets_dir]
```

Requires Python 3.10+ and `playwright` (Chromium) for rendering the PNGs.
