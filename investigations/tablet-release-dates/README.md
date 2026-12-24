# Drawing tablet release-date evidence and judgment audit

Public-source export of the original research, not a reconstruction from today's catalog. Covers 398 models across the pinned [DrawTabData snapshot](https://github.com/TheSevenPens/DrawTabData/tree/6ee32bb39b3ccb773865e93333d4bb6b974e436b). Keep this alongside the [Wacom driver-support lifespan study](../wacom-driver-support/README.md), where tablet release dates are the starting point for the calculation.

| File | Contents |
| --- | --- |
| [evidence.json](evidence.json) | 398 original model identities and assessments, and 564 public evidence records. Includes source URLs, date precision, geography, event type, model applicability, and source independence. |
| [judgment-audit-2026-11-01.json](judgment-audit-2026-11-01.json) | 398 historical judgments, including baseline comparison, original category, recommendations, and source IDs. |
| [followup-2026-12-24.json](followup-2026-12-24.json) | Follow-up pass (Dec 24, 2026) covering all 115 undated (10) and year-only (105) tablets against DrawTabData commit `655938d`, with proposed dates (`YYYY-MM-DD`, `YYYY-MM`, or `YYYY`), confidence levels, source URLs, applied/deferred status, and 5 companion pen `ReleaseYear` adjustments. Leaves the Oct/Nov 2026 baseline files untouched. |

## How to read it

- Join by `entity_id` for models and by `id` for evidence. Model IDs can be reused. The assessment's date and region apply to the exact variant and event its source supports.
- Keep public announcement, order opening or retail availability, shipment, manual copyright, regulator filing, and later reporting distinct. A review showing an already available device can bound a date without establishing its first sale. Do not convert a year or month to an invented day.
- A page quoting or syndicating someone else's release is not independent corroboration. Use the evidence's applicability and independence fields to decide what conflicts need another source.
- The November 1 audit reports 43 category A candidates (28 proposed replacements at stated precision and 15 earlier bounds without exact replacements), 29 B, 182 C, and 144 D. These are historical research classifications, **not** current or approved changes to the catalog. See the judgment file's methodology for how those categories were defined.
- The judgment audit was recorded against an earlier 557-record evidence snapshot. The recovered evidence file had 568 records before public-only filtering, so the two originals are not byte-identical snapshots; retained evidence references resolve against this export. Original file digests are recorded in the JSON. Nonpublic leads, source quotations, raw search logs, and the duplicated decisive-source dictionary are intentionally not included. Some rationale text was removed where it depended on a nonpublic lead; recheck such judgments before reuse.

## Resume the research

Start with the audit's bounds and unresolved gaps, then compare against current DrawTabData without overwriting this baseline. For example, the CTE-630BT record distinguishes [a scheduled Japanese date](https://www.itmedia.co.jp/pcupdate/articles/0503/22/news093.html) from a later U.S. announcement and availability claim. Neither alone should be called the world first-sale date. When adding evidence, record its source date, event date, region, precision, and exact model before proposing a catalog correction.
