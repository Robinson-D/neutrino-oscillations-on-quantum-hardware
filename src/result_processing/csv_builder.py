def build_probability_csv_header(
    n_experiments,
    mode
):
    """
    Construct CSV column schema used for storing processed
    quantum measurement results.

    This function generates a mode-dependent CSV header
    describing both experiment metadata and processed
    measurement probabilities.

    Background
    ----------
    All simulation modes share a common measurement
    processing pipeline.

    However, different oscillation models require
    different metadata fields:

        vacuum mode
            Standard oscillation parameters only.

        cp mode
            Includes CP-violating phase information.

        matter mode
            Includes matter interaction potential.

    The resulting CSV stores:

        - execution metadata
        - raw measurement counts
        - raw probabilities
        - renormalised probabilities
        - relevant shot counts after removing X state

    Parameters
    ----------
    n_experiments : int
        Number of parallel neutrino experiments encoded
        within the quantum circuit.

    mode : str
        Simulation mode.

        Supported values:

            "vacuum"
            "cp"
            "matter"

    Returns
    -------
    list
        Complete CSV header schema.
    """

    # ---------------------------------------------------------
    # Base metadata fields shared by all simulation modes
    # ---------------------------------------------------------
    header = [

        "Task_ID",
        "Program_Index",
        "Program_Name",
        "Executable_Index",
        "Initial_flavour"
    ]

    # ---------------------------------------------------------
    # Mode-specific metadata fields
    # ---------------------------------------------------------
    if mode == "cp":

        header.append(
            "CP_Phase_Degrees"
        )

    elif mode == "matter":

        header.append(
            "Matter_Potential"
        )

    # ---------------------------------------------------------
    # Standard oscillation parameter metadata
    # ---------------------------------------------------------
    header += [

        "Parameter1",
        "Parameter2",
        "L (km)",
        "E (GeV)",
        "L/E (km/GeV)",
        "Total_Shots"
    ]

    # ---------------------------------------------------------
    # Number of physically valid shots after removing
    # redundant X-state measurements
    # ---------------------------------------------------------
    header += [

        f"RelevantShots_Exp{i}"

        for i in range(
            1,
            n_experiments + 1
        )
    ]

    # ---------------------------------------------------------
    # Raw measurement counts for each experiment
    # ---------------------------------------------------------
    header += [

        f"Counts_Exp{i}_{flavour}"

        for i in range(
            1,
            n_experiments + 1
        )

        for flavour in [
            "e",
            "mu",
            "tau",
            "X"
        ]
    ]

    # ---------------------------------------------------------
    # Raw probabilities normalised by total shots
    # ---------------------------------------------------------
    header += [

        f"Prob_Exp{i}_{flavour}"

        for i in range(
            1,
            n_experiments + 1
        )

        for flavour in [
            "e",
            "mu",
            "tau",
            "X"
        ]
    ]

    # ---------------------------------------------------------
    # Renormalised probabilities excluding redundant
    # X-state measurements
    # ---------------------------------------------------------
    header += [

        f"RenormalisedProb_Exp{i}_{flavour}"

        for i in range(
            1,
            n_experiments + 1
        )

        for flavour in [
            "e",
            "mu",
            "tau"
        ]
    ]

    return header


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "build_probability_csv_header",
]