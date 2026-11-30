Ewoks 2: create and execute workflows
=====================================

An Ewoks workflow is a graph of nodes and links:

* A node executes a task.
* A link passes outputs of a node to inputs of the next node.

This tutorial makes a workflow with the tasks of :doc:`create_tasks`:

.. code-block:: text

    simulate → roi → norm

Run the commands in the directory of ``myfunctions.py`` or ``mytasks.py``.
Select the implementation of the tasks in the tabs.

Make the workflow
-----------------

In Python, a workflow is a dictionary:

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        .. code-block:: python

            nodes = [
                {"id": "simulate", "task_type": "method", "task_identifier": "myfunctions.simulate_spectrum"},
                {"id": "roi", "task_type": "method", "task_identifier": "myfunctions.sum_roi"},
                {"id": "norm", "task_type": "method", "task_identifier": "myfunctions.normalize"},
            ]
            links = [
                {
                    "source": "simulate",
                    "target": "roi",
                    "data_mapping": [{"source_output": "return_value", "target_input": "spectrum"}],
                },
                {
                    "source": "roi",
                    "target": "norm",
                    "data_mapping": [{"source_output": "return_value", "target_input": "value"}],
                },
            ]
            workflow = {"graph": {"id": "xrf_roi"}, "nodes": nodes, "links": links}

    .. tab-item:: Classes
        :sync: classes

        .. code-block:: python

            nodes = [
                {"id": "simulate", "task_type": "class", "task_identifier": "mytasks.SimulateSpectrum"},
                {"id": "roi", "task_type": "class", "task_identifier": "mytasks.SumRoi"},
                {"id": "norm", "task_type": "class", "task_identifier": "mytasks.Normalize"},
            ]
            links = [
                {
                    "source": "simulate",
                    "target": "roi",
                    "data_mapping": [{"source_output": "spectrum", "target_input": "spectrum"}],
                },
                {
                    "source": "roi",
                    "target": "norm",
                    "data_mapping": [{"source_output": "roi_sum", "target_input": "value"}],
                },
            ]
            workflow = {"graph": {"id": "xrf_roi"}, "nodes": nodes, "links": links}

* ``id``: the name of the node. It is unique in the workflow.
* ``task_identifier``: the task function or class, as for a Python import.
* ``task_type``: ``method`` for a task function, ``class`` for a task class.
* ``data_mapping``: each item sends the output ``source_output`` of the node ``source`` to the input ``target_input`` of the node ``target``.

Execute the workflow from Python
--------------------------------

Give the inputs that the links do not give:

.. code-block:: python

    from ewoks import execute_graph

    inputs = [
        {"id": "roi", "name": "start", "value": 450},
        {"id": "roi", "name": "stop", "value": 550},
        {"id": "norm", "name": "monitor", "value": 1000},
    ]
    result = execute_graph(workflow, inputs=inputs)
    print(result)

The result is the outputs of the last node:

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        .. code-block:: python

            {"return_value": 26.066268066310784}

    .. tab-item:: Classes
        :sync: classes

        .. code-block:: python

            {"normalized": 26.066268066310784}

Each item of ``inputs`` gives the value of the input ``name`` of the node ``id``.
``simulate`` has only optional inputs, so it does not need inputs.

Save the workflow
-----------------

Save the workflow in a JSON file:

.. code-block:: python

    from ewoks import convert_graph

    convert_graph(workflow, "xrf_roi.json")

The file also has the list of the installed Python packages (``requirements``). It records the environment of the workflow.

``convert_graph`` can also save the inputs in the file. In the file, they become the default inputs of the nodes:

.. code-block:: python

    convert_graph(workflow, "xrf_roi_inputs.json", inputs=inputs)

The node ``roi`` in ``xrf_roi_inputs.json`` has:

.. code-block:: json

    "default_inputs": [
        {"name": "start", "value": 450},
        {"name": "stop", "value": 550}
    ]

The inputs of ``execute_graph`` replace the default inputs.

Execute the workflow from the command line
------------------------------------------

