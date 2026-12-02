# ewokssoleildemo

[![Pipeline](https://github.com/ewoks-apps/ewokssoleildemo/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/ewoks-apps/ewokssoleildemo/actions/workflows/test.yml)
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![License](https://img.shields.io/github/license/ewoks-apps/ewokssoleildemo)](https://github.com/ewoks-apps/ewokssoleildemo/blob/main/LICENSE.md)
[![Docs](https://readthedocs.org/projects/ewokssoleildemo/badge/?version=latest)](https://ewokssoleildemo.readthedocs.io/en/latest/?badge=latest)
[![PyPI](https://img.shields.io/pypi/v/ewokssoleildemo)](https://pypi.org/project/ewokssoleildemo/)

Ewoks workflows for the SOLEIL FlyScan test bench.
They make X-ray fluorescence maps and integrate diffraction images from FlyScan NeXus files.

## Getting started

```bash
pip install "ewokssoleildemo[job]"
```

Show the inputs of the workflow:

```bash
ewoks show xrfmap_flyscan --workflow-module ewokssoleildemo.workflows
```

Process a FlyScan file. Give the inputs with `-pn NODE:NAME=VALUE`:

```bash
ewoks execute xrfmap_flyscan --workflow-module ewokssoleildemo.workflows -pn ...
```

See the tutorial "Scenario 1: process a FlyScan file" in the documentation.

## Documentation

https://ewokssoleildemo.readthedocs.io/
