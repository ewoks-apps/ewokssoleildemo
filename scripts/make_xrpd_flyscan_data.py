"""Create a FlyScan NeXus file with simulated diffraction images of a Ta Siemens star on Si.

The NeXus file has the layout of the files from the SOLEIL DataMerger.
The images use the detector, the geometry and the energy of the pyFAI configuration.
"""

import argparse
import json

import h5py
import numpy
from pyFAI.calibrant import Calibrant
from pyFAI.worker import Worker


def main(pyfai_config: str, nxs_filename: str) -> None:
    fast = numpy.linspace(0, 10, 80)  # samx
    slow = numpy.linspace(0, 8, 60)  # samz
    samx, samz = numpy.meshgrid(fast, slow)
    ta = _siemens_star(samx, samz)

    worker = Worker()
    with open(pyfai_config) as f:
        worker.set_config(json.load(f))
    integrator = worker.ai
    rings = {
        name: Calibrant(dspacing=dspacing, wavelength=integrator.wavelength)
        .fake_calibration_image(integrator, Imax=100, resolution=0.5)
        .astype(numpy.float32)
        for name, dspacing in _PHASES.items()
    }

    numpy.random.seed(0)
    with h5py.File(nxs_filename, "w") as nxroot:
        entry = nxroot.create_group("flyscan_00002")
        entry.attrs["NX_class"] = "NXentry"
        entry["end_time"] = "2026-11-30T18:37:25"
        scan_data = entry.create_group("scan_data")
        scan_data.attrs["NX_class"] = "NXdata"
        images = scan_data.create_dataset(
            "merlin_image",
            shape=ta.shape + rings["Ta"].shape,
            dtype=numpy.uint16,
            chunks=(1, 1) + rings["Ta"].shape,
            compression="gzip",
        )
        images.attrs["interpretation"] = "image"
        for index in numpy.ndindex(ta.shape):
            image = ta[index] * rings["Ta"] + rings["Si"] + _BACKGROUND
            images[index] = numpy.random.poisson(image)
        scan_data["samx_dataset"] = samx
        scan_data["samz_dataset"] = samz
        scan_data["i0"] = numpy.random.poisson(10000, ta.shape)


# d-spacings in Å of the first lines of bcc Ta and of Si
_PHASES = {"Ta": [2.338, 1.653, 1.350], "Si": [3.135, 1.920, 1.637]}

_BACKGROUND = 5


def _siemens_star(x: numpy.ndarray, y: numpy.ndarray) -> numpy.ndarray:
    """Ta fraction: 8 spokes, thicker in the center."""
    x = x - x.mean()
    y = y - y.mean()
    angle = numpy.arctan2(y, x)
    radius = numpy.hypot(x, y)
    spokes = numpy.sin(8 * angle) > 0
    return spokes * (radius < 3.5) * (1 + 2 * numpy.exp(-(radius**2) / 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pyfai_config", help="pyFAI configuration file (.json)")
    parser.add_argument("nxs_filename", help="FlyScan NeXus file to write")
    args = parser.parse_args()
    main(args.pyfai_config, args.nxs_filename)
