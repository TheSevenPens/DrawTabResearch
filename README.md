# DrawTabResearch

Research on drawing tablets, pen displays, drivers, and related software. Each investigation records the method, findings, and supporting data.

## Investigations

- [Tablet Driver Install Footprint](investigations/tablet-driver-install-footprint/README.md) covers sampled Windows, macOS, and Linux installers. It includes file fingerprints, package and filesystem evidence, and an analysis of installing drivers from multiple brands. The published findings distinguish static inspection from questions that still need live testing.

- [Huion and XPPen Driver Release History](investigations/huion-xppen-driver-releases/README.md) preserves manufacturer listing evidence and repeatable Windows, macOS, and Linux collection scripts.

- [Wacom Driver Support Lifespans](investigations/wacom-driver-support/README.md) tracks model-level Windows and macOS endpoints, release-note evidence, and a reproducible support-duration histogram.

- [Drawing Tablet Release Dates](investigations/tablet-release-dates/README.md) preserves the model-level source evidence and the 2026 judgment audit, including uncertain dates and proposed corrections.
- [Drawing Tablet Launch Prices](investigations/drawing-tablet-launch-prices/README.md) preserves workbook observations, source references, and grouping caveats for screenless tablets and pen displays.

- [Pen Spec Coverage](investigations/pen-spec-coverage/README.md) preserves the backfill methodology, remaining evidence gaps, and a repeatable coverage audit.

- [osu! Drawing Tablet Usage Analysis](investigations/osu-drawtab-usage/README.md) preserves dated `osuconfigs.com` and osu! community snapshots, anonymized `CTL-472` active area CSVs, and reproducible chart scripts supporting DrawingTabletDocs.

- [OpenTabletDriver Tablet Mapping](investigations/otd-tablet-mapping/README.md) preserves a snapshot of OpenTabletDriver's tablet configurations, the match from each one to a DrawTabData tablet, and the hand-made review verdicts.

## OpenTabletDriver on Linux

- [Install OpenTabletDriver](otd-linux-install-guide/linux-otd-install.md)
- [Uninstall OpenTabletDriver](otd-linux-install-guide/linux-otd-uninstall.md)
- [Advanced installation options](otd-linux-install-guide/linux-otd-advanced.md)
- [Installation lab verification](otd-linux-install-guide/linux-otd-install-verification.md)

## Test lab

- [Linux VM lab setup](lab/linux-vm-lab-setup.md) covers the hypervisor, remote access, graphical console, and host settings used for VM testing.

Tablet specifications and structured reference data are maintained in [DrawTabData](https://github.com/TheSevenPens/DrawTabData).
