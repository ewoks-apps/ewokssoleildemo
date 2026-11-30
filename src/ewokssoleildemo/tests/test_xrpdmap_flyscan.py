import json

import h5py
import numpy
from ewokscore import execute_graph


def test_xrpdmap_flyscan(tmp_path):
    nrows, ncols, nbpt_rad = 3, 4, 50
    filename = str(tmp_path / "flyscan.nxs")
    with h5py.File(filename, "w") as nxroot:
        entry = nxroot.create_group("flyscan_1")
        entry.attrs["NX_class"] = "NXentry"
        entry["end_time"] = "2026-11-30T17:42:51"
        scan_data = entry.create_group("scan_data")
        scan_data["image"] = numpy.ones((nrows, ncols, 64, 64), dtype=numpy.uint16)
        samz, samx = numpy.meshgrid(
            numpy.arange(nrows), numpy.arange(ncols), indexing="ij"
        )
        scan_data["samx_dataset"] = samx.astype(float)
        scan_data["samz_dataset"] = samz.astype(float)

    config_filename = str(tmp_path / "pyfai.json")
    config = {
        "application": "worker",
        "version": 5,
        "poni": {
            "dist": 0.1,
            "poni1": 0.00176,
            "poni2": 0.00176,
            "rot1": 0,
            "rot2": 0,
            "rot3": 0,
            "detector": "Detector",
            "detector_config": {
                "pixel1": 55e-6,
                "pixel2": 55e-6,
                "max_shape": [64, 64],
            },
            "wavelength": 1e-10,
        },
        "nbpt_rad": nbpt_rad,
        "unit": "2th_deg",
        "method": ["no", "csr", "cython"],
    }
    with open(config_filename, "w") as f:
        json.dump(config, f)

    output_filename = str(tmp_path / "xrpd.h5")
    inputs = [
        {"id": "convert", "name": "filename", "value": filename},
        {
            "id": "convert",
            "name": "output_filename",
            "value": str(tmp_path / "bliss.h5"),
        },
        {"id": "config", "name": "filename", "value": config_filename},
        {"id": "integrate", "name": "detector_name", "value": "image"},
        {"id": "integrate", "name": "output_filename", "value": output_filename},
        {"id": "roi", "name": "rois", "value": {"ring": [0, 1]}},
        {"id": "regrid", "name": "positioners", "value": ["samx", "samz"]},
    ]
    result = execute_graph(
        "xrpdmap_flyscan",
        inputs=inputs,
        load_options={"root_module": "ewokssoleildemo.workflows"},
    )

    assert result["xrf_results_uri"] == f"{output_filename}::/1.1/regrid/results"
    with h5py.File(output_filename, "r") as root:
        assert root["1.1/image_integrate/integrated/intensity"].shape == (
            nrows * ncols,
            nbpt_rad,
        )
        assert root["1.1/regrid/results/parameters/ring"].shape == (ncols, nrows)
