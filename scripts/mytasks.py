import numpy
import pydantic
from ewokscore import Task
from ewokscore.model import BaseInputModel
from ewokscore.model import BaseOutputModel


class SimulateSpectrumInputs(BaseInputModel):
    nchannels: int = pydantic.Field(1024, description="Number of channels.")
    peak_channel: int = pydantic.Field(500, description="Channel of the peak maximum.")
    peak_counts: float = pydantic.Field(1000, description="Counts at the peak maximum.")


class SimulateSpectrumOutputs(BaseOutputModel):
    spectrum: numpy.ndarray = pydantic.Field(description="Counts of each channel.")


class SimulateSpectrum(
    Task, input_model=SimulateSpectrumInputs, output_model=SimulateSpectrumOutputs
):
    """Simulate a spectrum: one Gaussian peak on a flat background."""

    def run(self) -> None:
        channels = numpy.arange(self.inputs.nchannels)
        x = (channels - self.inputs.peak_channel) / 10
        self.outputs.spectrum = self.inputs.peak_counts * numpy.exp(-0.5 * x**2) + 10


class SumRoiInputs(BaseInputModel):
    spectrum: numpy.ndarray = pydantic.Field(description="Counts of each channel.")
    start: int = pydantic.Field(description="First channel of the ROI.", examples=[450])
    stop: int = pydantic.Field(description="Channel after the ROI.", examples=[550])


class SumRoiOutputs(BaseOutputModel):
    roi_sum: float = pydantic.Field(description="Sum of the counts in the ROI.")


class SumRoi(Task, input_model=SumRoiInputs, output_model=SumRoiOutputs):
    """Sum the channels of a spectrum from ``start`` to ``stop`` (not included)."""

    def run(self) -> None:
        roi = self.inputs.spectrum[self.inputs.start : self.inputs.stop]
        self.outputs.roi_sum = float(numpy.sum(roi))


class NormalizeInputs(BaseInputModel):
    value: float = pydantic.Field(description="Value to normalize.")
    monitor: float = pydantic.Field(description="Monitor value.", examples=[1000])


class NormalizeOutputs(BaseOutputModel):
    normalized: float = pydantic.Field(
        description="Value divided by the monitor value."
    )


class Normalize(Task, input_model=NormalizeInputs, output_model=NormalizeOutputs):
    """Divide a value by a monitor value."""

    def run(self) -> None:
        self.outputs.normalized = self.inputs.value / self.inputs.monitor
