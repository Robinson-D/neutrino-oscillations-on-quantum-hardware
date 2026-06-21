# Neutrino Oscillation Quantum Simulation on Gate-Based Quantum Computers

A modular simulation framework for studying __three-flavour neutrino oscillations__ on gate-based quantum computers using __Qiskit__ for circuit construction and __Amazon Braket__ for execution on quantum hardware.

This project implements quantum circuits capable of simulating neutrino flavour oscillations under multiple physical scenarios while providing an automated workflow for experiment submission, metadata tracking, result retrieval, post-processing.

Supported simulation modes include:

- Vacuum oscillations
- CP Violation
- Matter effects

The framework is designed to support both __local simulation__ and execution on __real quantum hardware__.

## Scientific Motivation

Neutrinos are fundamental particles that exist in three flavour states:

- Electron neutrino ($\nu_e$)
- Muon neutrino ($\nu_{\mu}$)
- Tau neutrino ($\nu_{\tau}$)

As neutrino propagate, quantum interference causes transitions between flavour states, a phenomenon known as __neutrino oscillation__.

The oscillation probabilities depend on several physical parameters, including:

- Mixing angles
- Mass-squared differences 
- Propagation distance $L$
- Neutrino energy $E$
- CP violating phase $\delta_{CP}$
- Matter interaction potential

This project investigates how neutrino oscillation dynamics can be mapped onto gate-based quantum circuits and executed on current quantum computing hardware.

## Quantum Encoding Scheme 

Each neutrino experiment is encoded using a __two-qubit subsystem__, where computational basis states represent neutrino flavour states according to:

$|00\rangle \rightarrow$  Electron neutrino <br>
$|01\rangle \rightarrow$  Muon neutrino <br>
$|10\rangle \rightarrow$  Tau neutrino <br>
$|11\rangle \rightarrow$  Redundant / non-physical state <br>

The redundant state $|11\rangle$ state arises from the qubit encoding structure and is removed during post-processing before probabilities are renormalised over the physical flavour subspace.

__Important Note on Bit Ordering__

The state assignments above refer to the __logical qubit ordering__ used internally when constructing circuits.

Different quantum computing frameworks use different conventions when returning measured bitstrings:

- __Amazon Braket__ uses __big-endian ordering__: top qubit refers to the leftmost bit in the bitstring.

- __Qiskit__ uses __little-endian ordering__, top qubit refers to the rightmost bit in the bitstring.

Throughout this project, measurement results are processed to ensure consistency with the logical encoding convention defined above.

For example (using the __little-endian ordering__):

```text
q0: |0> ----X----      
                   -> |01> -> muon neutrino 
q1: |0> ---------      
```
```text
q0: |0> ---------      
                   -> |10> -> tau neutrino
q1: |0> ----X----  
```

## Project Features 
### Quantum Circuit Construction

Supports generation of paramterised quantum circuits for:

- Vacuum oscillation simulations
- CP violation simulations
- Matter effect simulations

All circuits support parameter sweeps over multiple oscillation configurations.

### Local Validation

Before submitting circuits to quantum hardware, experiments can first be validated locally using Amazon Braket 

```python
experiment = prepare_experiment(
    config=config,
    num_qubits=2
    inital_flavour=NeutrinoFlavour.MUON
)

local_results = validate_locally(
    experiment=experiment,
    shots=1024
)
```
The local simulator provides an idealised quantum execution environment, allowing validation of circuit behaviour prior to hardware execution, with only statistical fluctuations introduced by finite sampling.

### Quantum Hardware Execution

Integration with Amazon Braket enables direct execution on quantum hardware.

Features include:

- Parameterised circuit submission
- ProgramSet creation
- Backend selection
- Queue monitoring
- Task status tracking
- Execution cost estimation

### Metadata Tracking 

Every experiment automatically stores execution metadata including:

- Task ID
- Backend information
- Number of qubits
- Number of parallel experiments
- Simulation mode
- Physical parameter values
- Cost estimate
- Software versions
- Execution timestamps

### Automated Result Processing

Post-processing tools automatically:

- Retrieve completed Amazon Braket jobs
- Process measurement counts
- Convert basis state measurements into neutrino flavour probabilities
- Remove redundant |11⟩ measurements
- Renormalise physical probabilities
- Compute averages across parallel experiments
- Save processed results to CSV

## Project Structure
```text
Demos/

|-- notebooks/
|   |-- experiment_runner.ipynb
|
|--src/
|   | 
|   |-- neutrino_simulation/
|   |   |-- constants.py
|   |   |-- pmns_models.py
|   |   |-- parameter_setup.py
|   |   |-- circuit_builder.py
|   |   |-- ...
|   |
|   |-- execution_tools/
|   |   |-- metadata.py
|   |   |-- csv_writer.py
|   |   |-- braket_submission.py
|   |   |-- ...
|   |
|   |-- job_submission/
|   |   |-- runner.py
|   |
|   |-- result_processing/
|   |   |-- result_processor.py
|   |   |-- executable_processor.py
|   |   |-- counts_processor.py
|   |   |-- ...
|   |
|   |-- aws_authentication.py
|
|-- csv/
|   |
|   |-- backends/
|   |
|   |-- theory/
|       |-- CSV_CP_Theory/
|       |-- CSV_Matter_Theory/
|        -- CSV_Vacuum_Theory/
|
|-- README.md           
```
## Module Overview

### neutrino_simulation/

Core physics simulation module responsible for constructing neutrino
oscillation parameters, PMNS mixing matrices, and parameterised quantum
circuits used throughout the simulation framework.

