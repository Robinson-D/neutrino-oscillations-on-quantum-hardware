"""
neutrino_simulation

Unified quantum simulation package for three-flavour neutrino
oscillations.

This package provides a modular framework for simulating
neutrino flavour oscillations on quantum computers using
PMNS-based circuit models.

Supported physics models
------------------------

1. Vacuum oscillations

    Standard neutrino oscillations with no CP violation
    and no matter interactions.

2. CP-violating oscillations

    Vacuum oscillations including a non-zero delta_cp phase.

3. Matter-enhanced oscillations

    Oscillations modified by coherent forward scattering
    through matter (MSW effect).

Package architecture
--------------------

The package is divided into specialised modules.

constants.py

    Physical constants and oscillation parameters.

enums.py

    Enumeration classes used throughout the package.

pmns_models.py

    PMNS matrix construction for all supported physics
    models.

parameters.py

    Unified parameter generation interface.

transpilation.py

    Qiskit -> Braket hardware conversion layer.

circuit_builder.py

    Universal Braket circuit construction.

Design philosophy
-----------------

The package intentionally separates physics from hardware
implementation.

This allows:

    physics model selection
            ->
    parameter generation
            ->
    hardware transpilation
            ->
    circuit construction

to remain modular and independently maintainable.

Typical workflow
----------------

Step 1

Construct physics parameters

    params = setup_neutrino_parameters(...)

Step 2

Convert PMNS operators into Braket-native circuits

    braket_pmns, braket_pmns_adj, _, _ =
        build_pmns_braket_blocks(
            params["PMNS_op"],
            params["Adjoint_op"]
        )

Step 3

Construct parameterised neutrino circuit

    circuit = create_neutrino_circuit(...)

Step 4

Bind phase parameters and execute on backend.

This package was developed for neutrino oscillation quantum
simulation experiments using Amazon Braket and Rigetti
quantum hardware.
"""

from .parameters import (
    setup_neutrino_parameters,
)

from .transpilation import (
    qiskit_to_braket_subcircuit,
    build_pmns_braket_blocks,
)

from .circuit_builder import (
    create_neutrino_circuit,
)

from .enums import (
    NeutrinoFlavour,
)

from .constants import (
    PHI_1,
    PHI_2,
)

__all__ = [

    # Physics interface
    "setup_neutrino_parameters",

    # Hardware conversion
    "qiskit_to_braket_subcircuit",
    "build_pmns_braket_blocks",

    # Circuit construction
    "create_neutrino_circuit",

    # Enums
    "NeutrinoFlavour",

    # Free parameters
    "PHI_1",
    "PHI_2",
]
