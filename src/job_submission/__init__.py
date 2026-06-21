"""
experiment_runner

High-level execution interface for neutrino oscillation
simulations on Amazon Braket quantum hardware.

This package exposes simplified experiment execution functions
designed to minimise notebook complexity.
"""

from .runner import prepare_experiment, submit_experiment


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "prepare_experiment",
    "submit_experiment",
]