from braket.aws import AwsQuantumTask


def retrieve_programset_results(task_id):
    """
    Retrieve completed ProgramSet results from the
    Amazon Braket backend.

    This function reconnects to a previously submitted
    quantum task using its task identifier and returns
    the completed ProgramSet results.

    Background
    ----------
    When a ProgramSet is submitted to Amazon Braket,
    all parameterised circuit executions are grouped
    under a single task ID.

    Once execution has completed, this task ID can be
    used to recover all measurement results associated
    with every executable contained within the ProgramSet.

    Method
    ------
    The function:

    1. Reconnects to the submitted quantum task using
       the provided task identifier.

    2. Requests completed execution results from the
       backend.

    3. Returns all ProgramSet measurement results for
       downstream processing.

    Parameters
    ----------
    task_id : str
        Unique Amazon Braket task identifier returned
        during job submission.

    Returns
    -------
    ProgramSetQuantumTaskResult
        Completed quantum execution results containing
        measurement counts for all executables.
    """

    # ---------------------------------------------------------
    # Reconnect to previously submitted quantum task
    # ---------------------------------------------------------
    quantum_task = AwsQuantumTask(task_id)

    # ---------------------------------------------------------
    # Retrieve completed ProgramSet results
    # ---------------------------------------------------------
    results = quantum_task.result()

    return results


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "retrieve_programset_results",
]