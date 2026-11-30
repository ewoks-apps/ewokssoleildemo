import h5py
import numpy
import pytest

from ewokssoleildemo.tasks.flyscan import FlyscanToBliss


@pytest.mark.parametrize("scan_shape", [(3, 4), (12,)], ids=["map", "1d"])
def test_flyscan_to_bliss(tmp_path, scan_shape):
    nchan = 5
    spectra = numpy.arange(12 * nchan).reshape(scan_shape + (nchan,))
    samx = numpy.arange(12, dtype=float).reshape(scan_shape) + 5
    filename = str(tmp_path / "flyscan.nxs")
    with h5py.File(filename, "w") as nxroot:
        entry = nxroot.create_group("flyscan_1")
        entry.attrs["NX_class"] = "NXentry"
        entry["end_time"] = "2026-11-30T17:42:51"
        mono = entry.create_group("BEAMLINE/Monochromator")
        mono.attrs["NX_class"] = "NXmonochromator"
        mono["energy"] = 12.0
        mono["energy"].attrs["units"] = "keV"
        scan_data = entry.create_group("scan_data")
        scan_data["xmap1channel00"] = spectra
        scan_data["xmap1icr00"] = numpy.ones(scan_shape)
        scan_data["samx_dataset"] = samx
        scan_data["i0"] = numpy.ones(scan_shape)

    bliss_filename = str(tmp_path / "bliss.h5")
    task = FlyscanToBliss(
        inputs={"filename": filename, "output_filename": bliss_filename}
    )
    task.execute()

    assert task.outputs.bliss_scan_uri == f"{bliss_filename}::/1.1"
    assert task.outputs.bliss_filename == bliss_filename
    assert task.outputs.scan_number == 1
    with h5py.File(bliss_filename, "r") as root:
        scan = root["1.1"]
        numpy.testing.assert_array_equal(
            scan["measurement/xmap1_det00"][()], spectra.reshape(-1, nchan)
        )
        numpy.testing.assert_array_equal(scan["measurement/samx"][()], samx.flatten())
        assert scan["instrument/xmap1_det00/trigger_count_rate"].shape == (12,)
        assert scan["measurement/i0"].shape == (12,)
        assert scan["instrument/positioners_start/samx"][()] == 5
        assert scan["instrument/positioners_start/energy"][()] == 12
        assert scan["end_time"][()] == b"2026-11-30T17:42:51"
