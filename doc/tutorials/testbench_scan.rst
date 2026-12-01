Scenario 3: process a scan on the test bench
============================================

On the test bench, the processing starts at the end of the scan:

1. FlyScan scans the sample. The detectors measure at each point of the map.
2. The DataMerger, a SOLEIL Tango device, writes the scan data to one NeXus file.
3. A client submits the workflow for this file to an ewoksjob worker.

The workflows are the workflows of :doc:`process_file`: ``xrfmap_flyscan`` (XRF) and ``xrpdmap_flyscan`` (XRPD).

The client is a test bench script.
It sends a FlyScan configuration file to the FlyScan server and starts the scan.
At the end of the scan, it reads the NeXus file name from the DataMerger and submits the workflow.
Then it waits for the result of the workflow and prints the HDF5 URL of the maps.

Make the configuration
----------------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        Download :download:`make_pymca_config.py <../../scripts/make_pymca_config.py>`.
        Give the beam energy and the detector calibration of the XIA channels of the test bench:

        .. code-block:: bash

            python make_pymca_config.py pymca_testbench.cfg --energy 13.5 --zero -0.0295 --gain 0.010036 --noise -0.0824 --fano 0.1121

        The workflow uses ``pymca_testbench.cfg`` for the XRF fit. See :doc:`../howtoguides/pymca_config`.

    .. tab-item:: XRPD
        :sync: xrpd

        Download :download:`make_pyfai_config.py <../../scripts/make_pyfai_config.py>`.
        Give the image shape and the pixel size (m) of the detector of the test bench:

        .. code-block:: bash

            python make_pyfai_config.py pyfai_testbench.json --shape 1024 1024 --pixel-size 55e-6

        The default distance is 0.05 m. The default energy is 12 keV.
        To change them, add ``--distance <m>`` or ``--energy <keV>``.

        The workflow uses ``pyfai_testbench.json`` for the integration. See :doc:`../howtoguides/pyfai_config`.

Process a NeXus file of the test bench
--------------------------------------

Use a NeXus file that the DataMerger of the test bench wrote, for example ``/path/to/datafile.nxs``.
Use absolute file names for all inputs.

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        The XRF detectors are the XIA channels 02 and 03. The real time of each point is 25 ms.
        The counter is ``miVtf1``. The positioners are ``Tx`` (fast axis) and ``Tz`` (slow axis).

        .. code-block:: bash

            ewoks execute xrfmap_flyscan --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=/path/to/datafile.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_bliss.h5 \
                -pn 'sum:detector_names=["xmap1_det02","xmap1_det03"]' \
                -pn 'sum:detector_normalization_template=0.025*<instrument/{}/trigger_count_rate>/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)' \
                -pn sum:output_root_uri=$PWD/processed/datafile_xrf.h5::/1.1 \
                -pn fit:config=$PWD/pymca_testbench.cfg \
                -pn fit:energy_name=energy \
                -pn norm:counter_name=miVtf1 \
                -pn 'regrid:positioners=["Tx","Tz"]'

        The element maps are in ``/1.1/regrid/results/parameters`` of ``datafile_xrf.h5``.

    .. tab-item:: XRPD
        :sync: xrpd

        The detector images are in ``Simu_image``.
        The positioners are ``adc2`` (fast axis) and ``adc1`` (slow axis).

        .. code-block:: bash

            ewoks execute xrpdmap_flyscan --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=/path/to/datafile.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_bliss.h5 \
                -pn config:filename=$PWD/pyfai_testbench.json \
                -pn integrate:detector_name=Simu_image \
                -pn integrate:output_filename=$PWD/processed/datafile_xrpd.h5 \
                -pn 'roi:rois={"roi1":[0,2],"roi2":[2,6]}' \
                -pn 'regrid:positioners=["adc2","adc1"]'

        The ROI maps are in ``/1.1/regrid/results/parameters`` of ``datafile_xrpd.h5``.

To show the inputs without running the workflow, replace ``ewoks execute`` by ``ewoks show``.
The inputs are described in :doc:`process_file`.

Start the scan
--------------

Start a worker. See :doc:`../howtoguides/worker`. Then start the scan:

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        Download :download:`testbench_xrf_process_scan.py <../../scripts/testbench_xrf_process_scan.py>`, then:

        .. code-block:: bash

            EWOKS_CONFIG_URI=/path/to/config_redis.py \
                python testbench_xrf_process_scan.py scan.cfg pymca_testbench.cfg processed

        * ``pymca_testbench.cfg``: the PyMca configuration.

    .. tab-item:: XRPD
        :sync: xrpd

        Download :download:`testbench_xrpd_process_scan.py <../../scripts/testbench_xrpd_process_scan.py>`, then:

        .. code-block:: bash

            EWOKS_CONFIG_URI=/path/to/config_redis.py \
                python testbench_xrpd_process_scan.py scan.cfg pyfai_testbench.json processed

        * ``pyfai_testbench.json``: the pyFAI configuration.

* ``EWOKS_CONFIG_URI``: the ewoksjob configuration of the worker. See :doc:`../howtoguides/worker`.
* ``scan.cfg``: a local FlyScan configuration file. The script sends its content to the FlyScan server.
* ``processed``: the directory for the results.

Use ``--server`` to change the Tango device name of the FlyScan server (default: ``flyscan/core/server.1``).

The scripts need ``ewoksjob[redis]`` (or ``ewoksjob[sql]``) and PyTango. They do not need *ewokssoleildemo*.
The script sets ``convert:filename`` to the NeXus file of the DataMerger.
The script makes the output file names from the NeXus file name and the directory ``processed``.
It also saves the executed workflow with all its inputs in ``processed/<name>_workflow.json`` (``convert_destination``).
The other inputs are the same as in the previous section. For other detectors, counters, ROIs or axes, change the list ``inputs`` in the script.
The client host needs access to the Tango devices.
The worker must read the NeXus file and the configuration file, and write to ``processed``, at the same paths as the client.
For a client on a different host than the worker, see :doc:`worker`.

The scripts are not tested. They need the FlyScan Tango devices.

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. literalinclude:: ../../scripts/testbench_xrf_process_scan.py
            :language: python
            :caption: testbench_xrf_process_scan.py

    .. tab-item:: XRPD
        :sync: xrpd

        .. literalinclude:: ../../scripts/testbench_xrpd_process_scan.py
            :language: python
            :caption: testbench_xrpd_process_scan.py

The workflow processes the complete scan. It does not show the maps during the scan.
