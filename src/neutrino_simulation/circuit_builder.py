"""
circuit_builder.py

Quantum circuit construction module for neutrino oscillation
simulation.

This module contains the universal circuit construction logic
used throughout the neutrino simulation package.

Its responsibility is to construct a parameterised Amazon
Braket circuit implementing neutrino flavour oscillations.

Design Strategy
-----------------

This module intentionally contains no neutrino physics.

It does not know whether the PMNS matrix was constructed using:

    - vacuum oscillations
    - CP violating oscillations
    - matter-enhanced oscillations

It simply receives:

    - PMNS circuit block
    - inverse PMNS circuit block
    - phase parameters

and assembles the universal oscillation circuit.

Oscillation sequence
--------------------

The circuit reproduces the standard quantum mechanical
oscillation process:

    initial flavour state
            ->
    transform flavour basis -> mass basis
            ->
    phase evolution in mass basis
            ->
    transform mass basis -> flavour basis

Each neutrino state is represented by a 2-qubit block.
"""

import numpy as np

from braket.circuits import Circuit
from braket.circuits import FreeParameter

from .enums import NeutrinoFlavour


# ---------------------------------------------------------
# Circuit builder
#
# Construct a Braket circuit implementing neutrino flavour
# oscillations using a PMNS-based simulation model.
#
# Each neutrino occupies one 2-qubit computational basis
# block.
#
# Computational basis encoding
#
#     |00> -> electron neutrino
#     |01> -> muon neutrino
#     |10> -> tau neutrino
#     |11> -> auxiliary unused state
#
# The same 2-qubit oscillation subcircuit is repeated across
# all neutrino blocks.
# ---------------------------------------------------------
def create_neutrino_circuit(
    num_qubits,
    braket_pmns,
    braket_pmns_adj,
    phi_1,
    phi_2,
    initial_flavour,
):
    """
    Construct parameterised Braket circuit implementing
    neutrino flavour oscillations.

    Background
    ----------
    Neutrino oscillation occurs because flavour eigenstates
    are quantum superpositions of mass eigenstates.

    Oscillation follows the standard sequence:

        flavour state
            ->
        inverse PMNS transformation
            ->
        phase evolution in mass basis
            ->
        PMNS transformation
            ->
        measurement in flavour basis

    Hardware constraints
    --------------------
    The target backend (Rigetti Cepheus-1-108Q) requires
    circuits expressed using hardware-native gates.

    For device compatibility:

        rx(pi) is used instead of X gates

        rz is used instead of phaseshift gates

    Parameters
    ----------
    num_qubits : int

        Total number of qubits.

        Must be even because each neutrino state occupies
        one 2-qubit block.

    braket_pmns : Circuit

        Braket circuit implementing PMNS transformation.

    braket_pmns_adj : Circuit

        Braket circuit implementing inverse PMNS
        transformation.

    phi_1 : FreeParameter

        Phase parameter corresponding to first mass
        splitting.

    phi_2 : FreeParameter

        Phase parameter corresponding to second mass
        splitting.

    initial_flavour : NeutrinoFlavour

        Initial neutrino flavour state.

    Returns
    -------
    Circuit

        Parameterised Braket circuit representing neutrino
        flavour oscillation evolution.

    Raises
    ------
    ValueError

        Raised if num_qubits is odd.
    """

    # -----------------------------------------------------
    # Each neutrino occupies a 2-qubit block.
    #
    # Therefore total qubit count must always be even.
    # -----------------------------------------------------
    if num_qubits % 2 != 0:
        raise ValueError(
            "Number of qubits must be even because each "
            "neutrino state occupies one 2-qubit block."
        )

    # Initialise empty circuit
    circuit = Circuit()

    # Number of independent neutrino blocks
    num_blocks = num_qubits // 2

    # -----------------------------------------------------
    # Initialise flavour eigenstate
    #
    # Encoding (little-endian ordering):
    #
    #     |00> -> electron neutrino
    #     |01> -> muon neutrino
    #     |10> -> tau neutrino
    #     |11> -> auxiliary state
    #
    # Electron neutrino corresponds to the default |00>
    # state so no gate operations are required.
    #
    # rx(pi) is used instead of X gates because of the
    # restricted hardware-native gate set.
    # -----------------------------------------------------
    def init_muon(i):

        # Equivalent to X gate on first qubit
        circuit.rx(
            2 * i,
            np.pi
        )

    def init_tau(i):

        # Equivalent to X gate on second qubit
        circuit.rx(
            2 * i + 1,
            np.pi
        )

    def init_x(i):

        # Auxiliary unused state
        circuit.rx(
            2 * i,
            np.pi
        )

        circuit.rx(
            2 * i + 1,
            np.pi
        )

    # Mapping flavour states to preparation operations
    flavour_ops = {

        NeutrinoFlavour.MUON: init_muon,

        NeutrinoFlavour.TAU: init_tau,

        NeutrinoFlavour.X: init_x,
    }

    # Apply initial flavour preparation
    #
    # Electron flavour requires no action.
    if initial_flavour in flavour_ops:

        for i in range(num_blocks):

            flavour_ops[initial_flavour](i)

    # -----------------------------------------------------
    # Apply oscillation evolution sequence.
    #
    # For each neutrino block:
    #
    # 1. Transform flavour basis -> mass basis
    #
    # 2. Apply phase evolution
    #
    # 3. Transform mass basis -> flavour basis
    #
    # This reproduces the standard quantum mechanical
    # neutrino oscillation formalism.
    # -----------------------------------------------------
    for i in range(num_blocks):

        # ---------------------------------------------
        # Step 1
        #
        # Transform flavour eigenstate into mass basis.
        #
        # Oscillation phases evolve in mass basis
        # rather than flavour basis.
        # ---------------------------------------------
        circuit.add(
            braket_pmns_adj
        )

        # ---------------------------------------------
        # Step 2
        #
        # Apply propagation-dependent phase evolution.
        #
        # Each mass eigenstate acquires phase:
        #
        #     phi = -(m^2 * L)/(2 * E * hbar*c)
        #
        # FreeParameters allow phase values to be bound
        # later for different propagation distances and
        # energies without rebuilding the circuit.
        #
        # rz is used instead of phaseshift for hardware
        # compatibility.
        # ---------------------------------------------
        circuit.rz(
            2 * i,
            phi_1
        )

        circuit.rz(
            2 * i + 1,
            phi_2
        )

        # ---------------------------------------------
        # Step 3
        #
        # Transform mass basis back into flavour basis.
        # ---------------------------------------------
        circuit.add(
            braket_pmns
        )

    # -----------------------------------------------------
    # Measurements are not explicitly added.
    #
    # Amazon Braket automatically measures all qubits when
    # circuits are executed with shots.
    #
    # Uncomment measure_all() if backend behaviour changes
    # in future.
    # -----------------------------------------------------

    return circuit


# ---------------------------------------------------------
# Public exports
# ---------------------------------------------------------
__all__ = [
    "create_neutrino_circuit"
]

