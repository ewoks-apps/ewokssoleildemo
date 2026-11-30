Scenario 4: select the next scan area
=====================================

The workflows ``xrfmap_flyscan_select_area`` and ``xrpdmap_flyscan_select_area`` are the workflows of :doc:`process_file` with the task ``SelectArea`` at the end.
It selects the area and the pixel size of the next scan from a map: an element map (XRF) or an ROI map (XRPD).

Run the commands in an empty directory. They write the NeXus file and the configuration file in this directory.
The workflow writes the results in ``processed/``.

Make the example data
---------------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        Download :download:`make_pymca_config.py <../../scripts/make_pymca_config.py>` and :download:`make_xrf_flyscan_data.py <../../scripts/make_xrf_flyscan_data.py>`, then:

        .. code-block:: bash

            python make_pymca_config.py pymca_example.cfg
            python make_xrf_flyscan_data.py pymca_example.cfg datafile_0001.nxs

    .. tab-item:: XRPD
        :sync: xrpd

        Download :download:`make_pyfai_config.py <../../scripts/make_pyfai_config.py>` and :download:`make_xrpd_flyscan_data.py <../../scripts/make_xrpd_flyscan_data.py>`, then:

        .. code-block:: bash

            python make_pyfai_config.py pyfai_example.json
            python make_xrpd_flyscan_data.py pyfai_example.json datafile_0002.nxs

The data are the data of :doc:`process_file`.

Select an area
--------------

Use the command of :doc:`process_file` with the new workflow name and one more input:

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. code-block:: bash

            ewoks execute xrfmap_flyscan_select_area --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=$PWD/datafile_0001.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0001_bliss.h5 \
                -pn 'sum:detector_names=["xmap1_det00","xmap1_det01"]' \
                -pn 'sum:detector_normalization_template=0.1*<instrument/{}/trigger_count_rate>/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)' \
                -pn sum:output_root_uri=$PWD/processed/datafile_0001_xrf.h5::/1.1 \
                -pn fit:config=$PWD/pymca_example.cfg \
                -pn fit:energy_name=energy \
                -pn norm:counter_name=i0 \
                -pn 'regrid:positioners=["samx","samz"]' \
                -pn select:signal=Ta_L \
                --outputs end --merge-outputs

        ``select:signal`` is the map for the selection. ``Ta_L`` is a fit result: the L lines of Ta.
        ``--outputs end --merge-outputs`` shows the outputs of the last node:

        .. code-block:: python

            {"pixel_size": 0.0633, "sample_area": [3.03, 4.48, 1.14, 0.95]}

    .. tab-item:: XRPD
        :sync: xrpd

        .. code-block:: bash

            ewoks execute xrpdmap_flyscan_select_area --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=$PWD/datafile_0002.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0002_bliss.h5 \
                -pn config:filename=$PWD/pyfai_example.json \
                -pn integrate:detector_name=merlin_image \
                -pn integrate:output_filename=$PWD/processed/datafile_0002_xrpd.h5 \
                -pn 'roi:rois={"Ta_110":[24.5,26.5],"Si_111":[18,20]}' \
                -pn 'regrid:positioners=["samx","samz"]' \
                -pn select:signal=Ta_110 \
                --outputs end --merge-outputs

        ``select:signal`` is the map for the selection. ``Ta_110`` is an ROI: the 110 line of Ta.
        ``--outputs end --merge-outputs`` shows the outputs of the last node:

        .. code-block:: python

            {"pixel_size": 0.0633, "sample_area": [3.03, 4.48, 1.14, 1.09]}

To check the inputs first, replace ``ewoks execute`` by ``ewoks show``, and remove ``--outputs end --merge-outputs``.

* ``sample_area``: start of the fast axis, start of the slow axis, width and height of the new area.
* ``pixel_size``: the new pixel size.

The units are the units of the positioners. ``samx`` is the fast axis.

