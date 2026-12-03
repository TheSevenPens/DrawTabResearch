# Drawing tablet launch and early retail prices

A values-only export of the November 4, 2026 combined research workbook. It preserves the workbook's row numbers, evidence, and qualifications without publishing the workbook's formatting or document metadata. Original filename and SHA-256 are in [workbook provenance](workbook-provenance.json). The research used [DrawTabData snapshot a02671e](https://github.com/TheSevenPens/DrawTabData/tree/a02671e4a91fe994c912599da57b2e8ba303c606) (Explorer version 2026.11.01). Do not use this as a current-price guide. The [U.S. sales investigation](../drawing-tablet-sales-us/README.md) has a separate purpose and dataset.

| File | Rows | Purpose |
| --- | ---: | --- |
| [prices.json](prices.json) | 80 | Screenless model prices: launch MSRP and early, later, or current retail in separate columns. |
| [pen-display-prices.json](pen-display-prices.json) | 97 | Display price results and model and package qualifications. |
| [price-evidence.json](price-evidence.json) | 298 | Display price observations, source URLs, dates, markets, and evidence IDs. |
| [release-scope.json](release-scope.json) | 98 | Display release-window decisions and open questions. |
| [uncertain-candidates.json](uncertain-candidates.json) | 11 | Screenless models with ambiguous or missing dates. |
| [other-package-offers.json](other-package-offers.json) | 1 | Separate offer kept out of matched tablet-only prices. |
| [cutoff-review.json](cutoff-review.json) | 1 | Display boundary-year case kept separate. |
| [workbook-provenance.json](workbook-provenance.json) | 17 methodology rows | Original notes, worksheet counts, and source workbook fingerprint. |

## When rebuilding the summary tables

1. Pin the catalog and use the inclusive November 4, 2016 to November 4, 2026 release window from the workbook. Keep uncertain and boundary cases separate. Join on the Explorer entity ID, not the marketing name.
2. Select one comparable new-product, base-package U.S. amount per exact model. Keep published MSRP, launch retail, later review retail, preorder promotions, and unavailable or compare-at prices distinct. A present-day price is not evidence of a launch price. The display ledger includes observations with conditional or lower-confidence status; presence in the file does not mean inclusion in an MSRP summary.
3. Record the grouping rule explicitly. The historical screenless-by-brand write-up described diagonal bands of 6–<16, 16–<24, 24–<36 and 36–<50 cm; the [pinned Explorer implementation](https://github.com/TheSevenPens/DrawTabData/blob/a02671e4a91fe994c912599da57b2e8ba303c606/lib/entities/tablet-fields.ts#L239-L264) uses different inch boundaries. They are not interchangeable. For pen displays, the reported size grouping uses 11, 15, 20, 30, and 34 inch boundaries. Keep Wacom consumer and professional groups separately labeled (standard Intuos and One by Wacom vs. Intuos Pro; for displays, Wacom One and standard Cintiq vs. Cintiq Pro and Movink in the historical comparison).
4. Archive the selection rule and evidence IDs (or worksheet rows) **per output cell**, with sample size, median and endpoints. The workbook retains the evidence, not an exact row-level inclusion manifest for each subsequent chat summary. The 80/97 rows are model counts, not launch-price counts. There are 14 numeric screenless MSRP cells, 40 early-retail cells (not necessarily disjoint), and 53 numeric display launch-price cells. The later editorial tables reported selection counts of 44 and 58 under different criteria; those counts should not be represented as manufacturer-verified MSRP coverage.

## Why the medium maximum exceeded the large maximum

The reported **$279.99** medium non-Wacom maximum is [the contemporaneous Xencelabs launch report](https://www.postmagazine.com/Press-Center/Daily-News/2021/Xencelabs-launches-with-new-Pen-Tablet-product.aspx) for the Medium V1 **standard** package (BPH1212W-V1, original `Prices` row 60). The **$359.99** Quick Keys bundle is different. The V2 also has its own row and launch pricing. The earlier large non-Wacom comparison only had three priced observations (rows 32, 33 and 85), roughly $199–$199.99, so the sample maximum is not a general size premium. Don't substitute the unrelated display evidence row P204, which happens to contain a $279.99 reference price.
