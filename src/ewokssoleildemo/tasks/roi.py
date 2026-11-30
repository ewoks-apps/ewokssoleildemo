"""Sum regions of interest of integrated diffraction patterns."""

from typing import Dict
from typing import Tuple

import h5py
import numpy
from ewokscore import Task
from ewokscore.model import BaseInputModel
from ewokscore.model import BaseOutputModel
from ewoksfluo.io.hdf5 import split_h5uri
from pydantic import Field


class Inputs(BaseInputModel):
    nxdata_url: str = Field(
        description="Integrated patterns: NXdata group with one pattern per scan point.",
        examples=[
            "/processed/datafile_0002_xrpd.h5::/1.1/merlin_image_integrate/integrated"
        ],
    )
    rois: Dict[str, Tuple[float, float]] = Field(
        description="Radial range of each ROI, in the radial units of the integration.",
        examples=[{"Ta_110": [25, 26], "Si_111": [18.5, 19.5]}],
    )


class Outputs(BaseOutputModel):
    results_uri: str = Field(
        description="ROI sums: the NXdata group 'parameters' in this group has one dataset per ROI.",
        examples=["/processed/datafile_0002_xrpd.h5::/1.1/roi/results"],
    )
    output_root_uri: str = Field(
        description="Scan group of the output file.",
        examples=["/processed/datafile_0002_xrpd.h5::/1.1"],
    )


class SumRois(Task, input_model=Inputs, output_model=Outputs):
    """Sum the intensity of each pattern in radial ranges."""

    def run(self) -> None:
        filename, h5path = split_h5uri(self.inputs.nxdata_url)
        with h5py.File(filename, "a") as h5file:
            nxdata = h5file[h5path]
            intensity = nxdata[nxdata.attrs["signal"]][()]
            radial = nxdata[nxdata.attrs["axes"][-1]][()]

            scan = h5file[h5path.split("/")[1]]
            if "roi" in scan:
                del scan["roi"]
            process = scan.create_group("roi")
            process.attrs["NX_class"] = "NXprocess"
            results = process.create_group("results")
            results.attrs["NX_class"] = "NXcollection"
            parameters = results.create_group("parameters")
            parameters.attrs["NX_class"] = "NXdata"
            for name, (start, stop) in self.inputs.rois.items():
                in_roi = (radial >= start) & (radial <= stop)
                parameters[name] = numpy.sum(intensity[:, in_roi], axis=1)
            parameters.attrs["signal"] = next(iter(self.inputs.rois))

            self.outputs.results_uri = f"{filename}::{results.name}"
            self.outputs.output_root_uri = f"{filename}::{scan.name}"
