"""Repeat on the test bench: start a FlyScan scan, submit the XRPD workflow that selects
the next scan area to an ewoksjob worker, and write this area in the FlyScan configuration.

UNTESTED: requires the SOLEIL fs library and the FlyScan Tango devices.
Set EWOKS_CONFIG_URI to the ewoksjob configuration of the worker, for example scripts/config_redis.py.
"""

import argparse
import logging
import os

from ewoksjob.client import submit
from fs.client import proxy


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("flyscan_config", help="Name of the FlyScan configuration")
    parser.add_argument("pyfai_config", help="pyFAI configuration file (.json)")
    parser.add_argument("processed_dir", help="Directory for the results")
    parser.add_argument("--nscans", type=int, default=3, help="Number of scans")
    parser.add_argument(
        "--server", default="flyscan/core/server.1", help="FlyScan server device"
    )
    args = parser.parse_args()

    fss = proxy.FlyScanServerWrapper()
    fss._logger.setLevel(logging.CRITICAL)
    fss.relocate(args.server)
    fss._logger.setLevel(logging.INFO)

    for _ in range(args.nscans):
        fss.set_cfg(args.flyscan_config)
        fss.start(True)
        filename = list(fss.data_files_list())[-1]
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
            {"id": "select", "name": "signal", "value": "roi1"},
        ]
        future = submit(
            args=("xrpdmap_flyscan_select_area",),
            kwargs={
                "inputs": inputs,
                "load_options": {"root_module": "ewokssoleildemo.workflows"},
                "convert_destination": f"{processed_dir}/{basename}_workflow.json",
            },
        )
        result = future.result()
        print("Next area", result)

        # The positions are in µm. The easy-config has x0 and y0 in mm.
        x0, y0, width, height = result["sample_area"]
        fss.reload_config(args.flyscan_config, False)
        easy_config = getattr(fss.cfgs, args.flyscan_config).easy_config
        easy_config.parameters.sample_area = [x0 / 1000, y0 / 1000, width, height]
        easy_config.parameters.pixel_size_in_um = result["pixel_size"]
        fss.save_config(args.flyscan_config, False)


if __name__ == "__main__":
    main()
