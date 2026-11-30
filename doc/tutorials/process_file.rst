Scenario 1: process a FlyScan file
==================================

This tutorial makes a FlyScan NeXus file with simulated data of a Ta Siemens star on Si, and processes it.
Select the technique in the tabs:

* XRF: the workflow ``xrfmap_flyscan`` fits the XRF spectra and makes element maps.
* XRPD: the workflow ``xrpdmap_flyscan`` integrates the diffraction images, sums regions of interest (ROIs) of the patterns and makes ROI maps.

Install *ewokssoleildemo* first. See :doc:`../howtoguides/installation`.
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

        * ``pymca_example.cfg``: the PyMca configuration for the XRF fit. See :doc:`../howtoguides/pymca_config`.
        * ``datafile_0001.nxs``: a FlyScan NeXus file with 2 XIA channels, the counter ``i0`` and the axes ``samx`` and ``samz``.
          The real time of each point is 100 ms. See :doc:`../explanations/flyscan_data`.

    .. tab-item:: XRPD
        :sync: xrpd

        Download :download:`make_pyfai_config.py <../../scripts/make_pyfai_config.py>` and :download:`make_xrpd_flyscan_data.py <../../scripts/make_xrpd_flyscan_data.py>`, then:

        .. code-block:: bash

            python make_pyfai_config.py pyfai_example.json
            python make_xrpd_flyscan_data.py pyfai_example.json datafile_0002.nxs

        * ``pyfai_example.json``: the pyFAI configuration for the integration. See :doc:`../howtoguides/pyfai_config`.
        * ``datafile_0002.nxs``: a FlyScan NeXus file with the detector images ``merlin_image``, the counter ``i0`` and the axes ``samx`` and ``samz``.
          The images have the diffraction rings of Ta and Si. See :doc:`../explanations/flyscan_data`.

Execute the workflow from the command line
------------------------------------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. code-block:: bash

            ewoks execute xrfmap_flyscan --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=$PWD/datafile_0001.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0001_bliss.h5 \
                -pn 'sum:detector_names=["xmap1_det00","xmap1_det01"]' \
                -pn 'sum:detector_normalization_template=0.1*<instrument/{}/trigger_count_rate>/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)' \
                -pn sum:output_root_uri=$PWD/processed/datafile_0001_xrf.h5::/1.1 \
                -pn fit:config=$PWD/pymca_example.cfg \
                -pn fit:energy_name=energy \
                -pn norm:counter_name=i0 \
                -pn 'regrid:positioners=["samx","samz"]'

        The workflow writes these files in ``processed/``:

        * ``datafile_0001_bliss.h5``: the NeXus file as a Bliss scan. See :doc:`../explanations/flyscan_data`.
        * ``datafile_0001_xrf.h5``: the XRF results.

    .. tab-item:: XRPD
        :sync: xrpd

        .. code-block:: bash

            ewoks execute xrpdmap_flyscan --workflow-module ewokssoleildemo.workflows \
                -pn convert:filename=$PWD/datafile_0002.nxs \
                -pn convert:output_filename=$PWD/processed/datafile_0002_bliss.h5 \
                -pn config:filename=$PWD/pyfai_example.json \
                -pn integrate:detector_name=merlin_image \
                -pn integrate:output_filename=$PWD/processed/datafile_0002_xrpd.h5 \
                -pn 'roi:rois={"Ta_110":[24.5,26.5],"Si_111":[18,20]}' \
                -pn 'regrid:positioners=["samx","samz"]'

        The workflow writes these files in ``processed/``:

        * ``datafile_0002_bliss.h5``: the NeXus file as a Bliss scan. See :doc:`../explanations/flyscan_data`.
        * ``datafile_0002_xrpd.h5``: the integrated patterns, the ROI sums and the ROI maps.

* ``--workflow-module`` gives the Python package of the workflow.
* ``-pn NODE:NAME=VALUE`` gives the value of the input ``NAME`` of the node ``NODE``.
* All file names must be absolute.

Before the execution, check the inputs: replace ``ewoks execute`` by ``ewoks show`` with the same options.
``ewoks show`` shows all inputs of all nodes, with their values and descriptions.

To also save the workflow with all its inputs, add ``-o convert_destination=$PWD/processed/workflow.json`` to ``ewoks execute``.
Do not give this option to ``ewoks show``.

Execute the workflow from Python
--------------------------------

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
            ]
            execute_graph(
                "xrfmap_flyscan",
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
            ]
            execute_graph(
                "xrpdmap_flyscan",
                inputs=inputs,
                load_options={"root_module": "ewokssoleildemo.workflows"},
            )

