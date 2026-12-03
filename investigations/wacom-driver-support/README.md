# Wacom driver support lifespans

This investigation measures the elapsed time between a tablet’s recorded launch and the release of its last compatible Wacom desktop driver. That is not the date of a repair-service cutoff, the date a device stops working, or a promise of future support.

## Results at a glance

The December 3, 2026 UTC audit covers 202 Wacom drawing-tablet catalog records, including standalones. It found explicit support-drop notes for 43 Windows and 42 macOS records, and 36 records still listed in the then-current drivers on both OSes. For 52 records, neither OS endpoint was verified. Model variants may share support history, so these are catalog counts rather than independent product decisions.

Across all dated, completed endpoints (82 Windows, 81 macOS), about seven in ten fell from 8 to under 12 years. The median midpoint estimate was 10.0 years on Windows and 10.1 on macOS. The shorter tail came primarily from older Bamboo and Graphire products. The dated explicit-removal subset alone spans about 8.6–14.4 years, based on the outer bounds of the support intervals. Neither group represents a manufacturer guarantee.

## Files

| File | What it preserves |
| --- | --- |
| [Audit snapshot](audit-2026-12-03.json) | All 202 records, with exact entity and model IDs, launch-date precision, per-OS endpoint or observed build, drop-note links, source conflicts, and calculated duration bounds. |
| [Source index](sources-2026-12-03.json) | Checked release-note URLs, other sources used in the audit, selected OS-specific bounds from Wacom’s updater manifest, and examples of unresolved note gaps. |
| [Histogram script](histogram.py) | Rebuilds the two-year distribution from the saved audit without fetching URLs or installing driver packages. |

Model and driver catalog input: [DrawTabData snapshot `3456860`](https://github.com/TheSevenPens/DrawTabData/tree/3456860caaa9ae980d622bb9ca9bd44123fef3e3). The [DrawTabData import PR #120](https://github.com/TheSevenPens/DrawTabData/pull/120) contains the catalog-facing mapping and corrections. This folder is a research snapshot, not a second canonical catalog.

## Method

1. Start with the Wacom tablet catalog at the pinned revision. Match on the full `EntityId` and preserve each `ModelId`, including reused and suffixed IDs. Take the tablet release date or year as given; this audit does not independently re-date the tablets.
2. Check platforms independently. Use build-specific Wacom compatibility and removal notes and model-specific support guidance. [Wacom Taiwan’s endpoint table](https://support.wacom.com/hc/zh-tw/articles/4415799565719), [Wacom China’s retirement notice](https://community.wacom.com.cn/driver_detail_1698.html), and the [updater manifest](https://link.wacom.com/wdc/update.xml) help cover gaps. Parse the XML’s Windows and Mac sections separately; a cap or family name by itself is not conclusive when contradicted by other official evidence.
3. Record the last compatible build separately from the earliest explicit removal note **found**. Omission from a compatible-device list is not an explicit drop, and an undated installer file does not establish a release date. Put uncertain recommendations and older confirmed builds in their own fields; do not promote them to final endpoints. Older driver dates available only from DrawTabData are labeled as such.
4. Convert elapsed days to years using 365.2425 days per year. For year- or month-only input dates, retain a support interval. The chart bins each interval by its midpoint, which can move some rows across bin boundaries. The histogram excludes still-supported models, observations that are only lower bounds, disputed final builds, missing dates, and the likely duplicate `wacom.tablet.dtz1200` (kept in the JSON). Windows and macOS counts are separate, not added together.

### Cases to preserve when refreshing

- **Cintiq Pro 13/16 and MobileStudio Pro first generation:** Wacom points to 6.4.14-1 on Windows and 6.4.14-2 on macOS. The first explicit macOS note located is for 6.4.15-2; the 6.4.15-1 Mac installer existed, but its own removal note was not recovered.
- **Cintiq Companion 2:** the Windows 6.4.8-2 removal note recommends rolling back to 6.4.6-2, but 6.4.7-3 explicitly lists the device. Keep the conflict visible rather than treating the rollback suggestion as dispositive.
- **Intuos4 XL and Cintiq 21UX:** PTK-1240 is not part of the earlier small/medium/large Intuos4 retirement. The DTK-2100 second-generation 21UX is not the DTZ-2100 first-generation model. Match by exact ID, not marketing name.
- **Older serial models:** Wacom’s regional endpoint table and its 2011 release-candidate bulletin disagree on Windows serial support. Preserve both sources and leave the final version unverified. The unresolved early serial/ADB models and specialty displays are the highest-value gaps for an archival pass.

## Reproduce or extend

From this folder, with Python 3:

```sh
python histogram.py
python histogram.py --explicit-only
# Optional PNG; requires matplotlib.
python histogram.py --png /tmp/wacom-driver-support.png
```

For a new research pass, add a new dated snapshot and source index. Record the new DrawTabData revision, reevaluate current support against the latest per-OS notes, and explain any changed endpoint or confidence level. Run `python histogram.py --audit <new-snapshot.json>` to compare with this baseline. Keep derived charts and projections separate from the evidence. No driver installers or bulk HTML captures are tracked here.
