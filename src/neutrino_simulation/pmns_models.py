"""
pmns_models.py

Physics models used to construct PMNS mixing matrices for neutrino
oscillation simulations.

This module contains helper functions responsible for computing the
mixing matrix describing neutrino flavour evolution under different
physical scenarios.

Supported oscillation models
---------------------------

1. Vacuum oscillations

   Standard three-flavour neutrino oscillations in vacuum with no
   CP violation.

2. CP-violating vacuum oscillations

   Standard vacuum oscillations including a non-zero delta_cp phase.

3. Matter-enhanced oscillations (MSW effect)

   Effective mixing angles and mass splittings modified by coherent
   forward scattering of neutrinos propagating through matter.

Design
------

Each helper function returns only the physics quantities needed to
construct the simulation:

    - PMNS mixing matrix
    - Effective mass splittings

Circuit construction is handled separately elsewhere in the package.

"""

import numpy as np

from .constants import (
    theta_12,
    theta_13,
    theta_23,
    msd_21,
    msd_31,
    msd_32,
)


# ---------------------------------------------------------
# Vacuum oscillation model
#
# Standard neutrino oscillation in vacuum with no CP violation.
#
# The PMNS matrix remains purely real-valued since no complex
# phase terms are present.
#
# This corresponds to the standard oscillation formalism:
#
#     flavour state -> PMNS basis transformation
#
# where oscillation phases depend only on vacuum mass
# splittings.
# ---------------------------------------------------------
def _compute_vacuum_pmns():
    """
    Construct the standard PMNS matrix for vacuum oscillations.

    Returns
    -------
    tuple

        Contains:

        PMNS

            4x4 embedded PMNS matrix

        delta_m21

            Vacuum mass splitting m^2_2 - m^2_1

        delta_m31

            Vacuum mass splitting m^2_3 - m^2_1
    """

    # PMNS matrix elements
    U_e1 = np.cos(theta_12) * np.cos(theta_13)
    U_e2 = np.sin(theta_12) * np.cos(theta_13)
    U_e3 = np.sin(theta_13)

    U_m1 = (
        -np.sin(theta_12) * np.cos(theta_23)
        - np.cos(theta_12) * np.sin(theta_23) * np.sin(theta_13)
    )

    U_m2 = (
        np.cos(theta_12) * np.cos(theta_23)
        - np.sin(theta_12) * np.sin(theta_23) * np.sin(theta_13)
    )

    U_m3 = np.sin(theta_23) * np.cos(theta_13)

    U_t1 = (
        np.sin(theta_12) * np.sin(theta_23)
        - np.cos(theta_12) * np.cos(theta_23) * np.sin(theta_13)
    )

    U_t2 = (
        -np.cos(theta_12) * np.sin(theta_23)
        - np.sin(theta_12) * np.cos(theta_23) * np.sin(theta_13)
    )

    U_t3 = np.cos(theta_23) * np.cos(theta_13)

    # Embed 3x3 PMNS matrix into 2-qubit Hilbert space
    PMNS = np.array([
        [U_e1, U_e2, U_e3, 0],
        [U_m1, U_m2, U_m3, 0],
        [U_t1, U_t2, U_t3, 0],
        [0, 0, 0, 1]
    ])

    return PMNS, msd_21, msd_31


# ---------------------------------------------------------
# CP-violating oscillation model
#
# Standard vacuum oscillation with a non-zero delta_cp phase.
#
# Complex phase factors enter the PMNS matrix and generate
# different oscillation behaviour for neutrinos and
# antineutrinos.
#
# The PMNS matrix becomes complex-valued.
# ---------------------------------------------------------
def _compute_cp_pmns(delta_cp):
    """
    Construct PMNS matrix including CP violation.

    Parameters
    ----------
    delta_cp : float

        CP violating phase in radians.

    Returns
    -------
    tuple

        PMNS matrix and vacuum mass splittings.
    """

    # Electron row
    U_e1 = np.cos(theta_12) * np.cos(theta_13)
    U_e2 = np.sin(theta_12) * np.cos(theta_13)
    U_e3 = np.sin(theta_13) * np.exp(-1j * delta_cp)

    # Muon row
    U_m1 = (
        -np.sin(theta_12) * np.cos(theta_23)
        - np.cos(theta_12)
        * np.sin(theta_23)
        * np.sin(theta_13)
        * np.exp(1j * delta_cp)
    )

    U_m2 = (
        np.cos(theta_12) * np.cos(theta_23)
        - np.sin(theta_12)
        * np.sin(theta_23)
        * np.sin(theta_13)
        * np.exp(1j * delta_cp)
    )

    U_m3 = np.sin(theta_23) * np.cos(theta_13)

    # Tau row
    U_t1 = (
        np.sin(theta_12) * np.sin(theta_23)
        - np.cos(theta_12)
        * np.cos(theta_23)
        * np.sin(theta_13)
        * np.exp(1j * delta_cp)
    )

    U_t2 = (
        -np.cos(theta_12) * np.sin(theta_23)
        - np.sin(theta_12)
        * np.cos(theta_23)
        * np.sin(theta_13)
        * np.exp(1j * delta_cp)
    )

    U_t3 = np.cos(theta_23) * np.cos(theta_13)

    PMNS = np.array([
        [U_e1, U_e2, U_e3, 0],
        [U_m1, U_m2, U_m3, 0],
        [U_t1, U_t2, U_t3, 0],
        [0, 0, 0, 1]
    ])

    return PMNS, msd_21, msd_31


