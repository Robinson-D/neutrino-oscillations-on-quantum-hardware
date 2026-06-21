"""
Utilities for processing completed neutrino oscillation
simulation results returned from Amazon Braket.

This package provides tools for:

    - retrieving completed ProgramSet results
    - processing raw measurement counts
    - constructing probability CSV files
    - loading experiment metadata
    - computing ensemble-average probabilities
    - running full result post-processing pipelines
"""

# ---------------------------------------------------------
# Measurement count processing
# ---------------------------------------------------------
from .counts_processor import process_counts

# ---------------------------------------------------------
# Ensemble probability averaging
# ---------------------------------------------------------
from .averages import (
    compute_averages,
    append_average_probabilities,
)

# ---------------------------------------------------------
# Result retrieval from Amazon Braket
# ---------------------------------------------------------
from .result_retriever import (
    retrieve_programset_results,
)

# ---------------------------------------------------------
# CSV construction utilities
# ---------------------------------------------------------
from .csv_builder import (
    build_probability_csv_header,
)

# ---------------------------------------------------------
# Metadata loading utilities
# ---------------------------------------------------------
from .metadata_loader import (
    load_experiment_metadata,
)

# ---------------------------------------------------------
# Individual executable processing
# ---------------------------------------------------------
from .executable_processor import (
    process_single_executable,
)

# ---------------------------------------------------------
# Main result processing pipeline
# ---------------------------------------------------------
from .result_processor import (
    process_experiment_results,
)

# ---------------------------------------------------------
# Expose public API
# ---------------------------------------------------------
__all__ = [

    # Count processing
    "process_counts",

    # Averages
    "compute_averages",
    "append_average_probabilities",

    # Result retrieval
    "retrieve_programset_results",

    # CSV utilities
    "build_probability_csv_header",

    # Metadata loading
    "load_experiment_metadata",

    # Executable processing
    "process_single_executable",

    # Main pipeline
    "process_experiment_results",
]