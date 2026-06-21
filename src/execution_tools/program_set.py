"""
program_set.py

Utilities for constructing Amazon Braket ProgramSet objects
for batched execution of parameterised neutrino oscillation
circuits.

Background
----------
Neutrino oscillation simulations typically require repeated
execution of the same quantum circuit over many different
oscillation parameter values.

Each parameter set corresponds to a unique physical configuration,
for example:

    - Different propagation baselines (L)
    - Different neutrino energies (E)
    - Different CP violating phases
    - Different matter interaction strengths

Submitting each parameter configuration as an individual quantum
task would introduce unnecessary overhead.

Amazon Braket provides ProgramSet objects which allow multiple
parameter bindings to be bundled into a single quantum task.

This module provides helper functions for constructing these
ProgramSet objects automatically from simulation parameter arrays.
"""

import numpy as np
from braket.program_sets import ProgramSet, CircuitBinding

# ---------------------------------------------------------------------------
# ProgramSet builder
# ---------------------------------------------------------------------------
def create_program_set(
    circuit,
    parameter_values: np.ndarray,
) -> ProgramSet:
    """
    Construct an Amazon Braket ProgramSet for batched execution
    of parameterised neutrino oscillation circuits.

    Background
    ----------
    The neutrino oscillation simulation uses parameterised quantum
    circuits containing two free parameters:

        phi_1 -> phase evolution associated with Delta m^2_21

        phi_2 -> phase evolution associated with Delta m^2_31

    During parameter sweeps, these values vary depending on the
    physical simulation being performed.

    For example:

        Vacuum oscillations:
            - fixed energy
            - varying propagation baseline

        CP violation studies:
            - fixed baseline
            - varying neutrino energy
            - fixed delta_cp phase

        Matter interaction studies:
            - modified effective oscillation parameters
            - varying matter potential or propagation distance

    Rather than submitting one quantum task for every parameter pair,
    Amazon Braket ProgramSet allows all parameter configurations to
    be packaged into a single backend submission.

    Parameters
    ----------
    circuit :
        Parameterised Amazon Braket circuit containing the free
        parameters:

            phi_1
            phi_2

    parameter_values : np.ndarray

        Array containing parameter values for each executable.

        Expected shape:

            (N, 2)

        where:

            column 0 -> phi_1 values
            column 1 -> phi_2 values

        Example:

            [[phi_1_0, phi_2_0],
             [phi_1_1, phi_2_1],
             [phi_1_2, phi_2_2]]

    Returns
    -------
    ProgramSet

        Amazon Braket ProgramSet object containing all parameter
        bindings required for batched backend execution.

    Raises
    ------
    ValueError

        Raised if parameter_values does not have shape (N,2).

    Notes
    -----
    The parameter names used here must exactly match the names
    assigned when defining FreeParameter objects inside the circuit
    construction code.

    Current convention:

        phi_1
        phi_2

    If these names change in the simulation package, they must
    also be updated here.
    """

    # ---------------------------------------------------------
    # Validate parameter array shape
    #
    # Each executable requires exactly two parameters:
    #
    #     phi_1
    #     phi_2
    #
    # Therefore parameter_values must have shape:
    #
    #     (N,2)
    #
    # where N is the total number of circuit executions.
    # ---------------------------------------------------------
    if parameter_values.ndim != 2 or parameter_values.shape[1] != 2:
        raise ValueError(
            "parameter_values must have shape (N,2), "
            "where columns correspond to phi_1 and phi_2."
        )

    # ---------------------------------------------------------
    # Construct circuit binding object
    #
    # Braket uses CircuitBinding objects to associate arrays of
    # parameter values with a parameterised circuit.
    #
    # Each array element corresponds to one executable inside the
    # final ProgramSet.
    # ---------------------------------------------------------
    binding = CircuitBinding(
        circuit=circuit,
        input_sets={
            "phi_1": parameter_values[:, 0],
            "phi_2": parameter_values[:, 1],
        },
    )

    # ---------------------------------------------------------
    # Package binding into ProgramSet
    #
    # ProgramSet allows all parameter combinations to be submitted
    # together as a single backend task.
    # ---------------------------------------------------------
    program_set = ProgramSet([binding])

    return program_set


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "create_program_set",
]