From Python, ``execute_graph`` returns the result:

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. code-block:: python

            import os

            from ewoks import execute_graph

            processed = os.path.abspath("processed")
            inputs = [
                {"id": "convert", "name": "filename", "value": os.path.abspath("datafile_0001.nxs")},
                {"id": "convert", "name": "output_filename", "value": f"{processed}/datafile_0001_bliss.h5"},
                {"id": "sum", "name": "detector_names", "value": ["xmap1_det00", "xmap1_det01"]},
                {
                    "id": "sum",
                    "name": "detector_normalization_template",
                    "value": "0.1*<instrument/{}/trigger_count_rate>"
                    "/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)",
                },
                {"id": "sum", "name": "output_root_uri", "value": f"{processed}/datafile_0001_xrf.h5::/1.1"},
                {"id": "fit", "name": "config", "value": os.path.abspath("pymca_example.cfg")},
                {"id": "fit", "name": "energy_name", "value": "energy"},
                {"id": "norm", "name": "counter_name", "value": "i0"},
                {"id": "regrid", "name": "positioners", "value": ["samx", "samz"]},
                {"id": "select", "name": "signal", "value": "Ta_L"},
            ]
            result = execute_graph(
                "xrfmap_flyscan_select_area",
                inputs=inputs,
                load_options={"root_module": "ewokssoleildemo.workflows"},
            )

    .. tab-item:: XRPD
        :sync: xrpd

        .. code-block:: python

            import os

            from ewoks import execute_graph

            processed = os.path.abspath("processed")
            inputs = [
                {"id": "convert", "name": "filename", "value": os.path.abspath("datafile_0002.nxs")},
                {"id": "convert", "name": "output_filename", "value": f"{processed}/datafile_0002_bliss.h5"},
                {"id": "config", "name": "filename", "value": os.path.abspath("pyfai_example.json")},
                {"id": "integrate", "name": "detector_name", "value": "merlin_image"},
                {"id": "integrate", "name": "output_filename", "value": f"{processed}/datafile_0002_xrpd.h5"},
                {"id": "roi", "name": "rois", "value": {"Ta_110": [24.5, 26.5], "Si_111": [18, 20]}},
                {"id": "regrid", "name": "positioners", "value": ["samx", "samz"]},
                {"id": "select", "name": "signal", "value": "Ta_110"},
            ]
            result = execute_graph(
                "xrpdmap_flyscan_select_area",
                inputs=inputs,
                load_options={"root_module": "ewokssoleildemo.workflows"},
            )

Select an area on a worker
--------------------------

Start a worker. See :doc:`../howtoguides/worker`. Then submit the workflow:

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. code-block:: bash

            export EWOKS_CONFIG_URI=/path/to/config_redis.py

            ewoksjob submit xrfmap_flyscan_select_area --workflow-module ewokssoleildemo.workflows --load-remote \
                -pn convert:filename=$PWD/datafile_0001.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0001_bliss.h5 \
                -pn 'sum:detector_names=["xmap1_det00","xmap1_det01"]' \
                -pn 'sum:detector_normalization_template=0.1*<instrument/{}/trigger_count_rate>/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)' \
                -pn sum:output_root_uri=$PWD/processed/datafile_0001_xrf.h5::/1.1 \
                -pn fit:config=$PWD/pymca_example.cfg \
                -pn fit:energy_name=energy \
                -pn norm:counter_name=i0 \
                -pn 'regrid:positioners=["samx","samz"]' \
                -pn select:signal=Ta_L \
                --outputs end --merge-outputs --wait 600

    .. tab-item:: XRPD
        :sync: xrpd

        .. code-block:: bash

            export EWOKS_CONFIG_URI=/path/to/config_redis.py

            ewoksjob submit xrpdmap_flyscan_select_area --workflow-module ewokssoleildemo.workflows --load-remote \
                -pn convert:filename=$PWD/datafile_0002.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0002_bliss.h5 \
                -pn config:filename=$PWD/pyfai_example.json \
                -pn integrate:detector_name=merlin_image \
                -pn integrate:output_filename=$PWD/processed/datafile_0002_xrpd.h5 \
                -pn 'roi:rois={"Ta_110":[24.5,26.5],"Si_111":[18,20]}' \
                -pn 'regrid:positioners=["samx","samz"]' \
                -pn select:signal=Ta_110 \
                --outputs end --merge-outputs --wait 600

