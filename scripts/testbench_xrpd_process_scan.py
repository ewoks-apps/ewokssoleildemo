"""Start a FlyScan scan on the test bench, then submit the XRPD workflow to an ewoksjob worker.

UNTESTED: requires the FlyScan Tango devices.
Set EWOKS_CONFIG_URI to the ewoksjob configuration of the worker, for example scripts/config_redis.py.
"""

import argparse
import os
import pathlib
import time

import tango
from ewoksjob.client import submit


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("flyscan_config", help="FlyScan configuration file (.cfg)")
    parser.add_argument("pyfai_config", help="pyFAI configuration file (.json)")
    parser.add_argument("processed_dir", help="Directory for the results")
    parser.add_argument(
        "--server", default="flyscan/core/server.1", help="FlyScan server device"
    )
    args = parser.parse_args()

    server = tango.DeviceProxy(args.server)
    server.set_timeout_millis(30000)
    merger = tango.DeviceProxy(server.mergerDevice)

    server.configuration = pathlib.Path(args.flyscan_config).read_text().splitlines()
    server.Start()
    while server.state() in (tango.DevState.RUNNING, tango.DevState.STANDBY):
        print(f"{server.scanProgress:.0f} %")
        time.sleep(1)
    filename = list(merger.outputNexusFiles)[-1]
    print("Scan saved in", filename)

    # The worker must see the files at the same paths
    basename = os.path.splitext(os.path.basename(filename))[0]
    processed_dir = os.path.abspath(args.processed_dir)
    # Parameters for the simulated detector image Simu_image
    # and the positioners adc2 (fast axis) and adc1 (slow axis)
    inputs = [
        {"id": "convert", "name": "filename", "value": filename},
        {
            "id": "convert",
            "name": "output_filename",
            "value": f"{processed_dir}/{basename}_bliss.h5",
        },
        {
            "id": "config",
            "name": "filename",
            "value": os.path.abspath(args.pyfai_config),
        },
        {"id": "integrate", "name": "detector_name", "value": "Simu_image"},
        {
            "id": "integrate",
            "name": "output_filename",
            "value": f"{processed_dir}/{basename}_xrpd.h5",
        },
        {"id": "roi", "name": "rois", "value": {"roi1": [0, 2], "roi2": [2, 6]}},
        {"id": "regrid", "name": "positioners", "value": ["adc2", "adc1"]},
    ]
    future = submit(
        args=("xrpdmap_flyscan",),
        kwargs={
            "inputs": inputs,
            "load_options": {"root_module": "ewokssoleildemo.workflows"},
            "convert_destination": f"{processed_dir}/{basename}_workflow.json",
        },
    )
    print("Job", future.uuid)
    result = future.result()
    print("ROI maps", result["xrf_results_uri"])


if __name__ == "__main__":
    main()
