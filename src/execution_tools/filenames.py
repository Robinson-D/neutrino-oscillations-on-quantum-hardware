"""
filenames.py

Utilities for generating standardised filenames used for
storing experiment metadata, job tracking CSV files, and
simulation output generated during neutrino oscillation
experiments.
"""

import numpy as np


# ---------------------------------------------------------------------------
# Filename builder
# ---------------------------------------------------------------------------
def create_file_stem(
    mode: str,
    num_qubits: int,
    shots: int,
    delta_cp=None,
    matter_potential=None
):
    """
    Construct standardised filename stem for experiment output.

    Parameters
    ----------
    mode : str
        Simulation mode.

            vacuum
            cp
            matter

    num_qubits : int
        Number of qubits used in the circuit.

    shots : int
        Number of measurement shots per executable.

    delta_cp : float, optional
        CP violating phase in radians.

    Returns
    -------
    str
        Standardised filename stem.
    """

    # ---------------------------------------------------------
    # Vacuum oscillation filename
    # ---------------------------------------------------------
    if mode == "vacuum":

        file_stem = (
            f"jobmetadata_"
            f"Vacuum_"
            f"{num_qubits}Qubits_"
            f"{shots}Shots"
        )

    # ---------------------------------------------------------
    # CP violation filename
    # ---------------------------------------------------------
    elif mode == "cp":

        cp_phase_deg = np.round(np.degrees(delta_cp))

        file_stem = (
            f"jobmetadata_"
            f"CPViolation_"
            f"{cp_phase_deg}Degrees_"
            f"{num_qubits}Qubits_"
            f"{shots}Shots"
        )

    # ---------------------------------------------------------
    # Matter interaction filename
    # ---------------------------------------------------------
    elif mode == "matter":

        file_stem = (
            f"jobmetadata_"
            f"withMatter_"
            f"V{matter_potential:.3e}_"
            f"{num_qubits}Qubits_"
            f"{shots}Shots"
        )

    # ---------------------------------------------------------
    # Invalid simulation mode
    # ---------------------------------------------------------
    else:
        raise ValueError(
            "mode must be one of: "
            "'vacuum', 'cp', or 'matter'."
        )

    return file_stem


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "create_file_stem",
]