To also save the workflow with all its inputs, add the argument ``convert_destination=f"{processed}/workflow.json"`` to ``execute_graph``.

Show the maps
-------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. code-block:: bash

            silx view processed/datafile_0001_xrf.h5

        Open ``/1.1/regrid/results/parameters`` and select ``Ta_L``.
        The map shows the Siemens star.

    .. tab-item:: XRPD
        :sync: xrpd

        .. code-block:: bash

            silx view processed/datafile_0002_xrpd.h5

        Open ``/1.1/regrid/results/parameters`` and select ``Ta_110``.
        The map shows the Siemens star.
        The integrated patterns are in ``/1.1/merlin_image_integrate/integrated``.

Workflow inputs
---------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        .. list-table::
            :header-rows: 1

            * - Node:input
              - Value for ``datafile_0001.nxs``
              - Description
            * - ``convert:filename``
              - ``datafile_0001.nxs``
              - FlyScan NeXus file.
            * - ``convert:output_filename``
              - ``processed/datafile_0001_bliss.h5``
              - New Bliss scan that refers to the NeXus file.
            * - ``sum:detector_names``
              - ``["xmap1_det00", "xmap1_det01"]``
              - XRF detectors to sum. The detector of the NeXus dataset ``xmap1channel00`` is ``xmap1_det00``.
            * - ``sum:detector_normalization_template``
              - ``0.1*<...>``
              - Dead time correction to 100 ms of live time. ``{}`` is the detector name.
                See :doc:`../explanations/deadtime`.
            * - ``sum:output_root_uri``
              - ``processed/datafile_0001_xrf.h5::/1.1``
              - HDF5 group for the XRF results.
            * - ``fit:config``
              - ``pymca_example.cfg``
              - PyMca configuration.
            * - ``fit:energy_name``
              - ``energy``
              - Beam energy. ``convert`` saves the monochromator energy as ``energy``. Do not change.
            * - ``norm:counter_name``
              - ``i0``
              - Normalization counter (I0).
            * - ``regrid:positioners``
              - ``["samx", "samz"]``
              - Axes of the map. The positioner of the NeXus dataset ``samx_dataset`` is ``samx``.

    .. tab-item:: XRPD
        :sync: xrpd

        .. list-table::
            :header-rows: 1

            * - Node:input
              - Value for ``datafile_0002.nxs``
              - Description
            * - ``convert:filename``
              - ``datafile_0002.nxs``
              - FlyScan NeXus file.
            * - ``convert:output_filename``
              - ``processed/datafile_0002_bliss.h5``
              - New Bliss scan that refers to the NeXus file.
            * - ``config:filename``
              - ``pyfai_example.json``
              - pyFAI configuration: detector, geometry, energy and integration parameters.
            * - ``integrate:detector_name``
              - ``merlin_image``
              - Detector to integrate: the name of the image dataset in ``scan_data`` of the NeXus file.
            * - ``integrate:output_filename``
              - ``processed/datafile_0002_xrpd.h5``
              - HDF5 file for the patterns, the ROI sums and the maps.
            * - ``roi:rois``
              - ``{"Ta_110": [24.5, 26.5], ...}``
              - Radial range of each ROI, in the radial unit of the integration.
                The unit of ``pyfai_example.json`` is 2θ in degrees.
            * - ``regrid:positioners``
              - ``["samx", "samz"]``
              - Axes of the map. The positioner of the NeXus dataset ``samx_dataset`` is ``samx``.

The inputs of all tasks are in :doc:`../reference/tasks`.

Process a FlyScan file of a beamline
------------------------------------

.. tab-set::
    :sync-group: technique

    .. tab-item:: XRF
        :sync: xrf

        Make a PyMca configuration with the energy and the detector calibration of the beamline, for example:

        .. code-block:: bash

            python make_pymca_config.py pymca_testbench.cfg --energy 13.5 --zero -0.0295 --gain 0.010036 --noise -0.0824 --fano 0.1121

        See :doc:`../howtoguides/pymca_config`.

        Then change the inputs of the workflow: the file names, the detectors, the counter and the axes.
        In ``sum:detector_normalization_template``, replace ``0.1`` by the real time of one point, in seconds.

    .. tab-item:: XRPD
        :sync: xrpd

        Make a pyFAI configuration for the detector, for example:

        .. code-block:: bash

            python make_pyfai_config.py pyfai_testbench.json --shape 1024 1024 --pixel-size 55e-6

        Then change the inputs of the workflow: the file names, the detector, the ROIs and the axes.
        See :doc:`testbench_scan`.
