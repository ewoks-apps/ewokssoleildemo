# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.2] - 2026-12-01

- Test bench scripts: save the executed workflow with all its inputs

## [1.1.1] - 2026-12-01

## [1.1.0] - 2026-11-30

- Add the workflows `xrpdmap_flyscan` and `xrpdmap_flyscan_select_area`: ROI maps of integrated diffraction patterns
- Add the task `SumRois`
- `FlyscanToBliss`: support 1D scans
- Add scripts to make a pyFAI configuration and simulated XRPD map data
- Rename the script `make_flyscan_data.py` to `make_xrf_flyscan_data.py`
- Rename the test bench scripts to `testbench_xrf_process_scan.py` and `testbench_xrf_select_area.py`
- Add the test bench scripts `testbench_xrpd_process_scan.py` and `testbench_xrpd_select_area.py`
- `make_pymca_config.py`: give the beam energy and the detector calibration as options instead of a NeXus file

## [1.0.1] - 2026-11-29

- Use an SPDX license expression in the package metadata

## [1.0.0] - 2026-11-26

### Added

- Workflow `xrfmap_flyscan`: XRF maps from FlyScan NeXus files.
- Workflow `xrfmap_flyscan_select_area`: XRF maps and selection of the next scan area.
- Task `FlyscanToBliss`: FlyScan map as a Bliss scan.
- Task `SelectArea`: largest region with a high signal, scanned with smaller pixels.
- Script `make_flyscan_data.py`: FlyScan NeXus file with simulated XRF spectra.
- Test bench scripts `testbench_process_scan.py` and `testbench_select_area.py`.
- ewoksjob worker configurations `config_redis.py` and `config_sqlite.py`.
- Documentation with tutorials.

[Unreleased]: https://github.com/ewoks-apps/ewokssoleildemo/compare/v1.1.2...HEAD
[1.1.2]: https://github.com/ewoks-apps/ewokssoleildemo/compare/v1.1.1...v1.1.2
[1.1.1]: https://github.com/ewoks-apps/ewokssoleildemo/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/ewoks-apps/ewokssoleildemo/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/ewoks-apps/ewokssoleildemo/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/ewoks-apps/ewokssoleildemo/releases/tag/v1.0.0
