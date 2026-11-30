Ewoks 1: create tasks
=====================

An Ewoks task has named inputs and outputs.
A workflow executes tasks. It passes the outputs of a task to the inputs of the next tasks.

This tutorial makes three tasks for a simple spectrum analysis:

* simulate a spectrum: makes a spectrum with one peak on a flat background.
* sum an ROI: sums the counts in a region of interest (ROI) of the spectrum.
* normalize: divides a value by a monitor value.

The next tutorial puts these tasks in a workflow: :doc:`create_workflows`.

Install *ewokssoleildemo* first. See :doc:`../howtoguides/installation`.
Make an empty directory. Save the files of this tutorial in it. Start Python in this directory.

Write the tasks
---------------

A task is a Python function or a Python class. Select the implementation in the tabs.
Use a class when a task has more than one output. Use a class when a task must validate its inputs.

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        Save this file as ``myfunctions.py``, or download :download:`myfunctions.py <../../scripts/myfunctions.py>`:

        .. literalinclude:: ../../scripts/myfunctions.py
            :language: python
            :caption: myfunctions.py

        A task function:

        * is a normal Python function.
        * receives the inputs as keyword arguments.
          A parameter without a default value is a required input. A parameter with a default value is an optional input.
        * returns one output. Its name is ``return_value``.

    .. tab-item:: Classes
        :sync: classes

        Save this file as ``mytasks.py``, or download :download:`mytasks.py <../../scripts/mytasks.py>`:

        .. literalinclude:: ../../scripts/mytasks.py
            :language: python
            :caption: mytasks.py

        A task class:

        * derives from ``ewokscore.Task``.
        * has a `pydantic <https://docs.pydantic.dev>`_ model for its inputs (``input_model``) and for its outputs (``output_model``).
          The models give the type, the description and examples of each input and output.
          An input without a default value is a required input. An input with a default value is an optional input.
        * implements the method ``run``. ``run`` reads the inputs from ``self.inputs`` and sets the outputs in ``self.outputs``.

        Before ``run``, the task validates the inputs. For example, ``execute`` raises ``TaskExecutionError`` for ``"start": "a"``.
        ``ewoks show`` shows the descriptions and the examples of the inputs. See :doc:`create_workflows`.

        All tasks of *ewokssoleildemo* are classes with models. See :doc:`../reference/tasks`.
        For example, see the task ``SumRois`` in
        `ewokssoleildemo/tasks/roi.py <https://github.com/ewoks-apps/ewokssoleildemo/blob/main/src/ewokssoleildemo/tasks/roi.py>`_.

Execute a task
--------------

Execute the tasks one by one in Python:

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        .. code-block:: python

            from myfunctions import simulate_spectrum
            from myfunctions import sum_roi

            spectrum = simulate_spectrum(peak_channel=300)
            print(sum_roi(spectrum=spectrum, start=250, stop=350))

    .. tab-item:: Classes
        :sync: classes

        .. code-block:: python

            from mytasks import SimulateSpectrum
            from mytasks import SumRoi

            task = SimulateSpectrum(inputs={"peak_channel": 300})
            task.execute()
            spectrum = task.outputs.spectrum

            task = SumRoi(inputs={"spectrum": spectrum, "start": 250, "stop": 350})
            task.execute()
            print(task.outputs.roi_sum)

        * Give the inputs when you make the task. You cannot change them after.
        * When a required input is missing, ``SumRoi(...)`` raises ``TaskInputError``.

The output is ``26066.268066310782``.

Put the tasks in a Python project
---------------------------------

A workflow identifies a task by its full name, for example ``mytasks.SumRoi``.
Ewoks imports ``mytasks.py`` from the current directory.
In a Python project, put the tasks in a package, for example ``myproject.tasks``.
Then declare the task modules in ``pyproject.toml``:

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        .. code-block:: toml

            [project.entry-points."ewoks.tasks.method"]
            "myproject.tasks.*" = "myproject"

    .. tab-item:: Classes
        :sync: classes

        .. code-block:: toml

            [project.entry-points."ewoks.tasks.class"]
            "myproject.tasks.*" = "myproject"

* The key is a pattern of the module names with tasks.
* The value is the top-level Python package.

With this entry point, *ewoksweb* finds the tasks when it starts. See :doc:`ewoksweb`.
*ewokssoleildemo* has the entry point ``ewoks.tasks.class`` for ``ewokssoleildemo.tasks.*``.
