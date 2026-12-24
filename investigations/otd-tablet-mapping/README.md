# OpenTabletDriver tablet mapping

Which DrawTabData tablet each OpenTabletDriver (OTD) configuration describes.
This began as groundwork for
[DrawTabDataExplorer #308](https://github.com/TheSevenPens/DrawTabDataExplorer/issues/308),
which proposes storing OTD's tablet name on our tablet records. It was moved
here from DrawTabData and DrawTabDataExplorer on December 24, 2026, because it
is exploratory data and was not meant to be published in the catalog.

## Results

The snapshot holds 285 configurations from OTD commit
[`1cad28e`](https://github.com/OpenTabletDriver/OpenTabletDriver/tree/1cad28e3f6bc1616d4f01fbea127b105cddc0bbe/OpenTabletDriver.Configurations/Configurations)
(December 5, 2025). 231 of them are from the six brands that DrawTabData also
covers, and 174 of those match a tablet at DrawTabData commit
[`655938d`](https://github.com/TheSevenPens/DrawTabData/tree/655938db1bcc33f8b3373418ccdac2c139a1acd4).

| OTD vendor | Configurations | Matched |
| --- | ---: | ---: |
| Wacom | 82 | 82 |
| Huion | 66 | 51 |
| XP-Pen | 52 | 35 |
| Gaomon | 21 | 0 |
| UGEE | 8 | 5 |
| XenceLabs | 2 | 1 |

Of the 174 matches, 151 are approved, 12 are unclear and 11 are unreviewed.
None are rejected.

## Files

- [otd-tablets.json](otd-tablets.json): OTD's name, physical and pen specs, and
  USB identifiers for each tablet. Written by the script below; do not edit.
- [otd-entity-audit.json](otd-entity-audit.json): the hand-made verdicts, keyed
  by `<otdFile>|<entityId>`. A match with no entry is unreviewed.
- [otd-entity-matches.json](otd-entity-matches.json): the two joined, one row
  per configuration, with the match basis and the verdict. This is the table
  the Explorer used to show, and the file to start from for a new view.
- [extract-otd-configs.mjs](extract-otd-configs.mjs): refreshes
  `otd-tablets.json` from GitHub.
- [match-otd-entities.mjs](match-otd-entities.mjs): makes
  `otd-entity-matches.json`. Its header explains the matching rules.

OTD's `Name` is the only reliable key for a model. Many tablets share a USB
vendor and product ID pair.

## Repeat the match

With Node 18 or later and a clone of DrawTabData, run this from this folder:

```sh
node extract-otd-configs.mjs        # optional: refresh the OTD snapshot
node match-otd-entities.mjs /path/to/DrawTabData > otd-entity-matches.json
```

The second command also lists any verdict whose match no longer exists.

## Where it came from

The two source data files are unchanged copies. Their earlier history stays in
the original repositories:

- DrawTabData:
  [data files](https://github.com/TheSevenPens/DrawTabData/tree/655938db1bcc33f8b3373418ccdac2c139a1acd4/data/otd),
  [snapshot added](https://github.com/TheSevenPens/DrawTabData/commit/64715a6),
  [specs added](https://github.com/TheSevenPens/DrawTabData/commit/249473f),
  [verdicts applied](https://github.com/TheSevenPens/DrawTabData/commit/a852e2f) and
  [updated](https://github.com/TheSevenPens/DrawTabData/commit/3ef0c37).
- DrawTabDataExplorer:
  [the original matcher](https://github.com/TheSevenPens/DrawTabDataExplorer/blob/2a4b15321b6ecb746a9fa09b25a96631215ca072/src/lib/otd-entity-match.ts)
  and its [tests](https://github.com/TheSevenPens/DrawTabDataExplorer/blob/2a4b15321b6ecb746a9fa09b25a96631215ca072/src/lib/otd-entity-match.test.ts).
  `match-otd-entities.mjs` is a port that gives the same 231 rows.
