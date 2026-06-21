"""
parameters.py

Master parameter construction module for neutrino oscillation
simulations.

This module acts as the central physics interface for the
entire neutrino simulation package.

Its primary responsibility is to construct all numerical
parameters required for circuit execution while abstracting
away the underlying oscillation model.

Supported oscillation models
---------------------------

1. Vacuum oscillations

    Standard neutrino oscillations with no CP violation
    and no matter interactions.

2. CP-violating vacuum oscillations

    Standard vacuum oscillations with a non-zero delta_cp
    phase included in the PMNS matrix.

3. Matter-enhanced oscillations

    Oscillations modified by coherent forward scattering
    through matter (MSW effect).

Design Strategy
-----------------

This module provides a single public interface:

    setup_neutrino_parameters()

regardless of which physical model is being studied.

The returned quantities are intentionally identical for all
models so downstream circuit construction remains completely
independent of the underlying physics.
"""

import numpy as np

from qiskit.quantum_info import Operator

from .constants import (
    hbar_c_GeV_km,
)

from .pmns_models import (
    _compute_vacuum_pmns,
    _compute_cp_pmns,
    _compute_matter_pmns,
)


# ---------------------------------------------------------
# Master parameter construction function
#
# This function acts as the unified entry point for all
# neutrino oscillation models.
#
# Depending on which optional arguments are supplied, the
# appropriate physical model is selected automatically.
#
# Cases
#
# Vacuum:
#
#     delta_cp = None
#     matter_potential = None
#
# CP violation:
#
#     delta_cp != None
#     matter_potential = None
#
# Matter effects:
#
#     delta_cp = None
#     matter_potential != None
#
# Matter + CP:
#
#     Currently not implemented.
# ---------------------------------------------------------
def setup_neutrino_parameters(
    L,
    E,
    delta_cp=None,
    matter_potential=None,
):
    """
    Construct neutrino oscillation parameters for quantum
    circuit simulation.

    Depending on the supplied arguments this function
    automatically selects the appropriate oscillation model.

    Parameters
    ----------
    L : float or np.ndarray

        Propagation baseline distance in kilometres.

    E : float or np.ndarray

        Neutrino energy in GeV.

    delta_cp : float, optional

        CP violating phase in radians.

        If supplied, the CP-violating vacuum model is used.

    matter_potential : float, optional

        Effective matter interaction potential.

        If supplied, the matter-enhanced oscillation model
        is used.

    Returns
    -------
    dict

        PMNS_Matrix

            Numerical PMNS matrix.

        PMNS_op

            Qiskit operator representation of PMNS matrix.

        Adjoint_op

            Hermitian adjoint of PMNS operator.

        parameter_values

            Phase parameters used during circuit execution.

        L_over_E

            Baseline-to-energy ratio controlling oscillation
            dynamics.

        model

            String identifying which physical model was used.

    Raises
    ------
    NotImplementedError

        Raised if both matter effects and CP violation are
        requested simultaneously.

    Notes
    -----
    Matter-enhanced oscillations with CP violation are not
    currently implemented because matter corrections and
    complex CP phases do not combine trivially.
    """

    # -----------------------------------------------------
    # Determine which physical model should be used.
    #
    # Each helper function returns:
    #
    #     PMNS matrix
    #     effective mass splitting 21
    #     effective mass splitting 31
    # -----------------------------------------------------
    if delta_cp is None and matter_potential is None:

        PMNS, msd_21_eff, msd_31_eff = _compute_vacuum_pmns()

        model = "vacuum"

    elif delta_cp is not None and matter_potential is None:

        PMNS, msd_21_eff, msd_31_eff = _compute_cp_pmns(
            delta_cp
        )

        model = "cp_violation"

    elif delta_cp is None and matter_potential is not None:

        PMNS, msd_21_eff, msd_31_eff = _compute_matter_pmns(
            matter_potential
        )

        model = "matter"

    else:
        raise NotImplementedError(
            "Matter-enhanced oscillations with CP violation "
            "are not currently implemented."
        )

    # -----------------------------------------------------
    # Compute propagation scaling factor.
    #
    # Oscillation probabilities depend on:
    #
    #       L / E
    #
    # where:
    #
    #     L = propagation distance (km)
    #     E = neutrino energy (GeV)
    #
    # This ratio determines phase accumulation during
    # propagation.
    # -----------------------------------------------------
    L_over_E = L / E

    # -----------------------------------------------------
    # Compute oscillation phase accumulation.
    #
    # Each neutrino mass eigenstate acquires a phase:
    #
    #     phi = -(m^2 * L)/(2 * E * hbar*c)
    #
    # where m^2 represents the effective mass splitting.
    #
    # Matter-enhanced oscillations use matter-modified
    # effective mass splittings.
    # -----------------------------------------------------
    phase_21 = (
        -(msd_21_eff * L_over_E)
        / (2 * hbar_c_GeV_km)
    )

    phase_31 = (
        -(msd_31_eff * L_over_E)
        / (2 * hbar_c_GeV_km)
    )

    # -----------------------------------------------------
    # Stack phase parameters into shape required during
    # parameter binding.
    #
    # Each row corresponds to:
    #
    #     [phi_1, phi_2]
    #
    # allowing parameter sweeps over multiple L/E values.
    # -----------------------------------------------------
    parameter_values = np.column_stack((
        phase_21,
        phase_31,
    ))

    # -----------------------------------------------------
    # Construct operator representations.
    #
    # The PMNS matrix is later inserted into a Qiskit
    # circuit and subsequently transpiled into hardware-
    # native Braket instructions.
    #
    # The inverse basis transformation requires the
    # Hermitian adjoint.
    # -----------------------------------------------------
    pmns_operator = Operator(PMNS)

    pmns_adjoint = Operator(PMNS).adjoint()

    # -----------------------------------------------------
    # Return all quantities required for downstream circuit
    # construction and execution.
    # -----------------------------------------------------
    return {

        "PMNS_Matrix": PMNS,

        "PMNS_op": pmns_operator,

        "Adjoint_op": pmns_adjoint,

        "parameter_values": parameter_values,

        "L/E (km/GeV)": L_over_E,

        "model": model,
    }


__all__ = [
    "setup_neutrino_parameters"
]

