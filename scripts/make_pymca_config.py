"""Create an example PyMca configuration: Ta L, Si K and Ar K lines.

Also a Sphinx extension that creates this configuration in ``_generated/``.
"""

import argparse
import os
from typing import TYPE_CHECKING

from ewoksfluo.tasks.example_data.xrf_spectra import _get_configuration
from ewoksfluo.xrffit.pymca_config import pymca_configdict_from_model
from ewoksfluo.xrffit.pymca_config import pymca_configdict_to_file

if TYPE_CHECKING:
    from sphinx.application import Sphinx


def main(
    cfg_filename: str,
    energy: float = 12.0,
    zero: float = 0.0,
    gain: float = 0.01,
    noise: float = 0.1,
    fano: float = 0.114,
) -> None:
    model = _get_configuration(
        peaks={"Ta": "L", "Si": "K", "Ar": "K"},
        xmin=100,
        # Channel of the beam energy plus 10 %: includes the scatter peaks
        xmax=int(1.1 * (energy - zero) / gain),
        energy=energy,
        elements=["Ta", "Si"],
    )
    cfg = pymca_configdict_from_model(model)
    calibration = {"zero": zero, "gain": gain, "noise": noise, "fano": fano}
    for key, value in calibration.items():
        cfg["detector"][key] = value
        cfg["detector"][f"fixed{key}"] = 1
    pymca_configdict_to_file(cfg, cfg_filename)


def setup(app: "Sphinx") -> dict:
    app.connect("builder-inited", _make_doc_config)
    return {"parallel_read_safe": True, "parallel_write_safe": True}


def _make_doc_config(app: "Sphinx") -> None:
    dirname = os.path.join(app.srcdir, "_generated")
    os.makedirs(dirname, exist_ok=True)
    main(os.path.join(dirname, "pymca_example.cfg"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cfg_filename", help="PyMca configuration file to write")
    parser.add_argument(
        "--energy", type=float, default=12.0, help="Beam energy in keV (default: 12)"
    )
    parser.add_argument(
        "--zero",
        type=float,
        default=0.0,
        help="Energy of channel 0 in keV (default: 0)",
    )
    parser.add_argument(
        "--gain", type=float, default=0.01, help="keV per channel (default: 0.01)"
    )
    parser.add_argument(
        "--noise",
        type=float,
        default=0.1,
        help="Electronic noise in keV (default: 0.1)",
    )
    parser.add_argument(
        "--fano", type=float, default=0.114, help="Fano factor (default: 0.114)"
    )
    args = parser.parse_args()
    main(args.cfg_filename, args.energy, args.zero, args.gain, args.noise, args.fano)
