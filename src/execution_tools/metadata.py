"""
metadata.py

Utilities for constructing standardised metadata dictionaries
for neutrino oscillation experiments executed on Amazon Braket
quantum backends.
"""

from datetime import datetime
import qiskit
import braket._sdk as braket_sdk
import numpy as np

# ---------------------------------------------------------------------------
# Metadata builder
# ---------------------------------------------------------------------------
def create_metadata(
    mode: str,
    program_name: str,
    backend,
    num_qubits: int,
    shots: int,
    initial_flavour,
    delta_cp=None,
    matter_potential=None,
):
    """
    Construct metadata dictionary for experiment tracking.

    Parameters
    ----------
    mode : str
        Simulation mode.

            vacuum
            cp
            matter

    program_name : str
        Name of program

    backend :
        Amazon Braket backend device.

    num_qubits : int
        Number of qubits used in circuit execution.

    shots : int
        Number of shots per executable.

    initial_flavour :
        Initial neutrino flavour state.

    delta_cp : float, optional
        CP violating phase.

    matter_potential : float, optional
        Matter interaction potential.

    Returns
    -------
    dict
        Standardised metadata dictionary.
    """
    
    # ---------------------------------------------------------
    # Initialise metadata dictionary
    # ---------------------------------------------------------
    metadata = {}

    # ---------------------------------------------------------
    # Simulation metadata
    # ---------------------------------------------------------
    metadata["mode"] = mode
    metadata["initial_flavour"] = initial_flavour.name
    
    # ---------------------------------------------------------
    # Program metadata
    # ---------------------------------------------------------
    metadata["program_name"] = program_name

    # ---------------------------------------------------------
    # Backend metadata
    # ---------------------------------------------------------
    metadata["backend_name"] = backend.name
    metadata["backend_version"] = (
        backend.properties.service.braketSchemaHeader.version
    )
    metadata["backend_qubits"] = (
        backend.properties.paradigm.qubitCount
    )

    # ---------------------------------------------------------
    # Circuit metadata
    # ---------------------------------------------------------
    metadata["num_qubits"] = num_qubits
    metadata["num_experiments"] = num_qubits // 2
    metadata["shots"] = shots

    # ---------------------------------------------------------
    # Software versions
    # ---------------------------------------------------------
    metadata["qiskit_version"] = qiskit.__version__
    metadata["braket_version"] = braket_sdk.__version__

    # ---------------------------------------------------------
    # Date and time metadata
    # ---------------------------------------------------------
    now = datetime.now()

    metadata["date"] = now.strftime("%Y-%m-%d")
    metadata["time"] = now.strftime("%H:%M:%S")

    # ---------------------------------------------------------
    # Optional CP metadata
    # ---------------------------------------------------------
    if mode == "cp":
        metadata["delta_cp"] = delta_cp

    # ---------------------------------------------------------
    # Optional matter metadata
    # ---------------------------------------------------------
    if mode == "matter":
        metadata["matter_potential"] = matter_potential

    return metadata


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "create_metadata",
]