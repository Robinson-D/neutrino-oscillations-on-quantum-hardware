"""
transpilation.py

Hardware compatibility layer for converting arbitrary unitary
operations into executable Amazon Braket circuits.

This module provides helper functions used to transform PMNS
unitary operators into hardware-native gate sequences compatible
with the target quantum backend.

Background
----------

The neutrino oscillation simulation is formulated using PMNS
mixing matrices represented as arbitrary 2-qubit unitary
operators.

However, the target backend (Rigetti Cepheus-1-108Q) does not
support direct execution of arbitrary unitary gates.

Since Amazon Braket currently does not expose a user-facing
transpilation pipeline capable of decomposing arbitrary
unitaries into hardware-native instructions, transpilation is
first performed externally using Qiskit.

The resulting transpiled gate sequence is then manually
converted into an equivalent Braket circuit.

This approach preserves circuit equivalence while ensuring
hardware compatibility.

This module contains no neutrino physics and serves purely as
a hardware translation layer.
"""

from braket.circuits import Circuit

from qiskit import QuantumCircuit, transpile


# ---------------------------------------------------------
# Qiskit -> Braket conversion helper
#
# Convert a transpiled Qiskit circuit into an equivalent
# Amazon Braket circuit representation.
#
# Only hardware-native instructions supported by the target
# backend are allowed.
#
# Supported gate set:
#
#     rx
#     rz
#     cz
#
# Barrier operations are ignored since they do not affect
# circuit execution semantics.
# ---------------------------------------------------------
def qiskit_to_braket_subcircuit(qc_qiskit):
    """
    Convert a transpiled Qiskit circuit into an equivalent
    Amazon Braket circuit.

    Background
    ----------
    The original Qiskit circuit may contain arbitrary unitary
    operators unsupported by the target quantum backend.

    Qiskit is first used as an external transpilation layer
    to decompose the circuit into the restricted native gate
    set supported by Rigetti Cepheus hardware.

    This function reconstructs the resulting gate sequence
    manually in Braket.

    Assumptions
    -----------
    The input circuit must already be transpiled to the
    restricted basis:

        - rz
        - rx
        - cz

    Parameters
    ----------
    qc_qiskit : qiskit.QuantumCircuit

        Transpiled Qiskit circuit.

    Returns
    -------
    Circuit

        Equivalent Amazon Braket circuit.

    Raises
    ------
    ValueError

        Raised if unsupported gates remain after
        transpilation.
    """

    # Initialise empty Braket circuit
    braket_circ = Circuit()

    # Iterate through transpiled Qiskit instructions
    for instruction in qc_qiskit.data:

        # Extract operation object
        op = instruction.operation

        # Extract qubits acted upon by instruction
        qubits = instruction.qubits

        # Qiskit stores qubits internally as Qubit objects
        #
        # Braket requires integer qubit indices.
        q_indices = [
            qc_qiskit.find_bit(q).index
            for q in qubits
        ]

        # -------------------------------------------------
        # Single-qubit Z rotation
        # -------------------------------------------------
        if op.name == "rz":

            braket_circ.rz(
                q_indices[0],
                float(op.params[0])
            )

        # -------------------------------------------------
        # Single-qubit X rotation
        # -------------------------------------------------
        elif op.name == "rx":

            braket_circ.rx(
                q_indices[0],
                float(op.params[0])
            )

        # -------------------------------------------------
        # Two-qubit controlled-Z gate
        # -------------------------------------------------
        elif op.name == "cz":

            braket_circ.cz(
                q_indices[0],
                q_indices[1]
            )

        # -------------------------------------------------
        # Barrier operations do not affect execution and are
        # ignored during framework conversion.
        # -------------------------------------------------
        elif op.name == "barrier":

            pass

        # -------------------------------------------------
        # Any remaining gate indicates transpilation failure
        # or unsupported decomposition.
        # -------------------------------------------------
        else:
            raise ValueError(
                f"Unsupported gate after transpilation: "
                f"{op.name}"
            )

    return braket_circ


# ---------------------------------------------------------
# PMNS operator transpilation
#
# Construct executable Braket circuits corresponding to the
# PMNS transformation and its Hermitian adjoint.
#
# Method
#
# 1. Construct Qiskit circuits containing arbitrary unitary
#    PMNS operators.
#
# 2. Transpile both circuits into the restricted hardware-
#    native gate basis.
#
# 3. Convert transpiled instructions into equivalent Braket
#    circuits.
#
# The returned Braket circuits can then be inserted directly
# into the neutrino oscillation simulation circuit.
# ---------------------------------------------------------
def build_pmns_braket_blocks(
    pmns_operator,
    pmns_adj_operator,
):
    """
    Construct executable Braket circuits for PMNS operator
    and its Hermitian adjoint.

    Parameters
    ----------
    pmns_operator : np.ndarray

        Matrix representation of PMNS operator.

    pmns_adj_operator : np.ndarray

        Matrix representation of Hermitian adjoint.

    Returns
    -------
    tuple

        Contains:

        braket_pmns

            Executable Braket circuit implementing PMNS.

        braket_pmns_adj

            Executable Braket circuit implementing inverse
            PMNS transformation.

        qc_pmns_t

            Transpiled Qiskit PMNS circuit.

        qc_pmns_adj_t

            Transpiled Qiskit PMNS adjoint circuit.

    Notes
    -----
    Returning transpiled Qiskit circuits allows inspection
    and verification of the intermediate decomposition
    process.
    """

    # -----------------------------------------------------
    # Construct Qiskit circuit containing PMNS operation.
    #
    # PMNS initially exists as an arbitrary 2-qubit unitary.
    # -----------------------------------------------------
    qc_pmns = QuantumCircuit(2)

    qc_pmns.unitary(
        pmns_operator,
        [0, 1],
        label="PMNS"
    )

    # -----------------------------------------------------
    # Decompose arbitrary unitary into hardware-native gate
    # basis.
    #
    # Only the following gates should remain:
    #
    #     rz
    #     rx
    #     cz
    # -----------------------------------------------------
    qc_pmns_t = transpile(
        qc_pmns,
        basis_gates=["rz", "rx", "cz"],
        optimization_level=3,
    )

    # -----------------------------------------------------
    # Construct inverse PMNS transformation.
    #
    # This represents the basis transformation required when
    # moving from flavour basis -> mass basis.
    # -----------------------------------------------------
    qc_pmns_adj = QuantumCircuit(2)

    qc_pmns_adj.unitary(
        pmns_adj_operator,
        [0, 1],
        label="PMNSdg"
    )

    qc_pmns_adj_t = transpile(
        qc_pmns_adj,
        basis_gates=["rz", "rx", "cz"],
        optimization_level=3,
    )

    # -----------------------------------------------------
    # Convert transpiled Qiskit instructions into executable
    # Braket circuits.
    # -----------------------------------------------------
    braket_pmns = qiskit_to_braket_subcircuit(
        qc_pmns_t
    )

    braket_pmns_adj = qiskit_to_braket_subcircuit(
        qc_pmns_adj_t
    )

    # -----------------------------------------------------
    # Return both executable Braket circuits along with the
    # intermediate transpiled Qiskit circuits for optional
    # debugging and verification.
    # -----------------------------------------------------
    return (
        braket_pmns,
        braket_pmns_adj,
        qc_pmns_t,
        qc_pmns_adj_t,
    )


# ---------------------------------------------------------
# Public exports
# ---------------------------------------------------------
__all__ = [
    "qiskit_to_braket_subcircuit",
    "build_pmns_braket_blocks",
]