### execution_tools/

Backend execution utilities responsible for Amazon Braket submission,
ProgramSet generation, metadata creation, CSV output management, and
experiment tracking.

### job_submission/

High-level experiment orchestration layer which combines physics
construction and backend submission into a simplified
workflow for notebook execution.

### result_processing/

Post-processing pipeline for retrieving completed ProgramSet results,
converting measurement counts into neutrino flavour probabilities, and
generating processed probability CSV outputs.

### notebooks/

Interactive demonstration notebooks used for experiment execution and
analysis of both simulated and hardware-generated neutrino oscillation
results.

### csv/

Stores both backend-generated experimental data and theoretical reference
data used for comparison against quantum simulation results.

## Running an Experiment

Experiments are controlled through configuration dictionaries. 

Example CP violation configuration:

```python
config = {

    "mode": "cp",
    "L": L,
    "E": E,
    "delta_cp": np.radians(240)
}
```
Prepare experiment:

```python
experiment = prepare_experiment(
    config=config,
    num_qubits=2,
    initial_flavour=NeutrinoFlavour.MUON
)
```
Submit experiment:

```python
result = submit_experiment(
    experiment=experiment,
    device = braket_backend,
    shots = 1024,
    base_csv_directory = csv_path,
    program_name = "CPViolation"
)
```
The submission pipeline automatically:

1. Constructs oscillation parameters
2. Builds parameterised quantum circuits
3. Creates ProgramSet
4. Submits task to Amazon Braket
5. Monitors queue status
6. Estimates execution cost
7. Saves experiment metadata

## Metadata Output

Each submitted experiment automatically generates metadata CSV files.

Directory structure:
```
csv/backends/

    <backend_name>/

        CSV_Vacuum_Metadata/
        CSV_CP_Metadata/
        CSV_Matter_Metadata/
```
Example:
```
csv/backends/Cepheus-1-108Q/CSV_CP_Metadata/
```
Example metadata file:
```
jobmetadata_CPViolation_240.0Degrees_2Qubits_1024Shots.csv
```
Stored metadata includes:
```
Task_ID
Program_Name
Executable_Index
Backend
Parameter values
Cost
Date
Time
```

## Processing Completed Jobs

Once an Amazon Braket task has completed:
```python
process_experiment_results(

    mode = "cp",
    backend_name = "Cepheus-1-108Q",
    num_qubits = 2,
    shots_per_circuit = 1024,
    base_csv_directory = csv_path,
    delta_cp = np.radians(240),
    matter_potential = None
)
```
The processing pipeline automatically:
1. Loads experiment metadata
2. Retrieves completed Braket task results
3. Processes measurement counts
4. Computes flavour probabilities
5. Computes ensemble averages
6. Saves processed probability CSV files

## Measurement Processing

Measurement outcomes are mapped onto neutrino flavour states according to:
```
00 -> electron neutrino
01 -> muon neutrino
10 -> tau neutrino
11 -> redundant state
```

Processing workflow:

1. Extract counts for each 2-qubit subsystem
2. Compute raw probabilities
3. Remove redundant |11⟩ counts
4. Renormalise probabilities
5. Compute averages across all parallel experiments

## Parallel Experiment Architecture

The simulation framework supports multiple independent neutrino experiments running simultaneously within a single quantum circuit.

Each experiment uses:
```
2 qubits per experiment 
```
Total experiments:
```python
Number of experiments = Number of qubits / 2
```
Example scaling:
```
2 qubits   -> 1 experiment
10 qubits  -> 5 experiments
20 qubits  -> 10 experiments
100 qubits -> 50 experiments
```
Each two-qubit subsystem evolves independently (in the ideal case) while sharing the same circuit architecture 

## Output Structure

Processed probability files are automatically stored in:
```
csv/backends/

    <backend_name>/

        CSV_Vacuum_Probabilities/
        CSV_CP_Probabilities/
        CSV_Matter_Probabilities/
```
Example:
```
csv/backends/Cepheus-1-108Q/CSV_CP_Probabilities/
```
Example output:
```
Probabilities_CPViolation_240.0_2Qubits_1024Shots.csv
```

## Current Limitations

The current framework supports:
```
One circuit per ProgramSet
```
At present, multiple executables with different parameter bindings are fully supported, multiple independent circuits within a single ProgramSet are not yet supported in the result processing pipeline.

Current architecture:
```
ProgramSet
    -> One circuit
            -> Multiple parameter executables
```
Future versions will extend support for multi-program ProgramSets.

## Future Development

Planned improvements include:
- Full multi-circuit ProgramSet support
- IBM Quantum backend compatibility
- Automated plotting utilities
- Error mitigation workflows
- Statistical uncertainty analysis
- Benchmarking across quantum hardware platforms

## Typical Workflow
```
1. Configure simulation parameters

2. Construct neutrino oscillation circuit

3. Validate Locally

4. Submit ProgramSet to Amazon Braket

5. Save experiment metadata

6. Wait for hardware execution

7. Retrieve completed results

8. Process measurement counts

9. Compute flavour probabilities

10. Save processed probability CSV files

11. Compare against analytical predictions
```

## Research Context

This project was developed as part of research investigating applications of quantum computing, with particular focus on the simulation of quantum systems and neutrino oscillation dynamics.

The objective is to explore scalable quatum circuit implementations capable of reproducing analytical neutrino oscillation probabilities while evaluating performance on contemporary quantum hardware. 

## Author

Dominic D. O. Robinson

## Acknowledgements

This research project is being conducted under the supervision of Dr David M. Benoit, University of Hull.