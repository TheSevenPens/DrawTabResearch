# OpenTabletDriver tablet mapping

Which DrawTabData tablet(s) each OpenTabletDriver (OTD) configuration describes.
This began as groundwork for
[DrawTabDataExplorer #308](https://github.com/TheSevenPens/DrawTabDataExplorer/issues/308),
which proposes storing OTD's tablet name on our tablet records. It was moved
here from DrawTabData and DrawTabDataExplorer on December 24, 2026, because it
is exploratory data and was not meant to be published in the catalog.

## Results

The snapshot holds **366** configurations from OTD's active default branch `0.6.x`
at commit
[`3b3c521`](https://github.com/OpenTabletDriver/OpenTabletDriver/tree/3b3c521252996ec7a11c9f69d603b70c85efba21/OpenTabletDriver.Configurations/Configurations)
(December 23, 2026). *(The earlier snapshot pulled from `master`, which froze on
December 5, 2025 at 285 configurations.)*

**310** of those 366 configurations are from the seven brands that DrawTabData
also covers, and **241** match at least one tablet at DrawTabData commit
[`115230a`](https://github.com/TheSevenPens/DrawTabData/tree/115230a).

| OTD vendor | Configs | Matched | 1:1 | many:1 | 1:many | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wacom | 95 | 95 | 92 | 0 | 3 | 0 |
| Huion | 81 | 69 | 61 | 8 | 0 | 12 |
| XP-Pen | 75 | 65 | 54 | 10 | 1 | 10 |
| UGEE | 10 | 8 | 5 | 3 | 0 | 2 |
| Gaomon | 29 | 1 | 1 | 0 | 0 | 28 |
| XenceLabs | 2 | 2 | 1 | 0 | 1 | 0 |
| VEIKK | 18 | 1 | 1 | 0 | 0 | 17 |
| **Total** | **310** | **241** | **215** | **21** | **5** | **69** |

Of the 241 matched configurations, **240** are `approved` and **1** is `unclear`
(`UGEE/M708.json` — the original 200×120 mm / 2048-level V1, whereas DrawTabData's
`ugee.tablet.m708` has the V3 254×152.4 mm / 16K specs). None are unreviewed or
rejected.

## Non-1:1 relationships

An OTD configuration `Name` does **not** always correspond 1:1 to a DrawTabData
`EntityId`. Any schema field (such as `OTDTabletName` in #308) should account for
both directions:

### 1 OTD config → many DrawTabData entities (`1:many`, 5 configs → 10 entities)

Two DrawTabData models can legitimately share the same OTD `Name` when OTD
handles them with a single configuration (shared USB PID or shared digitizer):

| OTD config (`Name`) | DrawTabData entities | Why |
| --- | --- | --- |
| `Wacom/DTH-2700.json` (`Wacom Cintiq 27QHD (DTH-2700)`) | `wacom.tablet.dth2700`, `wacom.tablet.dtk2700` | Config lists both PID `0x32b` (touch) and `0x32a` (non-touch) |
| `Wacom/DTZ-2100.json` (`Wacom Cintiq 21UX (DTZ-2100)`) | `wacom.tablet.dtz2100`, `wacom.tablet.dtz2100d` | Both 2005 and 2007 display revisions share USB PID `0x3f` |
| `Wacom/PTH-651.json` (`Wacom PTH-651`) | `wacom.tablet.pth651`, `wacom.tablet.pth651se` | Special Edition colorway shares USB PID `0x315` |
| `XP-Pen/Artist Pro 24 (Gen2).json` (`XP-Pen Artist Pro 24 (Gen2)`) | `xppen.tablet.md240uh`, `xppen.tablet.md240qh` | 4K and 165Hz editions share digitizer and USB PID `0x095c` |
| `XenceLabs/Pen Tablet Medium.json` (`XenceLabs Pen Tablet Medium`) | `xencelabs.tablet.bph1212wv1`, `xencelabs.tablet.bph1212wv2` | Config includes both V1 and V2 variants under USB PID `0x5201` |

### Many OTD configs → 1 DrawTabData entity (`many:1`, 21 configs → 10 entities)

A single DrawTabData tablet can correspond to multiple OTD `Name` values when
OTD splits hardware/pressure/firmware revisions into separate JSON files:

| DrawTabData entity | OTD configs | Notes |
| --- | --- | --- |
| `huion.tablet.gt220v2` | `Huion/GT-220 V2.json`, `Huion/GT-220 V2 (2048).json` | 8192 vs 2048 pressure revisions |
| `huion.tablet.h950p` | `Huion/H950P.json`, `Huion/H950P (16K).json` | 8192 vs 16K PenTech 3.0+ revision |
| `huion.tablet.new1060plus` | `Huion/New 1060 Plus.json`, `Huion/New 1060 Plus (2048).json` | 8192 vs 2048 pressure revisions |
| `huion.tablet.wh1409v2` | `Huion/WH1409 V2.json`, `Huion/WH1409 V2 (Variant 2).json` | 8192 vs 2048 hardware variants |
| `xppen.tablet.deco01v2` | `XP-Pen/Deco 01 V2.json`, `XP-Pen/Deco 01 V2 (Variant 2).json` | Hardware/firmware variants |
| `xppen.tablet.deco01v3` | `XP-Pen/Deco 01 V3.json`, `XP-Pen/Deco 01 V3 (Variant 2).json` | Hardware/firmware variants |
| `xppen.tablet.it1060b` | `XP-Pen/Deco LW.json`, `XP-Pen/Deco LW (Variant 2).json` | 8192 vs 16K revision (`0x0935`) |
| `xppen.tablet.g430s` | `XP-Pen/Star G430S.json`, `XP-Pen/Star G430S V2.json` | Standard vs lower-LPI revision (`0x0913`) |
| `xppen.tablet.g640` | `XP-Pen/Star G640.json`, `XP-Pen/Star G640 (Variant 2).json` | Rev A vs Rev B (`0x0914`) |
| `ugee.tablet.m708` | `UGEE/M708.json` *(unclear)*, `UGEE/M708 V2.json`, `UGEE/M708 V3.json` | V1 (200×120, 2K), V2 (254×152.4, 8K), V3 (254×152.4, 16K) |

## Notable findings & DrawTabData follow-ups

- **Wacom is 100% covered (95/95):** Every Wacom config in OTD `0.6.x` maps cleanly
  (including the 13 models added since `master`: `CTK-4120`, `DTC-121`, `DTH-1300`,
  `DTH-2200`, `DTH-227`, `DTH-2700`, `DTH-3220`, `DTK-2100`, `DTZ-2100`, `PL-800`,
  `PTK-470`, `PTK-670`, `PTK-870`).
- **Four earlier mis-mappings fixed:**
  - `XP-Pen/Artist 12 (2nd Gen).json`, `XP-Pen/Artist 16 (2nd Gen).json`, and
    `XP-Pen/Artist 16 (3rd Gen).json` previously stripped the parenthetical and
    falsely matched 1st-gen `ARTIST12`/`ARTIST16`; they now match `cd120fh`,
    `cd160fh`, and `cd161fh`.
  - `XP-Pen/Artist 16 Pro.json` (`0x28bd:0x094b`, 341.07×191.8 mm) was created
    from [OTD #2330](https://github.com/OpenTabletDriver/OpenTabletDriver/issues/2330)
    for the 2021 **Artist Pro 16** (`xppen.tablet.id160fe`), not the older 2017
    `Artist 16 Pro` (`xppen.tablet.artist16pro`).
  - `Huion/Kamvas Pro 22 (2019).json` now maps to `huion.tablet.gt2201` (2019)
    instead of `huion.tablet.gt221` (2018). In DrawTabData, `huion.tablet.gt221`
    (2018) is currently named `"Kamvas Pro 22 (2019)"` while `huion.tablet.gt2201`
    (2019) is named `"Kamvas 22 Pro (2019)"` — worth fixing in DrawTabData.
- **Unmatched configs that are close to DrawTabData models (kept unmatched pending verification):**
  - `XP-Pen/Star G640S.json` (`0x0906`) vs `xppen.tablet.g640sv2` (`Star G640S V2 Android`)
  - `XP-Pen/Artist 13.3.json` (`0x000b`) vs `xppen.tablet.artist133v2` (`Artist 13.3 V2`)
  - All remaining unmatched Huion (12), XP-Pen (8 others), UGEE (2), Gaomon (28),
    and VEIKK (17) configs are models not currently in DrawTabData.

## Files

- [otd-tablets.json](otd-tablets.json): OTD's name, physical and pen specs, and
  USB identifiers for each tablet. Written by `extract-otd-configs.mjs`; do not edit.
- [otd-entity-audit.json](otd-entity-audit.json): the hand-made verdicts, keyed
  by `<otdFile>|<entityId>`. A match with no entry is unreviewed.
- [otd-entity-matches.json](otd-entity-matches.json): the two joined, one row
  per configuration, with `entityId`, `entityIds`, `basis`, `cardinality`, and
  `audit`.
- [extract-otd-configs.mjs](extract-otd-configs.mjs): refreshes
  `otd-tablets.json` from GitHub (defaults to OTD's `0.6.x` branch).
- [match-otd-entities.mjs](match-otd-entities.mjs): makes
  `otd-entity-matches.json`. Its header explains the matching rules and overrides.

OTD's `Name` is the only reliable key for a model. Many tablets share a USB
vendor and product ID pair.

## Repeat the match

With Node 18 or later and a clone of DrawTabData, run this from this folder:

```sh
node extract-otd-configs.mjs        # optional: refresh the OTD 0.6.x snapshot
node match-otd-entities.mjs /path/to/DrawTabData > otd-entity-matches.json
```

The second command also lists any verdict whose match no longer exists.

## Where it came from

The original two source data files were copied from DrawTabData and later
refreshed here. Their earlier history stays in the original repositories:

- DrawTabData:
  [data files](https://github.com/TheSevenPens/DrawTabData/tree/655938db1bcc33f8b3373418ccdac2c139a1acd4/data/otd),
  [snapshot added](https://github.com/TheSevenPens/DrawTabData/commit/64715a6),
  [specs added](https://github.com/TheSevenPens/DrawTabData/commit/249473f),
  [verdicts applied](https://github.com/TheSevenPens/DrawTabData/commit/a852e2f) and
  [updated](https://github.com/TheSevenPens/DrawTabData/commit/3ef0c37).
- DrawTabDataExplorer:
  [the original matcher](https://github.com/TheSevenPens/DrawTabDataExplorer/blob/2a4b15321b6ecb746a9fa09b25a96631215ca072/src/lib/otd-entity-match.ts)
  and its [tests](https://github.com/TheSevenPens/DrawTabDataExplorer/blob/2a4b15321b6ecb746a9fa09b25a96631215ca072/src/lib/otd-entity-match.test.ts).
