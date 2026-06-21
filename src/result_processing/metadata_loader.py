import numpy as np
import pandas as pd
from pathlib import Path


def load_experiment_metadata(
    mode,
    backend_name,
    num_qubits,
    shots_per_circuit,
    base_csv_directory,
    delta_cp=None,
    matter_potential=None,
):
    """
    Load experiment metadata CSV generated during
    ProgramSet submission.

    This function reconstructs the metadata filename
    using the same naming convention used during
    experiment execution and loads the corresponding
    CSV file.

    Background
    ----------
    During job submission, a metadata CSV is written
    containing execution details for every executable
    contained within the ProgramSet.

    Each simulation mode stores metadata separately:

        vacuum mode
            Standard vacuum oscillation simulation.

        cp mode
            Oscillation simulation including CP phase.

        matter mode
            Oscillation simulation including matter
            interaction potential.

    This metadata is later required during result
    post-processing so that measured probabilities
    can be associated with the correct physical
    simulation parameters.

    Parameters
    ----------
    mode : str
        Simulation mode.

        Supported values:

            "vacuum"
            "cp"
            "matter"

    backend_name : str
        Name of backend used for execution.

    num_qubits : int
        Number of qubits used.

    shots_per_circuit : int
        Number of measurement shots per executable.

    base_csv_directory : str or Path
        Root CSV output directory.

    delta_cp : float, optional
        CP phase in radians.

        Required when mode = "cp".

    matter_potential : float, optional
        Matter interaction potential.

        Required when mode = "matter".

    Returns
    -------
    pandas.DataFrame
        Metadata dataframe describing all executables.
    """

    # ---------------------------------------------------------
    # Construct mode-specific metadata directory
    # ---------------------------------------------------------
    mode_directories = {

        "vacuum": "CSV_Vacuum_Metadata",
        "cp": "CSV_CP_Metadata",
        "matter": "CSV_Matter_Metadata",
    }

    metadata_directory = (

        Path(base_csv_directory)
        / backend_name
        / mode_directories[mode]
    )

    # ---------------------------------------------------------
    # Reconstruct filename using original naming convention
    # ---------------------------------------------------------
    if mode == "vacuum":

        file_stem = (
            f"Vacuum_"
            f"{num_qubits}Qubits_"
            f"{shots_per_circuit}Shots"
        )

    elif mode == "cp":

        cp_degrees = round(np.degrees(delta_cp), 1)

        file_stem = (
            f"CPViolation_"
            f"{cp_degrees}Degrees_"
            f"{num_qubits}Qubits_"
            f"{shots_per_circuit}Shots"
        )

    elif mode == "matter":

        file_stem = (
            f"withMatter_"
            f"V{matter_potential:.3e}_"
            f"{num_qubits}Qubits_"
            f"{shots_per_circuit}Shots"
        )

    # ---------------------------------------------------------
    # Construct full metadata CSV path
    # ---------------------------------------------------------
    metadata_file = (

        metadata_directory
        / f"jobmetadata_{file_stem}.csv"
    )

    # ---------------------------------------------------------
    # Load metadata CSV
    # ---------------------------------------------------------
    metadata_df = pd.read_csv(
        metadata_file
    )

    return metadata_df


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "load_experiment_metadata",
]