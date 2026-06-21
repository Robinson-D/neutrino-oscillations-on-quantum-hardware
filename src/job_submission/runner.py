"""
runner.py

High-level experiment execution pipeline for neutrino oscillation
simulations on Amazon Braket quantum hardware.

This module separates experiment preparation from backend
submission, allowing optional local simulation and circuit
validation prior to hardware execution.

Workflow separation:

    prepare_experiment()

        - Physics parameter construction
        - PMNS circuit transpilation
        - Parameterised circuit construction
        - ProgramSet generation

    submit_experiment()

        - Backend submission
        - Metadata collection
        - CSV job tracking

The goal of this module is to minimise notebook complexity while
allowing optional local validation before submission.
"""

from neutrino_simulation import (
    setup_neutrino_parameters,
    build_pmns_braket_blocks,
    create_neutrino_circuit,
    PHI_1,
    PHI_2,
)

from execution_tools import (
    create_program_set,
    submit_program_set,
    create_metadata,
    create_file_stem,
    write_job_csv,
    get_task_status,
    get_queue_position
)


# ---------------------------------------------------------------------------
# Prepare experiment prior to backend submission
# ---------------------------------------------------------------------------
def prepare_experiment(
    config: dict,
    num_qubits: int,
    initial_flavour,
):
    """
    Prepare neutrino oscillation experiment.

    This function performs all physics and circuit construction
    steps required prior to backend execution.

    Workflow
    --------

    1. Construct oscillation physics parameters.
    2. Build PMNS and PMNS adjoint Braket circuits.
    3. Construct parameterised neutrino oscillation circuit.
    4. Package executable circuits into ProgramSet.

    Returns
    -------
    dict

        program_set :
            Prepared ProgramSet object.

        circuit :
            Parameterised Braket circuit.

        params :
            Physics parameter dictionary.

        config :
            Original experiment configuration.

        initial_flavour :
            Initial neutrino flavour state.
    """

    # ---------------------------------------------------------
    # Extract configuration parameters
    # ---------------------------------------------------------
    mode = config["mode"]

    L = config["L"]

    E = config["E"]

    delta_cp = config.get(
        "delta_cp",
        None
    )

    matter_potential = config.get(
        "matter_potential",
        None
    )

    # ---------------------------------------------------------
    # Construct oscillation parameters
    #
    # This step computes:
    #
    #     PMNS matrix
    #     PMNS adjoint
    #     phase evolution parameters
    # ---------------------------------------------------------
    params = setup_neutrino_parameters(

        L=L,

        E=E,

        delta_cp=delta_cp,

        matter_potential=matter_potential,
    )

    # ---------------------------------------------------------
    # Build executable Braket PMNS subcircuits
    #
    # Arbitrary unitary operators are decomposed into the
    # hardware-native gate set supported by the target backend.
    # ---------------------------------------------------------
    braket_pmns, braket_pmns_adj, _, _ = (

        build_pmns_braket_blocks(

            params["PMNS_op"],

            params["Adjoint_op"],
        )
    )

    # ---------------------------------------------------------
    # Construct parameterised neutrino oscillation circuit
    #
    # FreeParameters allow multiple phase values to be bound
    # later without rebuilding the circuit.
    # ---------------------------------------------------------
    parametrised_circuit = create_neutrino_circuit(

        num_qubits=num_qubits,

        braket_pmns=braket_pmns,

        braket_pmns_adj=braket_pmns_adj,

        phi_1=PHI_1,

        phi_2=PHI_2,

        initial_flavour=initial_flavour,
    )

    # ---------------------------------------------------------
    # Package parameter bindings into ProgramSet
    #
    # ProgramSet allows all parameter combinations to be
    # submitted as a single backend task.
    # ---------------------------------------------------------
    program_set = create_program_set(

        circuit=parametrised_circuit,

        parameter_values=params["parameter_values"],
    )

    # ---------------------------------------------------------
    # Return prepared experiment
    # ---------------------------------------------------------
    return {

        "program_set": program_set,

        "circuit": parametrised_circuit,

        "params": params,

        "config": config,

        "num_qubits": num_qubits,

        "initial_flavour": initial_flavour,
    }