.. code-block:: bash

    ewoks execute xrf_roi.json \
        -pn roi:start=450 \
        -pn roi:stop=550 \
        -pn norm:monitor=1000 \
        --outputs end --merge-outputs \
        -o convert_destination=$PWD/xrf_roi_executed.json

* ``-pn NODE:NAME=VALUE`` gives the value of the input ``NAME`` of the node ``NODE``.
* ``--outputs end --merge-outputs`` shows the outputs of the last node.
* ``-o convert_destination=...`` saves the executed workflow, with all its inputs and the installed Python packages.
  This file records how the results were made.

To give an optional input, for example a higher peak, add ``-pn simulate:peak_counts=2000``.

Before the execution, check the inputs: replace ``ewoks execute`` by ``ewoks show`` and remove ``--outputs end --merge-outputs`` and ``-o convert_destination=...``:

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        .. code-block:: text

            ╒══════════════╤═════════╤═══════════════════╤══════════╕
            │ Name         │   Value │ Task identifier   │ Id       │
            ╞══════════════╪═════════╪═══════════════════╪══════════╡
            │ nchannels    │    1024 │ simulate_spectrum │ simulate │
            ├──────────────┼─────────┼───────────────────┼──────────┤
            │ peak_channel │     500 │ simulate_spectrum │ simulate │
            ├──────────────┼─────────┼───────────────────┼──────────┤
            │ peak_counts  │    1000 │ simulate_spectrum │ simulate │
            ├──────────────┼─────────┼───────────────────┼──────────┤
            │ start        │     450 │ sum_roi           │ roi      │
            ├──────────────┼─────────┼───────────────────┼──────────┤
            │ stop         │     550 │ sum_roi           │ roi      │
            ├──────────────┼─────────┼───────────────────┼──────────┤
            │ monitor      │    1000 │ normalize         │ norm     │
            ╘══════════════╧═════════╧═══════════════════╧══════════╛

    .. tab-item:: Classes
        :sync: classes

        .. code-block:: text

            ╒══════════════╤═════════╤══════════════════════════════╤════════════╤═══════════════════╤══════════╕
            │ Name         │   Value │ Description                  │ Examples   │ Task identifier   │ Id       │
            ╞══════════════╪═════════╪══════════════════════════════╪════════════╪═══════════════════╪══════════╡
            │ nchannels    │    1024 │ Number of channels.          │            │ SimulateSpectrum  │ simulate │
            ├──────────────┼─────────┼──────────────────────────────┼────────────┼───────────────────┼──────────┤
            │ peak_channel │     500 │ Channel of the peak maximum. │            │ SimulateSpectrum  │ simulate │
            ├──────────────┼─────────┼──────────────────────────────┼────────────┼───────────────────┼──────────┤
            │ peak_counts  │    1000 │ Counts at the peak maximum.  │            │ SimulateSpectrum  │ simulate │
            ├──────────────┼─────────┼──────────────────────────────┼────────────┼───────────────────┼──────────┤
            │ start        │     450 │ First channel of the ROI.    │ • 450      │ SumRoi            │ roi      │
            ├──────────────┼─────────┼──────────────────────────────┼────────────┼───────────────────┼──────────┤
            │ stop         │     550 │ Channel after the ROI.       │ • 550      │ SumRoi            │ roi      │
            ├──────────────┼─────────┼──────────────────────────────┼────────────┼───────────────────┼──────────┤
            │ monitor      │    1000 │ Monitor value.               │ • 1000     │ Normalize         │ norm     │
            ╘══════════════╧═════════╧══════════════════════════════╧════════════╧═══════════════════╧══════════╛

``ewoks show`` does not show ``roi:spectrum`` and ``norm:value``, because the links give them.
The value of an optional input without a value is its default value.

The workflows of *ewokssoleildemo*
----------------------------------

The workflows of *ewokssoleildemo* are JSON files in the Python package ``ewokssoleildemo.workflows``.
``--workflow-module`` loads a workflow from this package by its name:

.. code-block:: bash

    ewoks show xrfmap_flyscan --workflow-module ewokssoleildemo.workflows

:doc:`process_file` executes these workflows. See also :doc:`../reference/workflows`.

The next tutorial makes the same workflow in a web browser: :doc:`ewoksweb`.
