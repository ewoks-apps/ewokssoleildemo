FlyScan data
============

The DataMerger, a SOLEIL Tango device, writes all scan data in the ``NXdata`` group ``scan_data``.
Each dataset has the shape of the scan: (lines, points per line) for a map, (points,) for a 1D scan.
The XRF spectra have one more dimension, for example (lines, points per line, channels).
The detector images have two more dimensions, for example (points, rows, columns).

The ewoksfluo and ewoksxrpd tasks read Bliss scans. A Bliss scan has one point for each scan point.
The task ``FlyscanToBliss`` writes a Bliss scan that refers to the NeXus file.
The datasets are HDF5 virtual datasets. The spectra and images are not copied.
Do not move the NeXus file after the processing.

.. list-table::
    :header-rows: 1

    * - NeXus dataset in ``scan_data``
      - Bliss dataset in ``instrument``
    * - ``xmap1channel00``
      - ``xmap1_det00/data``
    * - ``xmap1realtime00``
      - ``xmap1_det00/elapsed_time``
    * - ``xmap1icr00``
      - ``xmap1_det00/trigger_count_rate``
    * - ``xmap1ocr00``
      - ``xmap1_det00/event_count_rate``
    * - ``xmap1livetime00``
      - ``xmap1_det00/trigger_live_time``
    * - ``samx_dataset``
      - ``samx/value``
    * - ``i0``
      - ``i0/data``
    * - ``merlin_image``
      - ``merlin_image/data``

The task also writes:

* ``instrument/positioners_start``: the first position of each axis, and the energy of the monochromator.
* ``measurement``: links to all datasets. The regrid task reads the positions of the map axes here.
  A dataset without the suffix ``_dataset``, for example ``adc1``, can also be a map axis.
* ``start_time`` and ``end_time``: copies of the NeXus datasets. The ewoksxrpd tasks wait for ``end_time``.
