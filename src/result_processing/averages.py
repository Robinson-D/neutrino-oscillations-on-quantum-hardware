import pandas as pd
from pandas import read_csv


def compute_averages(
    filename,
    n_experiments,
    flavours=("e", "mu", "tau")
):
    """
    Compute ensemble-average neutrino flavour probabilities
    across all parallel experiments encoded within a single
    circuit execution.

    This function reads the processed probability CSV file
    and computes mean flavour probabilities across all
    independent neutrino experiments executed in parallel.

    Both raw probabilities and renormalised probabilities
    are averaged.

    Background
    ----------
    Each 2-qubit subsystem represents an independent
    neutrino oscillation experiment.

    After measurement processing, each experiment produces
    probabilities corresponding to:

        - electron neutrino
        - muon neutrino
        - tau neutrino
        - redundant auxiliary state X

    Averaging across experiments improves statistical
    stability and provides a representative estimate of
    ensemble oscillation behaviour.

    Parameters
    ----------
    filename : str
        Path to processed probability CSV file.

    n_experiments : int
        Number of parallel experiments encoded in
        the circuit.

    flavours : tuple, optional
        Physical neutrino flavours.

    Returns
    -------
    tuple

        averages_raw :
            Mean raw probabilities including X state.

        averages_normalised :
            Mean renormalised probabilities for
            physical flavours only.
    """

    # ---------------------------------------------------------
    # Load processed probability CSV
    # ---------------------------------------------------------
    probabilities_df = read_csv(filename)

    probabilities_data = {
        col: probabilities_df[col]
        for col in probabilities_df.columns
    }

    # ---------------------------------------------------------
    # Initialise accumulators
    # ---------------------------------------------------------
    sums = {
        flavour: pd.Series(
            0.0,
            index=probabilities_df.index
        )
        for flavour in flavours
    }

    sums_normalised = {
        flavour: pd.Series(
            0.0,
            index=probabilities_df.index
        )
        for flavour in flavours
    }

    # X-state only exists for raw probabilities
    sums["X"] = pd.Series(
        0.0,
        index=probabilities_df.index
    )

    # ---------------------------------------------------------
    # Sum probabilities across all experiments
    # ---------------------------------------------------------
    for i in range(1, n_experiments + 1):

        for flavour in flavours:

            sums[flavour] += probabilities_data[
                f"Prob_Exp{i}_{flavour}"
            ]

            sums_normalised[flavour] += probabilities_data[
                f"RenormalisedProb_Exp{i}_{flavour}"
            ]

        sums["X"] += probabilities_data[
            f"Prob_Exp{i}_X"
        ]

    # ---------------------------------------------------------
    # Compute ensemble averages
    # ---------------------------------------------------------
    averages_raw = {

        flavour:
            sums[flavour] / n_experiments

        for flavour in (*flavours, "X")
    }

    averages_normalised = {

        flavour:
            sums_normalised[flavour] / n_experiments

        for flavour in flavours
    }

    return (
        averages_raw,
        averages_normalised
    )

def append_average_probabilities(
    filename,
    n_experiments
):
    """
    Append ensemble-average flavour probabilities to
    processed probability CSV.

    This function computes average probabilities across
    all parallel neutrino experiments and appends the
    resulting averages as additional columns in the CSV.

    Parameters
    ----------
    filename : str
        Path to processed probability CSV.

    n_experiments : int
        Number of parallel experiments encoded
        within the circuit.
    """

    # ---------------------------------------------------------
    # Compute ensemble averages
    # ---------------------------------------------------------
    averages_raw, averages_normalised = (
        compute_averages(
            filename,
            n_experiments
        )
    )

    probabilities_df = pd.read_csv(
        filename
    )

    # ---------------------------------------------------------
    # Construct new average probability columns
    # ---------------------------------------------------------
    new_columns = {

        **{
            f"Average_raw_{flavour}":
                averages_raw[flavour]

            for flavour in (
                "e",
                "mu",
                "tau",
                "X"
            )
        },

        **{
            f"Average_Renormalised_{flavour}":
                averages_normalised[flavour]

            for flavour in (
                "e",
                "mu",
                "tau"
            )
        }
    }

    probabilities_df = pd.concat(

        [
            probabilities_df,
            pd.DataFrame(new_columns)
        ],

        axis=1
    )

    # ---------------------------------------------------------
    # Overwrite CSV with appended averages
    # ---------------------------------------------------------
    probabilities_df.to_csv(
        filename,
        index=False
    )


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "compute_averages",
    "append_average_probabilities",
]