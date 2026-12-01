Data access in workflows
========================

A workflow reads the scan data, processes it and saves the results.
There are two ways to organize the data access.

All at once
-----------

Each task processes all the scan points. The next task starts when the previous task has finished.

.. mermaid::

    flowchart LR
        read[Read all data] --> integrate[Azimuthal integration] --> rietveld[Rietveld refinement] --> save[Save results]

* The workflows of *ewokssoleildemo* work this way.
* The scan must be complete before the workflow starts.
* The results are available when all the scan points are processed.

In chunks of N scan points
--------------------------

The first task reads N scan points, sends them to the next tasks and loops back to itself to read the next N scan points.

.. mermaid::

    flowchart LR
        read[Read N scan points] --> integrate[Azimuthal integration] --> rietveld[Rietveld refinement] --> save[Save results]
        read -- next N scan points --> read

* The workflow can start while the scan is running.
* The results are available for each block of N scan points.
* Choose N to balance the delay of the first result and the overhead of each chunk.

Read HDF5 files during the scan
-------------------------------

HDF5 does not allow a reader to open a file that a writer has open, unless the writer supports this.
Two methods exist:

#. **SWMR** (single writer, multiple readers): the writer switches to SWMR mode for specific periods.
   The readers can open the file only in these periods.
   Outside these periods, the file is locked and the readers fail to open it.
   In these periods, the writer can only append to existing datasets.
   It cannot create groups, datasets or attributes.
   The reader must synchronize with the writer. This is not feasible in practice, so *ewokssoleildemo* does not use it.
#. **Retry**: the reader opens the file without file locking.
   When a read fails, the reader opens the file again and retries.
   The task inputs ``retry_timeout`` and ``retry_period`` set how long and how often the task retries.

Data access at the ESRF
-----------------------

At the ESRF, the tasks read data with the *blissdata* library.
*blissdata* gives an API like *h5py*: the tasks read the data as if it is in an HDF5 file.
During the scan, the data can come from Redis instead of from the file.