# ---------------------------------------------------------
# Matter-enhanced oscillation model
#
# Neutrinos propagating through matter experience coherent
# forward scattering with electrons.
#
# This modifies:
#
#     - effective mixing angles
#     - effective mass splittings
#
# This phenomenon is known as the MSW effect.
#
# In this implementation CP violation is not included.
# ---------------------------------------------------------
def _compute_matter_pmns(matter_potential):
    """
    Construct effective PMNS matrix in matter.

    Parameters
    ----------
    matter_potential : float

        Effective matter interaction potential.

    Returns
    -------
    tuple

        PMNS matrix and effective matter-modified
        mass splittings.
    """

    V = matter_potential

    # -----------------------------------------------------
    # Compute effective mass splitting used in matter
    # corrections.
    # -----------------------------------------------------
    msd_ee = (
        (np.cos(theta_12) ** 2) * msd_31
        + (np.sin(theta_12) ** 2) * (-msd_32)
    )

    msd_ee_hat = msd_ee * np.sqrt(
        (np.cos(2 * theta_13) - (V / msd_ee)) ** 2
        + (np.sin(2 * theta_13)) ** 2
    )

    a_12 = 0.5 * (V + msd_ee - msd_ee_hat)

    theta_13_hat = np.arcsin(np.sqrt(
        0.5
        - ((msd_ee * np.cos(2 * theta_13)) - V)
        / (2 * msd_ee_hat)
    ))

    msd_21_hat = msd_21 * np.sqrt(
        ((np.cos(2 * theta_12) - (a_12 / msd_21)) ** 2)
        + (
            (np.cos(theta_13 - theta_13_hat) ** 2)
            * (np.sin(2 * theta_12) ** 2)
        )
    )

    msd_31_hat = (
        msd_31
        + (0.25 * V)
        + 0.5 * (msd_21_hat - msd_21)
        + 0.75 * (msd_ee_hat - msd_ee)
    )

    theta_12_hat = np.arcsin(np.sqrt(
        0.5
        - (msd_21 * np.cos(2 * theta_12) - a_12)
        / (2 * msd_21_hat)
    ))

    theta_23_hat = theta_23

    # Effective PMNS matrix elements
    U_e1 = np.cos(theta_12_hat) * np.cos(theta_13_hat)
    U_e2 = np.sin(theta_12_hat) * np.cos(theta_13_hat)
    U_e3 = np.sin(theta_13_hat)

    U_m1 = (
        -np.sin(theta_12_hat) * np.cos(theta_23_hat)
        - np.cos(theta_12_hat)
        * np.sin(theta_23_hat)
        * np.sin(theta_13_hat)
    )

    U_m2 = (
        np.cos(theta_12_hat) * np.cos(theta_23_hat)
        - np.sin(theta_12_hat)
        * np.sin(theta_23_hat)
        * np.sin(theta_13_hat)
    )

    U_m3 = np.cos(theta_13_hat) * np.sin(theta_23_hat)

    U_t1 = (
        np.sin(theta_12_hat) * np.sin(theta_23_hat)
        - np.cos(theta_12_hat)
        * np.sin(theta_13_hat)
        * np.cos(theta_23_hat)
    )

    U_t2 = (
        -np.cos(theta_12_hat) * np.sin(theta_23_hat)
        - np.sin(theta_12_hat)
        * np.sin(theta_13_hat)
        * np.cos(theta_23_hat)
    )

    U_t3 = np.cos(theta_13_hat) * np.cos(theta_23_hat)

    PMNS = np.array([
        [U_e1, U_e2, U_e3, 0],
        [U_m1, U_m2, U_m3, 0],
        [U_t1, U_t2, U_t3, 0],
        [0, 0, 0, 1]
    ])

    return PMNS, msd_21_hat, msd_31_hat


# ---------------------------------------------------------
# Public exports
#
# These functions remain internal and are imported only by
# parameters.py
# ---------------------------------------------------------
__all__ = [
    "_compute_vacuum_pmns",
    "_compute_cp_pmns",
    "_compute_matter_pmns",
]