To check the inputs first, replace ``ewoksjob submit`` by ``ewoks show``, and remove ``--load-remote``, ``--outputs end --merge-outputs`` and ``--wait 600``.
``ewoks show`` needs *ewokssoleildemo*.

From Python, ``future.result()`` returns the result. Use the list ``inputs`` of the section "Select an area":

.. code-block:: python

    from ewoksjob.client import submit

    future = submit(
        args=("xrfmap_flyscan_select_area",),  # or "xrpdmap_flyscan_select_area"
        kwargs={
            "inputs": inputs,
            "load_options": {"root_module": "ewokssoleildemo.workflows"},
        },
    )
    result = future.result()

Set ``EWOKS_CONFIG_URI`` before you start Python.

How ``SelectArea`` selects the area
-----------------------------------

1. It selects the points of the map above the 90th percentile.
2. It removes the regions that are less than approximately 5 points wide.
3. It finds the largest region of the remaining points.
4. The new area is the bounding box of this region.
   The fast axis is the positioner that moves between consecutive scan points.
5. The new pixel size is the scan step of the fast axis divided by 2.

To change the percentile or the divisor of the pixel size, add inputs for the node ``select``,
for example ``-pn select:percentile=95 -pn select:zoom=4``.

Repeat on the test bench
------------------------

The test bench script repeats these steps:

1. It starts a FlyScan scan.
2. It submits the workflow ``xrfmap_flyscan_select_area`` or ``xrpdmap_flyscan_select_area`` to an ewoksjob worker and waits for the result.
3. It writes ``sample_area`` and ``pixel_size_in_um`` in the easy-config parameters of the FlyScan configuration.

Start a worker. See :doc:`../howtoguides/worker`. Then start the scans:

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        Download :download:`testbench_xrf_select_area.py <../../scripts/testbench_xrf_select_area.py>`, then:

        .. code-block:: bash

            EWOKS_CONFIG_URI=/path/to/config_redis.py \
                python testbench_xrf_select_area.py my_flyscan_config pymca_testbench.cfg processed --nscans 3

        * ``pymca_testbench.cfg``: the PyMca configuration of :doc:`testbench_scan`.
        * The workflow inputs are the XRF inputs of :doc:`testbench_scan`, with ``select:signal=Ta_L``.

    .. tab-item:: XRPD
        :sync: xrpd

        Download :download:`testbench_xrpd_select_area.py <../../scripts/testbench_xrpd_select_area.py>`, then:

        .. code-block:: bash

            EWOKS_CONFIG_URI=/path/to/config_redis.py \
                python testbench_xrpd_select_area.py my_flyscan_config pyfai_testbench.json processed --nscans 3

        * ``pyfai_testbench.json``: the pyFAI configuration of :doc:`testbench_scan`.
        * The workflow inputs are the XRPD inputs of :doc:`testbench_scan`, with ``select:signal=roi1``.

* ``my_flyscan_config``: the name of a FlyScan configuration on the FlyScan server. It is not a file. The script changes this configuration before each scan.
* ``processed``: the directory for the results.

Use ``--server`` to change the Tango device name of the FlyScan server.

The scripts assume that the positions are in µm. The easy-config has the start of the area in mm, thus the scripts divide the start by 1000.
The scripts write the width, the height and the pixel size in µm, without a change.

The scripts need ``ewoksjob[redis]`` (or ``ewoksjob[sql]``) and the SOLEIL ``fs`` library. They do not need *ewokssoleildemo*.
The scripts are not tested. They need the FlyScan Tango devices and the ``fs`` library.

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. literalinclude:: ../../scripts/testbench_xrf_select_area.py
            :language: python
            :caption: testbench_xrf_select_area.py

    .. tab-item:: XRPD
        :sync: xrpd

        .. literalinclude:: ../../scripts/testbench_xrpd_select_area.py
            :language: python
            :caption: testbench_xrpd_select_area.py
