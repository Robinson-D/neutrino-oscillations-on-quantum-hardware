import csv
import numpy as np
from pathlib import Path

from .metadata_loader import load_experiment_metadata
from .result_retriever import retrieve_programset_results
from .csv_builder import build_probability_csv_header
from .executable_processor import process_single_executable
from .averages import append_average_probabilities


def process_experiment_results(
    mode,
    backend_name,
    num_qubits,
    shots_per_circuit,
    base_csv_directory,
    delta_cp=None,
    matter_potential=None,
):
    """
    Main post-processing pipeline for completed
    quantum simulation ProgramSet executions.

    This function performs the full result processing
    workflow for all supported neutrino oscillation
    simulation modes.

    Pipeline Overview
    -----------------

        1. Load experiment metadata generated during
           ProgramSet submission.

        2. Reconnect to completed Amazon Braket task.

        3. Process each executable independently.

        4. Convert measurement counts into flavour
           probabilities.

        5. Save processed probabilities to CSV.

        6. Compute ensemble averages across parallel
           neutrino experiments.

    Supported Modes
    ---------------

        vacuum
            Standard vacuum oscillation simulation.

        cp
            Oscillation simulation including CP phase.

        matter
            Oscillation simulation including matter
            interactions.

    Parameters
    ----------
    mode : str
        Simulation mode.

    backend_name : str
        Name of backend used for execution.

    num_qubits : int
        Number of qubits used.

    shots_per_circuit : int
        Number of shots per executable.

    base_csv_directory : str or Path
        Root CSV output directory.

    delta_cp : float, optional
        CP phase in radians.

    matter_potential : float, optional
        Matter interaction potential.

    Returns
    -------
    Path
        Path to processed probability CSV.
    """

    # ---------------------------------------------------------
    # Load metadata created during experiment submission
    # ---------------------------------------------------------
    metadata_df = load_experiment_metadata(
        mode=mode,
        backend_name=backend_name,
        num_qubits=num_qubits,
        shots_per_circuit=shots_per_circuit,
        base_csv_directory=base_csv_directory,
        delta_cp=delta_cp,
        matter_potential=matter_potential,
    )

    # ---------------------------------------------------------
    # Extract metadata required for result processing
    # ---------------------------------------------------------
    task_id = metadata_df[
        "Task_ID"
    ].iloc[0]

    n_experiments = int(
        metadata_df["Num_Experiments"].iloc[0]
    )

    initial_flavour = metadata_df[
        "Initial_Flavour"
    ].iloc[0]


    # ---------------------------------------------------------
    # Retrieve completed ProgramSet results
    # ---------------------------------------------------------
    results = retrieve_programset_results(
        task_id
    )

    # ---------------------------------------------------------
    # Create mode-specific output directory
    # ---------------------------------------------------------
    output_directories = {

        "vacuum": "CSV_Vacuum_Probabilities",
        "cp": "CSV_CP_Probabilities",
        "matter": "CSV_Matter_Probabilities",
    }

    output_directory = (

        Path(base_csv_directory)
        / backend_name
        / output_directories[mode]
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # ---------------------------------------------------------
    # Process each program returned within ProgramSet: 
    # ---------------------------------------------------------
    for program_idx, program_result in enumerate(results):

        program_metadata = metadata_df[
            metadata_df["Program_Index"] == program_idx
        ].reset_index(drop=True)

        program_name = program_metadata[
            "Program_Name"
        ].iloc[0]

        # ---------------------------------------------------------
        # Construct filename 
        # ---------------------------------------------------------
        if mode == "vacuum":
            filename = (
                output_directory
                / (
                    f"Probabilities_"
                    f"{program_name}_"
                    f"{num_qubits}Qubits_"
                    f"{shots_per_circuit}Shots.csv"
                )
            )
        elif mode == "cp":
            cp_degrees = round(
                np.degrees(delta_cp),
                1
            )
            filename = (
                output_directory
                / (
                    f"Probabilities_"
                    f"{program_name}_"
                    f"{cp_degrees}Degrees_"
                    f"{num_qubits}Qubits_"
                    f"{shots_per_circuit}Shots.csv"
                )
            )
        elif mode == "matter":
            filename = (
                output_directory
                / (
                    f"Probabilities_"
                    f"{program_name}_"
                    f"V{matter_potential}_"
                    f"{num_qubits}Qubits_"
                    f"{shots_per_circuit}Shots.csv"
                )
            )

    # ---------------------------------------------------------
    # Create output probability CSV
    # ---------------------------------------------------------
    with open(
        filename,
        "w",
        newline=""
    ) as csvfile:
        writer = csv.writer(
            csvfile
        )
        writer.writerow(
            build_probability_csv_header(
                n_experiments=n_experiments,
                mode=mode,
            )
        )
        # ---------------------------------------------------------
        # Process each executable independently
        # ---------------------------------------------------------
        for executable_idx, executable_result in enumerate(program_result):

            metadata_row = program_metadata[
                program_metadata["Executable_Index"]
                == executable_idx
            ].iloc[0]
            
            row = process_single_executable(
                counts=executable_result.counts,
                metadata_row=metadata_row,
                task_id=task_id,
                program_idx=program_idx,
                program_name=program_name,
                initial_flavour=initial_flavour,
                n_experiments=n_experiments,
                shots_per_circuit=shots_per_circuit,
                mode=mode,
            )
            writer.writerow(
                row
            )
    # ---------------------------------------------------------
    # Compute ensemble-average probabilities
    # ---------------------------------------------------------
    append_average_probabilities(
        filename=filename,
        n_experiments=n_experiments,
        )

    print(
            f"Saved: {filename}"
        )

    return filename


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "process_experiment_results",
]