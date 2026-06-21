import numpy as np

from .counts_processor import process_counts


def process_single_executable(
    counts,
    metadata_row,
    task_id,
    program_idx,
    program_name,
    initial_flavour,
    n_experiments,
    shots_per_circuit,
    mode,
):
    """
    Process a single executable result returned from a
    completed ProgramSet execution.

    This function converts raw quantum measurement counts
    into neutrino flavour probabilities and combines the
    processed observables with experiment metadata to
    generate one complete CSV row.

    Background
    ----------
    Each executable within a ProgramSet corresponds to one
    unique oscillation parameter configuration.

    For each executable we must:

        1. Process measurement counts.

        2. Convert counts into flavour probabilities.

        3. Remove redundant X-state measurements.

        4. Store execution metadata alongside all
           processed observables.

    Different simulation modes contain different metadata:

        vacuum mode
            Standard oscillation metadata only.

        cp mode
            Includes CP phase.

        matter mode
            Includes matter interaction potential.

    Parameters
    ----------
    counts : dict
        Raw measurement counts returned by backend.

    metadata_row : pandas.Series
        Metadata row corresponding to this executable.

    task_id : str
        Amazon Braket task identifier.

    program_idx : int
        Program index within ProgramSet.

    program_name : str
        Program name.

    initial_flavour : str
        Initial neutrino flavour.

    n_experiments : int
        Number of parallel neutrino experiments.

    shots_per_circuit : int
        Number of shots executed.

    mode : str
        Simulation mode.

        Supported values:

            "vacuum"
            "cp"
            "matter"

    Returns
    -------
    list
        Fully processed CSV row.
    """

    # ---------------------------------------------------------
    # Process raw measurement counts into probabilities
    # ---------------------------------------------------------
    processed_counts = process_counts(
        counts=counts,
        n_experiments=n_experiments,
        shots=shots_per_circuit,
    )

    # ---------------------------------------------------------
    # Base metadata stored for all simulation modes
    # ---------------------------------------------------------
    row_data = [

        task_id,
        program_idx,
        program_name,
        metadata_row["Executable_Index"],
        initial_flavour,
    ]

    # ---------------------------------------------------------
    # Append mode-specific metadata
    # ---------------------------------------------------------
    if mode == "cp":

        row_data.append(
            metadata_row["CP_Phase_Degrees"]
        )

    elif mode == "matter":

        row_data.append(
            metadata_row["Matter_Potential"]
        )

    # ---------------------------------------------------------
    # Standard oscillation metadata
    # ---------------------------------------------------------
    row_data += [

        metadata_row["Parameter1"],
        metadata_row["Parameter2"],
        metadata_row["L (km)"],
        metadata_row["E (GeV)"],
        metadata_row["L/E (km/GeV)"],
        shots_per_circuit,
    ]

    # ---------------------------------------------------------
    # Append processed measurement observables
    # ---------------------------------------------------------
    row_data += processed_counts[
        "relevant_counts"
    ]

    row_data += processed_counts[
        "count_array"
    ]

    row_data += processed_counts[
        "probs"
    ]

    row_data += processed_counts[
        "normalised_probs"
    ]

    return row_data


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "process_single_executable",
]