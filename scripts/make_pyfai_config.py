"""Create an example pyFAI integration configuration (JSON): 1D integration in 2θ.

Also a Sphinx extension that creates this configuration in ``_generated/``.
"""

import argparse
import json
import os
from typing import TYPE_CHECKING
from typing import Sequence

from pyFAI.detectors import Detector
from pyFAI.integrator.azimuthal import AzimuthalIntegrator
from pyFAI.units import hc
from pyFAI.worker import Worker

if TYPE_CHECKING:
    from sphinx.application import Sphinx


def main(
    json_filename: str,
    shape: Sequence[int] = (128, 128),
    pixel_size: float = 400e-6,
    distance: float = 0.05,
    energy: float = 12.0,
) -> None:
    detector = Detector(pixel1=pixel_size, pixel2=pixel_size, max_shape=shape)
    # The direct beam is at the center of the detector
    integrator = AzimuthalIntegrator(
        dist=distance,
        poni1=shape[0] * pixel_size / 2,
        poni2=shape[1] * pixel_size / 2,
        detector=detector,
        wavelength=hc / energy * 1e-10,
    )
    worker = Worker(azimuthalIntegrator=integrator, shapeOut=(1, 500), unit="2th_deg")
    worker.method = ("no", "csr", "cython")
    with open(json_filename, "w") as f:
        json.dump(worker.get_config(), f, indent=2)


def setup(app: "Sphinx") -> dict:
    app.connect("builder-inited", _make_doc_config)
    return {"parallel_read_safe": True, "parallel_write_safe": True}


def _make_doc_config(app: "Sphinx") -> None:
    dirname = os.path.join(app.srcdir, "_generated")
    os.makedirs(dirname, exist_ok=True)
    main(os.path.join(dirname, "pyfai_example.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_filename", help="pyFAI configuration file to write")
    parser.add_argument(
        "--shape",
        type=int,
        nargs=2,
        default=(128, 128),
        metavar=("ROWS", "COLUMNS"),
        help="Image shape (default: 128 128)",
    )
    parser.add_argument(
        "--pixel-size",
        type=float,
        default=400e-6,
        help="Pixel size in m (default: 4e-4)",
    )
    parser.add_argument(
        "--distance",
        type=float,
        default=0.05,
        help="Sample-detector distance in m (default: 0.05)",
    )
    parser.add_argument(
        "--energy", type=float, default=12.0, help="Beam energy in keV (default: 12)"
    )
    args = parser.parse_args()
    main(args.json_filename, args.shape, args.pixel_size, args.distance, args.energy)
