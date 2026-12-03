# Huion and XPPen driver release history

Evidence and repeatable acquisition for the December 3, 2026 import in
[DrawTabData #125](https://github.com/TheSevenPens/DrawTabData/pull/125).
The catalog records are maintained in DrawTabData; the exact imported
[Huion bundle](https://github.com/TheSevenPens/DrawTabData/blob/c6fbf560574e20c3d503bb76bba34541fd03c587/data/drivers/HUION-drivers.json)
and [XPPen bundle](https://github.com/TheSevenPens/DrawTabData/blob/c6fbf560574e20c3d503bb76bba34541fd03c587/data/drivers/XPPEN-drivers.json)
are pinned here rather than copied.

| Brand | Windows | macOS | Linux | Total |
| --- | ---: | ---: | ---: | ---: |
| Huion | 51 | 46 | 14 | 111 |
| XPPen | 16 | 17 | 9 | 42 |

These counts represent publicly verified, versioned releases found in the global site
archives, not every historical release, every regional rollout, or per-tablet
compatibility. A site-posted date is not an installer build timestamp or a date
that a version was offered to every product. No installers were archived or run.

## Evidence files

- [Huion changelog observations](huion-log-observations-2026-12-03.json): 96 literal
  OS/version/date rows, including two duplicate mentions.
- [Huion model-page evidence](huion-model-evidence-2026-12-03.json): representative
  package links, date conflicts, excluded utilities and product-specific packages.
- [XPPen download observations](xppen-download-observations-2026-12-03.json): 82
  distinct artifact/date/label observations before vetting, drawn from 1,714
  matching listings across 83 product pages. Two additional indexed pages had no
  matching desktop driver downloads.

## Repeat the search

From this folder, with Python 3 and curl available:

```sh
python3 extract_huion.py > huion-current.json
python3 extract_xppen.py > xppen-current.json
```

These commands fetch public pages and metadata only. Save new outputs separately
from the dated snapshots. Check Huion's failures and the XPPen coverage printed
to stderr before trusting counts; changes in site layout or network failures can
make the latter extractor miss rows. The scripts collect evidence, not ready-to-
import catalog changes. Review new and changed candidates against the pinned
bundles by brand, OS and full version.

### Huion

Start with the [global driver update log](https://www.huion.com/download/driver-update-log),
keeping the Windows, Mac and Linux tabs separate. Strip the cosmetic leading
`v` only; preserve explicit beta names. Prefer the OS changelog date when a model
page supplies a different posting date. Cross-check the
[model download center](https://www.huion.com/download), whose public selector
returned 117 product IDs. The model scan found 17 additional versions, including
the December 3 Windows and macOS postings missing from the log. For builds only
on model pages, use the earliest attributable posting and retain the model scope
and discrepancies. Keep Chinese or other regional findings separate unless the
identical version and package are established.

### XPPen

The [global download center](https://www.xp-pen.com/download) indexes product pages.
Check both the current and older entries under each OS. Preserve the full version,
including date-like build suffixes, but use the displayed site posting date.
The raw extractor does not resolve downloads or decide which releases to import.
Where labels disagree, compare the publisher's download redirect with a HEAD
request (no response body) and prefer corroborated listings. A listing's
`updateLogMarkerCount` is a raw HTML marker count, not the number of release notes.

Linux Debian, RPM and tar packages of the same build are one release. Some
formats appeared later; use the earliest corroborated date for the build.
For example, ACK05's download labels called one build `3.4.9.240205`, but its
three official download handlers returned `3.4.9-240131` filenames. The import
uses the latter with the [Deco 02](https://www.xp-pen.com/download/deco-02.html)
listing date. Preserve separately named tablet builds, such as the Star G640S
OSU package and the March 2026 Artist Pro 27 (Gen 2) builds; don't assume these
cover sibling models. Leave out named accessories' separate control utilities,
firmware, and legacy downloads without a verified software version. Manuals can
confirm a build existed but do not necessarily establish its release date.

### Before importing

1. Review date conflicts, date precision, and model/region scope.
2. Add each exact brand/OS/build once, with an official source URL.
3. Save a download URL only when tied to the build; never imply that one
   product's installer covers every tablet or Linux distribution.
4. Do not put a product download link in the release notes field if it contains
   no release notes. Keep ambiguous builds out until their identity is known.
5. Run the [DrawTabData driver checks](https://github.com/TheSevenPens/DrawTabData/blob/c6fbf560574e20c3d503bb76bba34541fd03c587/docs/UPDATING-DRIVERS.md) before opening a PR.
