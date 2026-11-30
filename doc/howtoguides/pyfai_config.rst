Make a pyFAI configuration
==========================

The integration task needs a pyFAI configuration file (JSON).
:download:`make_pyfai_config.py <../../scripts/make_pyfai_config.py>` makes an example configuration. The script needs pyFAI.

.. code-block:: bash

    python make_pyfai_config.py pyfai_example.json

The result is :download:`pyfai_example.json <../_generated/pyfai_example.json>`:

* Detector: 128 x 128 pixels of 400 µm. This is the detector of the simulated XRPD data.
* Geometry: the direct beam is at the center of the detector, at 0.05 m from the sample, without tilt.
* Energy: 12 keV.
* Integration: 500 points in 2θ (degrees).

For another detector, give the image shape and the pixel size (m). For example, for the simulated detector of the test bench (1024 x 1024 pixels of 55 µm):

.. code-block:: bash

    python make_pyfai_config.py pyfai_testbench.json --shape 1024 1024 --pixel-size 55e-6

To change the distance or the energy, add ``--distance <m>`` or ``--energy <keV>``.

The example geometry is not calibrated. To get a calibrated geometry, calibrate with ``pyFAI-calib2``.
Then load the PONI file in ``pyFAI-integrate`` and save the configuration as a JSON file.

The ROIs of the workflow use the radial unit of the configuration (``unit``).
