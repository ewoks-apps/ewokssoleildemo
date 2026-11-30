import h5py
import numpy

from ewokssoleildemo.tasks.roi import SumRois


def test_sum_rois(tmp_path):
    filename = str(tmp_path / "xrpd.h5")
    with h5py.File(filename, "w") as root:
        nxdata = root.create_group("1.1/integrate/integrated")
        nxdata.attrs["signal"] = "intensity"
        nxdata.attrs["axes"] = ["points", "2th"]
        nxdata["2th"] = numpy.arange(10.0)
        nxdata["intensity"] = numpy.arange(30.0).reshape(3, 10)

    task = SumRois(
        inputs={
            "nxdata_url": f"{filename}::/1.1/integrate/integrated",
            "rois": {"a": [1, 2], "b": [5, 9]},
        }
    )
    task.execute()

    assert task.outputs.results_uri == f"{filename}::/1.1/roi/results"
    assert task.outputs.output_root_uri == f"{filename}::/1.1"
    with h5py.File(filename, "r") as root:
        parameters = root["1.1/roi/results/parameters"]
        numpy.testing.assert_array_equal(parameters["a"][()], [3, 23, 43])
        numpy.testing.assert_array_equal(parameters["b"][()], [35, 85, 135])
