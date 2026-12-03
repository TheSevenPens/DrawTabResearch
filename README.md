# DrawTabResearch

Research on drawing tablets, pen displays, drivers, and related software. Each investigation records the method, findings, and supporting data.

## Investigations

- [Tablet Driver Install Footprint](investigations/tablet-driver-install-footprint/README.md) covers sampled Windows, macOS, and Linux installers. It includes file fingerprints, package and filesystem evidence, and an analysis of installing drivers from multiple brands. The published findings distinguish static inspection from questions that still need live testing.

- [Wacom Driver Support Lifespans](investigations/wacom-driver-support/README.md) tracks model-level Windows and macOS endpoints, release-note evidence, and a reproducible support-duration histogram.

## OpenTabletDriver on Linux

- [Install OpenTabletDriver](otd-linux-install-guide/linux-otd-install.md)
- [Uninstall OpenTabletDriver](otd-linux-install-guide/linux-otd-uninstall.md)
- [Advanced installation options](otd-linux-install-guide/linux-otd-advanced.md)
- [Installation lab verification](otd-linux-install-guide/linux-otd-install-verification.md)

## Test lab

- [Linux VM lab setup](lab/linux-vm-lab-setup.md) covers the hypervisor, remote access, graphical console, and host settings used for VM testing.

Tablet specifications and structured reference data are maintained in [DrawTabData](https://github.com/TheSevenPens/DrawTabData).