# ---------------------------------------------------------------------------
# Submit prepared experiment to backend
# ---------------------------------------------------------------------------
def submit_experiment(
    experiment: dict,
    device,
    shots: int,
    csv_directory: str,
    program_name: str,
):
    """
    Submit prepared experiment to Amazon Braket backend.

    This function handles backend execution, metadata creation,
    and CSV job tracking.

    Workflow
    --------

    1. Submit ProgramSet to backend.
    2. Retrieve task information.
    3. Generate experiment metadata.
    4. Generate output filename.
    5. Write metadata CSV.

    Returns
    -------
    dict

        task :
            Submitted AWS quantum task.

        cost :
            Estimated backend execution cost.

        metadata :
            Experiment metadata dictionary.

        csv_path :
            Path to written CSV file.
    """

    # ---------------------------------------------------------
    # Extract experiment information
    # ---------------------------------------------------------
    config = experiment["config"]

    params = experiment["params"]

    mode = config["mode"]

    L = config["L"]

    E = config["E"]

    delta_cp = config.get(
        "delta_cp",
        None
    )

    matter_potential = config.get(
        "matter_potential",
        None
    )

    num_qubits = experiment["num_qubits"]

    initial_flavour = experiment["initial_flavour"]

    program_set = experiment["program_set"]

    # ---------------------------------------------------------
    # Define program_name (TEMPORARY)
    # ---------------------------------------------------------
    if program_name is None:

        program_name = mode.upper()

    # ---------------------------------------------------------
    # Submit ProgramSet to backend
    # ---------------------------------------------------------
    task, cost = submit_program_set(

        device=device,

        program_set=program_set,

        shots_per_circuit=shots,
    )

    # ---------------------------------------------------------
    # Retrieve backend task information
    # ---------------------------------------------------------
    task_status = get_task_status(
        task
    )

    queue_position = get_queue_position(
        task
    )

    # ---------------------------------------------------------
    # Generate experiment metadata
    #
    # Metadata stores backend information, software versions,
    # simulation settings, and experiment timestamps.
    # ---------------------------------------------------------
    metadata = create_metadata(

        mode=mode,

        program_name=program_name,

        backend=device,

        num_qubits=num_qubits,

        shots=shots,

        initial_flavour=initial_flavour,

        delta_cp=delta_cp,

        matter_potential=matter_potential,
    )

    # ---------------------------------------------------------
    # Generate standardised filename
    # ---------------------------------------------------------
    filename = create_file_stem(

        mode=mode,

        num_qubits=num_qubits,

        shots=shots,

        delta_cp=delta_cp,

        matter_potential=matter_potential
    )

    # ---------------------------------------------------------
    # Write job tracking CSV
    #
    # Each executable in the ProgramSet is recorded with
    # associated parameter values and backend metadata.
    # ---------------------------------------------------------
    csv_path = write_job_csv(

        base_csv_directory=csv_directory,

        filename=f"{filename}.csv",

        task_id=task.id,

        parameter_values=params["parameter_values"],

        metadata=metadata,

        cost=cost,

        L=L,

        E=E,

        L_over_E=params["L/E (km/GeV)"],
    )

    # ---------------------------------------------------------
    # Display experiment information
    # ---------------------------------------------------------
    print()

    print("Experiment submitted successfully")

    print(f"Task ID:        {task.id}")

    print(f"Task Status:    {task_status}")

    print(f"Queue Position: {queue_position}")

    print(f"Estimated Cost: {cost}")

    print(f"CSV Saved To:   {csv_path}")

    print()

    # ---------------------------------------------------------
    # Return experiment results
    # ---------------------------------------------------------
    return {

        "task": task,

        "task_id": task.id,

        "cost": cost,

        "metadata": metadata,

        "csv_path": csv_path,

        "status": task_status,

        "queue_position": queue_position
    }


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [

    "prepare_experiment",

    "submit_experiment",
]
