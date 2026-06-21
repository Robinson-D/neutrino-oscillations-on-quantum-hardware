"""
enums.py

Enumeration definitions used throughout the neutrino oscillation
simulation package.

This module defines the neutrino flavour states used when preparing
initial quantum states within the circuit model.

The simulation encodes the three neutrino flavour eigenstates
using a 2-qubit computational basis representation.

Encoding (with little-endian convention)
------------------

    |00> -> electron neutrino
    |01> -> muon neutrino
    |10> -> tau neutrino
    |11> -> auxiliary unused state

"""

from enum import Enum


# ---------------------------------------------------------
# Neutrino flavour basis states
#
# The three-neutrino system is embedded into a 2-qubit
# Hilbert space of dimension 4.
#
# The first three computational basis states represent the
# physical neutrino flavours while the fourth basis state
# remains unused and acts as an auxiliary state required
# for qubit-compatible embedding.
#
# These values are primarily used during circuit
# initialisation inside circuit_builder.py
# ---------------------------------------------------------
class NeutrinoFlavour(Enum):
    """
    Enumeration representing neutrino flavour eigenstates.

    Each flavour corresponds to a computational basis state
    used during circuit initialisation.

    States
    ------
    ELECTRON

        Electron neutrino

        Computational basis:

            |00>

    MUON

        Muon neutrino

        Computational basis:

            |01>

    TAU

        Tau neutrino

        Computational basis:

            |10>

    X

        Auxiliary unused state

        Computational basis:

            |11>

        This state does not correspond to a physical neutrino
        flavour and exists only because the three-neutrino
        system is embedded into a 4-dimensional 2-qubit
        Hilbert space.
    """

    ELECTRON = "nu_e"
    MUON     = "nu_mu"
    TAU      = "nu_tau"
    X        = "nu_x"


# ---------------------------------------------------------
# Public exports
#
# This enumeration is imported by circuit_builder.py and
# exposed at package level through __init__.py
# ---------------------------------------------------------
__all__ = [
    "NeutrinoFlavour"
]
