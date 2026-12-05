# Pen technology, pressure and controls coverage

This investigation makes the December 5, 2026 backfills repeatable. DrawTabData
remains the source of truth for model records. The links below pin the accepted
evidence notes rather than duplicating them as a second catalog.

| Field | Blank before both PRs | Filled | Blank after both PRs |
| --- | ---: | ---: | ---: |
| Pen technology | 62 | 62 | 0 |
| Pressure levels | 45 | 30 | 15 |
| Side buttons | 42 | 36 | 6 |
| Rear eraser | 46 | 39 | 7 |

Both revisions contain 147 pen models. Existing values in these four fields
were unchanged. The 28 remaining cells are spread across 18 models.

- Base: [before both PRs](https://github.com/TheSevenPens/DrawTabData/tree/6e7c6c7d64b66de41d0b78ee7ee36246d73fc939).
- Technology: [DrawTabData #130](https://github.com/TheSevenPens/DrawTabData/pull/130) and [pinned technology sources](https://github.com/TheSevenPens/DrawTabData/blob/acc30431325fece875154e12dcf0b3fed869e370/docs/PEN-TECH-EVIDENCE.md).
- Pressure and controls: [DrawTabData #131](https://github.com/TheSevenPens/DrawTabData/pull/131) and [pinned model sources](https://github.com/TheSevenPens/DrawTabData/blob/b274382ea47ff9ba8ac6ea2e80fe88ee8ecd61b0/docs/PEN-PRESSURE-CONTROLS-EVIDENCE.md).
- [Open questions and where to look next](remaining-gaps-2026-12-05.json) is a dated research register, not an import. A documented reason to leave a cell blank is not necessarily an open research task.

## Repeat the audit

With Python 3 and a clone of DrawTabData, run this from the investigation folder:

```sh
python3 audit.py /path/to/DrawTabData
python3 audit.py /path/to/DrawTabData \
  --base 6e7c6c7d64b66de41d0b78ee7ee36246d73fc939 \
  --ref b274382ea47ff9ba8ac6ea2e80fe88ee8ecd61b0 \
  --verify-gap-register remaining-gaps-2026-12-05.json
```

The first command reports the checked-out revision; the second verifies the
recorded comparison and the exact gaps in the pinned snapshot. Both read Git
objects without changing either repository. Fetch missing revisions if your
clone is shallow. Use the current output to find stale entries in the register.
Keep new dated observations separate from the historical snapshot.

## How to decide what to enter

1. Match the full pen model **and** tablet or display. Start with the
   manufacturer’s manual and exact product page, including regional pages.
   Validate the title and the hardware diagram before using a generic
   marketing comparison. When relying on a reviewer or catalog chart, preserve
   that source and the inference it supports.
2. Classify the writing channel, not ancillary electronics. Samsung S Pen
   drawing is Passive EMR like Wacom CP-913/CP-923; a Bluetooth battery
   does not change that. Apple Pencil is its own category. Huion’s HS200/HS230
   are Active capacitive, not Active EMR. A shared category is not a
   compatibility claim.
3. Record numeric pressure levels for a documented pen/digitizer pairing.
   Keep differing display and firmware observations separate; do not use a
   marketing label, a binary tip switch, or activation-force measurements as
   a substitute. If the catalog has a single shared cell and credible pairings
   differ, leave that cell blank and retain the pair-specific observations.
4. Count independent side inputs, not pieces of plastic. A documented
   two-action rocker counts as two; a touch or squeeze gesture does not count
   as a physical button. Only a rear eraser belongs in `Eraser`; erase mode,
   a charging port and a battery cap do not count. Use a hardware drawing or
   clear full-pen views before recording absence.
5. Put supported updates in DrawTabData's `source/pens`, preserve populated
   fields unless explicitly correcting a verified error, and regenerate the
   public bundles and manifest. Run the format, generation, data-quality,
   type and test checks. Attach model-specific citations to the data change.

## Useful follow-up distinctions

- The same catalog label can hide a different part: the Deco 640 page calls
  its bundled pen P01(16K) in the table and PN01D in the FAQ. Do not merge that
  record with the original P01 on name alone.
- The UE16 U-Pencil is the battery-free display pen; the same name is used
  for rechargeable UT2/UT3 accessories. Route part questions through the
  tablet's exact model and a matching pen SKU.
- Existing fields were deliberately out of scope. Huion's [family
  comparison](https://community.huion.com/blog/what-are-the-differences-between-pw600-pw600s-pw600l-and-pw600a)
  says PW600L has three side buttons and PW600S a rear eraser, unlike the
  pinned catalog values. Treat these as review leads, not corrections.
  Verify the exact accessory and any regional differences before changing
  already-populated fields.
