Ewoks 3: create and execute workflows in ewoksweb
=================================================

`ewoksweb <https://ewoksweb.readthedocs.io>`_ is a web application to make, save and execute Ewoks workflows.
This tutorial makes the workflow of :doc:`create_workflows` in ewoksweb.
Then it executes a workflow of *ewokssoleildemo*.

Start ewoksweb
--------------

Install ewoksweb in the Python environment of *ewokssoleildemo*:

.. code-block:: bash

    pip install ewoksweb

Start ewoksweb in the directory of ``myfunctions.py`` or ``mytasks.py``:

.. code-block:: bash

    ewoksweb

Open http://localhost:8000 in a web browser.

* ewoksweb saves the tasks and the workflows in the directories ``tasks/`` and ``workflows/`` of the current directory.
  To use a different directory, add ``--dir /path/to/directory``.
* To use a different port, add ``--port 6660``.
* When it starts, ewoksweb finds the tasks of the installed Python projects, for example the tasks of *ewokssoleildemo*.

Discover the tasks
------------------

ewoksweb does not know the tasks of :doc:`create_tasks`. Select the implementation of the tasks in the tabs.

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        1. In the task list at the left, click **Discover tasks**.
        2. In **Module name**, type ``myfunctions``. This is the Python module name, not the file name.
        3. Click **Discover**. The dialog stays open. Click **Cancel** to close it.

        The task list shows the category ``myfunctions`` with the tasks ``simulate_spectrum``, ``sum_roi`` and ``normalize``.

    .. tab-item:: Classes
        :sync: classes

        1. In the task list at the left, click **Discover tasks**.
        2. In **Module name**, type ``mytasks``. This is the Python module name, not the file name.
        3. Click **Discover**. The dialog stays open. Click **Cancel** to close it.

        The task list shows the category ``mytasks`` with the tasks ``SimulateSpectrum``, ``SumRoi`` and ``Normalize``.

Make the workflow
-----------------

.. tab-set::
    :sync-group: implementation

    .. tab-item:: Functions
        :sync: functions

        1. Open the category ``myfunctions``. Drag the tasks ``simulate_spectrum``, ``sum_roi`` and ``normalize`` to the canvas.
           To move a node, drag it.
        2. Click a node. In the sidebar at the right, change **Label** to ``simulate``, ``roi`` or ``norm``.
           The label is not the node ``id``: ewoksweb makes the ``id``.
        3. Drag from the handle at the right of ``simulate`` to the handle at the left of ``roi``. This makes a link.
        4. Click the link. In **Data Mapping**, click **Add**. Select the source output ``return_value`` and the target input ``spectrum``.
           A ``*`` marks a required input.
        5. Link ``roi`` to ``norm``. Map the output ``return_value`` to the input ``value``.
        6. Click the node ``roi``. In **Default Inputs**, click **Add**.
           Select the name ``start`` and the type ``number``. Enter the value ``450``.
           Add the input ``stop`` with the value ``550``.
        7. Click the node ``norm``. Add the default input ``monitor`` with the value ``1000``.

    .. tab-item:: Classes
        :sync: classes

        1. Open the category ``mytasks``. Drag the tasks ``SimulateSpectrum``, ``SumRoi`` and ``Normalize`` to the canvas.
           To move a node, drag it.
        2. Click a node. In the sidebar at the right, change **Label** to ``simulate``, ``roi`` or ``norm``.
           The label is not the node ``id``: ewoksweb makes the ``id``.
        3. Drag from the handle at the right of ``simulate`` to the handle at the left of ``roi``. This makes a link.
        4. Click the link. In **Data Mapping**, click **Add**. Select the source output ``spectrum`` and the target input ``spectrum``.
           A ``*`` marks a required input.
        5. Link ``roi`` to ``norm``. Map the output ``roi_sum`` to the input ``value``.
        6. Click the node ``roi``. In **Default Inputs**, click **Add**.
           Select the name ``start`` and the type ``number``. Enter the value ``450``.
           Add the input ``stop`` with the value ``550``.
        7. Click the node ``norm``. Add the default input ``monitor`` with the value ``1000``.

Save and execute the workflow
-----------------------------

1. Click the disk button at the right of the top bar (**Save to server**). In **Name**, type ``xrf_roi_web``. Click **Save workflow**.
2. Open the menu at the right of the top bar and click **Execute workflow**.
3. In the dialog **Execute a workflow**, **Workflow Inputs** can replace default inputs. This workflow does not need more inputs.
4. Click **Save & Execute**.

The page **Executed workflows** shows the status and the duration of each execution.
When the workflow fails, it shows the error. Click **Show full traceback** for the details.

The page does not show the outputs of the tasks.
To see the outputs, execute the saved workflow from the command line:

.. code-block:: bash

    ewoks execute workflows/xrf_roi_web.json --outputs end --merge-outputs

The output is ``{'return_value': 26.066268066310784}`` (functions) or ``{'normalized': 26.066268066310784}`` (classes).

To see an error, click **Edit**, remove the default input ``monitor`` and execute again.
**Save & Execute** also saves the workflow without ``monitor``.

Execute a workflow of *ewokssoleildemo*
---------------------------------------

The workflows of *ewokssoleildemo* need many inputs.
Save a workflow with its inputs in a JSON file, then open this file in ewoksweb.

Make the example data of :doc:`process_file`. Download :download:`make_pymca_config.py <../../scripts/make_pymca_config.py>` and :download:`make_xrf_flyscan_data.py <../../scripts/make_xrf_flyscan_data.py>`, then:

.. code-block:: bash

    python make_pymca_config.py pymca_example.cfg
    python make_xrf_flyscan_data.py pymca_example.cfg datafile_0001.nxs

Save the workflow ``xrfmap_flyscan`` with the inputs of :doc:`process_file`:

.. code-block:: bash

    ewoks convert xrfmap_flyscan --workflow-module ewokssoleildemo.workflows \
        $PWD/xrfmap_example.json \
        -pn convert:filename=$PWD/datafile_0001.nxs \
        -pn convert:output_filename=$PWD/processed/datafile_0001_bliss.h5 \
        -pn 'sum:detector_names=["xmap1_det00","xmap1_det01"]' \
        -pn 'sum:detector_normalization_template=0.1*<instrument/{}/trigger_count_rate>/(<instrument/{}/elapsed_time>*<instrument/{}/event_count_rate>)' \
        -pn sum:output_root_uri=$PWD/processed/datafile_0001_xrf.h5::/1.1 \
        -pn fit:config=$PWD/pymca_example.cfg \
        -pn fit:energy_name=energy \
        -pn norm:counter_name=i0 \
        -pn 'regrid:positioners=["samx","samz"]'

``ewoks convert`` writes the inputs as default inputs of the nodes.

In ewoksweb:

1. Open the menu at the right of the top bar and click **Open from disk**. Select ``xrfmap_example.json``.
2. Click the disk button at the right of the top bar (**Save to server**).
   In **Name**, replace the proposed name by ``xrfmap_example``. Click **Save workflow**.
   Save the workflow before the execution: **Save & Execute** does not execute a workflow from a file correctly.
3. Click a node to see its task and its default inputs.
4. Open the menu at the right of the top bar and click **Execute workflow**. Click **Save & Execute**.

When **Executed workflows** shows a success, show the element maps:

.. code-block:: bash

    silx view processed/datafile_0001_xrf.h5

Open ``/1.1/regrid/results/parameters`` and select ``Ta_L``.
