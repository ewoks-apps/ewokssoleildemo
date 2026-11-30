import numpy


def simulate_spectrum(
    nchannels: int = 1024, peak_channel: int = 500, peak_counts: float = 1000
) -> numpy.ndarray:
    """Simulate a spectrum: one Gaussian peak on a flat background."""
    channels = numpy.arange(nchannels)
    peak = peak_counts * numpy.exp(-0.5 * ((channels - peak_channel) / 10) ** 2)
    return peak + 10


def sum_roi(spectrum: numpy.ndarray, start: int, stop: int) -> float:
    """Sum the channels of a spectrum from ``start`` to ``stop`` (not included)."""
    return float(numpy.sum(spectrum[start:stop]))


def normalize(value: float, monitor: float) -> float:
    """Divide a value by a monitor value."""
    return value / monitor
