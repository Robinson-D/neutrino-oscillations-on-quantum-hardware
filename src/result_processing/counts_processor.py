import numpy as np


def process_counts(counts, n_experiments, shots):
    """
    Process raw quantum measurement counts into neutrino flavour
    probabilities for each parallel experiment encoded within
    the quantum circuit.

    This function separates measurement outcomes associated
    with each 2-qubit neutrino subsystem, maps computational
    basis states onto neutrino flavour states, and computes
    both raw and renormalised flavour probabilities.

    Background
    ----------
    In this simulation framework, each neutrino experiment
    is encoded using a 2-qubit subsystem where basis states
    correspond to flavour states according to:

        |00> -> electron neutrino
        |01> -> muon neutrino
        |10> -> tau neutrino
        |11> -> redundant auxiliary state

    Measurements corresponding to the redundant |11> state
    are excluded when computing physically meaningful
    oscillation probabilities.

    Method
    ------
    The function:

    1. Separates measured bitstrings into individual
       2-qubit experiments.

    2. Maps each measured basis state onto its
       corresponding neutrino flavour.

    3. Accumulates measurement counts for each flavour.

    4. Computes raw probabilities using total shots.

    5. Removes redundant |11> measurement outcomes.

    6. Renormalises probabilities over the physical
       flavour subspace.

    Note
    ----
    AWS Braket uses a different qubit ordering convention
    compared with Qiskit.

    Measured bitstrings are reversed during processing
    to preserve consistency with the encoding convention
    used during circuit construction.

    Parameters
    ----------
    counts : dict
        Measurement counts returned by the backend.

        Dictionary keys correspond to measured bitstrings
        and values correspond to observed frequencies.

    n_experiments : int
        Number of parallel neutrino experiments encoded
        within the quantum circuit.

    shots : int
        Total number of measurement shots executed.

    Returns
    -------
    dict

        count_array :
            Raw measurement counts for each experiment.

        probs :
            Raw probabilities including redundant X state.

        relevant_counts :
            Number of physically meaningful shots after
            removing X-state measurements.

        normalised_probs :
            Renormalised probabilities for physical
            neutrino flavours only.
    """

    # ---------------------------------------------------------
    # Mapping between computational basis states and flavour
    # encoding convention used throughout simulation
    # ---------------------------------------------------------
    flavour_states = ["00", "01", "10", "11"]

    # ---------------------------------------------------------
    # Store measurement counts for each parallel experiment
    #
    # Shape:
    #
    #     (n_experiments, 4)
    #
    # Columns correspond to:
    #
    #     e, mu, tau, X
    # ---------------------------------------------------------
    count_array = np.zeros(
        (n_experiments, 4),
        dtype=int
    )

    # ---------------------------------------------------------
    # Process measured bitstrings returned by backend
    # ---------------------------------------------------------
    for bitstring, count in counts.items():

        for experiment_idx in range(n_experiments):

            # Extract 2-qubit subsystem corresponding
            # to one independent neutrino experiment
            bit_idx = experiment_idx * 2

            # Reverse ordering to account for Braket
            # measurement convention
            state = bitstring[
                bit_idx:bit_idx + 2
            ][::-1]

            if state in flavour_states:

                state_index = flavour_states.index(
                    state
                )

                count_array[
                    experiment_idx,
                    state_index
                ] += count

    # ---------------------------------------------------------
    # Compute raw probabilities using total shots
    # ---------------------------------------------------------
    probs = count_array / shots

    # ---------------------------------------------------------
    # Compute renormalised probabilities excluding
    # redundant |11> auxiliary state
    # ---------------------------------------------------------
    relevant_counts = []
    normalised_probs = []

    for experiment_idx in range(n_experiments):

        # Remove redundant X-state measurements
        valid_shots = (
            shots -
            count_array[experiment_idx][3]
        )

        relevant_counts.append(valid_shots)

        # Keep only physical flavour states:
        #
        # e, mu, tau
        normalised_probs.append(
            (
                count_array[
                    experiment_idx
                ][0:3] / valid_shots
            ).tolist()
        )

    return {

        "count_array":
            count_array.flatten().tolist(),

        "probs":
            probs.flatten().tolist(),

        "relevant_counts":
            relevant_counts,

        "normalised_probs":
            np.array(
                normalised_probs
            ).flatten().tolist()
    }


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "process_counts",
]