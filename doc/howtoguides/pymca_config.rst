Make a PyMca configuration
==========================

The fit task needs a PyMca configuration file.
:download:`make_pymca_config.py <../../scripts/make_pymca_config.py>` makes an example configuration: the Ta L, Si K and Ar K lines.

.. code-block:: bash

    python make_pymca_config.py pymca_example.cfg

The result is :download:`pymca_example.cfg <../_generated/pymca_example.cfg>`.

The default beam energy is 12 keV. The default detector calibration is:

* ``zero``: energy of channel 0, 0 keV.
* ``gain``: 0.01 keV per channel.
* ``noise``: electronic noise, 0.1 keV.
* ``fano``: Fano factor, 0.114.

For another detector or energy, give the values. For example, for the XIA channels of the test bench at 13.5 keV:

.. code-block:: bash

    python make_pymca_config.py pymca_testbench.cfg --energy 13.5 --zero -0.0295 --gain 0.010036 --noise -0.0824 --fano 0.1121

To get the detector calibration, fit a sum spectrum with PyMca.
The fit task does not change the detector calibration.
For a different sample, change the elements in the script, or edit the configuration with PyMca.
The fit task uses the beam energy of the scan, not the energy in the configuration.
