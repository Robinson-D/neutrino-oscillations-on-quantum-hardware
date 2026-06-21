"""
braket_submission.py

Utilities for submitting neutrino oscillation ProgramSet
objects to Amazon Braket quantum backends.
"""

from braket.tracking import Tracker


# ---------------------------------------------------------------------------
# ProgramSet submission
# ---------------------------------------------------------------------------
def submit_program_set(
    device,
    program_set,
    shots_per_circuit: int,
):
    """
    Submit ProgramSet to Amazon Braket backend.

    This function handles backend submission, total shot
    calculation, and execution cost tracking.

    Parameters
    ----------
    device :
        Amazon Braket backend device.

    program_set :
        ProgramSet object containing parameterised circuit
        executions.

    shots_per_circuit : int
        Number of measurement shots assigned to each executable.

    Returns
    -------
    tuple

        task :
            Submitted AWS quantum task.

        cost :
            Estimated quantum execution cost.
    """

    # ---------------------------------------------------------
    # Compute total shots required
    #
    # Braket distributes shots across all executables inside
    # the ProgramSet.
    # ---------------------------------------------------------
    total_shots = shots_per_circuit * program_set.total_executables

    # ---------------------------------------------------------
    # Submit task and track execution cost
    # ---------------------------------------------------------
    with Tracker() as tracker:

        task = device.run(
            program_set,
            shots=total_shots,
        )

        cost = tracker.qpu_tasks_cost()

    return task, cost


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "submit_program_set",
]