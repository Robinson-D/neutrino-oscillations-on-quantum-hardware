"""
constants.py

Definitions of physical constants, neutrino oscillation
parameters, and circuit free parameters used throughout the neutrino
oscillation simulation.

This module serves as a single source for all global
quantities shared across vacuum, CP-violating, and matter-enhanced
oscillation models.

The parameters defined here are imported by:

    - pmns_models.py
    - parameters.py
    - circuit_builder.py

Throughout this package, oscillation parameters follow values
reported by NuFIT 6.0 (2024) assuming normal mass ordering
with Super-Kamiokande atmospheric data.
"""

import numpy as np

from scipy.constants import (
    hbar,
    c,
    giga,
    kilo,
    e,
)

from braket.circuits import FreeParameter


# ---------------------------------------------------------
# Physical constants
#
# Neutrino oscillation phase evolution requires the quantity:
#
#        hbar * c
#
# expressed in units compatible with:
#
#        Delta m^2 (mass-squared difference, or msd)  -> GeV^2
#        L    -> km
#        E    -> GeV
#
# The following conversions transform SI units into the
# natural unit convention required throughout the simulation.
# ---------------------------------------------------------

# Reduced Planck constant multiplied by speed of light
#
# Units:
#     Joule * metre
hbar_c_J_m = hbar * c


# Convert Joules -> electron volts
#
# Units:
#     eV * metre
hbar_c_eV_m = hbar_c_J_m / e


# Convert eV * m -> GeV * km
#
# Units:
#     GeV * km
#
# This quantity appears directly in the oscillation phase:
#
#      phi = -(msd*L)/(2 * E * hbar * c)
#
hbar_c_GeV_km = hbar_c_eV_m / (giga * kilo)


# ---------------------------------------------------------
# Neutrino oscillation parameters
#
# Mixing angles and mass-squared differences are taken from:
#
# NuFIT 6.0 (2024)
#
# Normal mass ordering
# Including Super-K atmospheric data
#
# These parameters define the PMNS mixing matrix used in
# all oscillation models throughout this package.
# ---------------------------------------------------------

# Mixing angles
#
# Stored internally in radians since trigonometric
# calculations throughout the simulation require
# radian units.
theta_13 = np.radians(8.56)
theta_23 = np.radians(43.3)
theta_12 = np.radians(33.68)


# ---------------------------------------------------------
# Mass-squared differences
#
# Experimental values are conventionally reported in eV^2.
#
# Values below are converted into GeV² for consistency
# with the simulation unit convention.
#
# Definitions:
#
#     msd_21 = (m^2)_2 − (m^2)_1
#     msd_31 = (m^2)_3 − (m^2)_1
#     msd_32 = (m^2)_3 − (m^2)_2
# ---------------------------------------------------------

# Solar mass splitting
#
# 7.49 × 10^{-5} eV^2
msd_21 = 7.49e-23


# Atmospheric mass splitting
#
# 2.513 × 10^-3 eV^2
msd_31 = 2.513e-21


# Third independent mass splitting
msd_32 = msd_31 - msd_21


# ---------------------------------------------------------
# Parameterised phase evolution variables
#
# These symbolic parameters represent phase accumulation
# acquired by neutrino mass eigenstates during propagation.
#
# During circuit construction these parameters remain
# symbolic.
#
# Numerical values are bound later during execution for
# different baseline and energy configurations.
#
# Braket requires parameter names to be valid Python
# identifiers.
# ---------------------------------------------------------

PHI_1 = FreeParameter("phi_1")
PHI_2 = FreeParameter("phi_2")


# ---------------------------------------------------------
# Public exports
#
# These objects are intended for import across the package.
# ---------------------------------------------------------
__all__ = [

    # Physical constants
    "hbar_c_J_m",
    "hbar_c_eV_m",
    "hbar_c_GeV_km",

    # Mixing angles
    "theta_12",
    "theta_13",
    "theta_23",

    # Mass splittings
    "msd_21",
    "msd_31",
    "msd_32",

    # Circuit parameters
    "PHI_1",
    "PHI_2",
]
