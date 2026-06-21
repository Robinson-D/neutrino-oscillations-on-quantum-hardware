"""
monitoring.py

Utilities for monitoring Amazon Braket quantum tasks
submitted during neutrino oscillation simulations.

This module provides helper functions for checking task
status, queue position, and retrieving commonly required
execution information after backend submission.
"""


# ---------------------------------------------------------------------------
# Task status checker
# ---------------------------------------------------------------------------
def get_task_status(task):
    """
    Retrieve current status of submitted quantum task.

    Parameters
    ----------
    task :
        Amazon Braket quantum task object.

    Returns
    -------
    str
        Current task status.

    Possible values include:

            CREATED
            QUEUED
            RUNNING
            COMPLETED
            FAILED
            CANCELLED
    """

    # ---------------------------------------------------------
    # Query current backend task status
    # ---------------------------------------------------------
    try:
        
        return task._status()
    
    except Exception:
        
        return "UNKNOWN"
    


# ---------------------------------------------------------------------------
# Queue position checker
# ---------------------------------------------------------------------------
def get_queue_position(task):
    """
    Retrieve current queue position of submitted quantum task.

    Background
    ----------
    When submitting jobs to physical quantum hardware,
    tasks are typically placed into a queue before execution.

    This function returns the current position of the task
    within the backend execution queue.

    Parameters
    ----------
    task :
        Amazon Braket quantum task object.

    Returns
    -------
    int or None

        Integer queue position if task is queued.

        None if queue position information is unavailable.
    """

    # ---------------------------------------------------------
    # Attempt to retrieve queue position
    #
    # Queue information may not always be available depending
    # on backend state or task status.
    # ---------------------------------------------------------
    try:

        queue_position = task.queue_position().queue_position

        return queue_position

    except Exception:

        return None


# ---------------------------------------------------------------------------
# Task identifier extractor
# ---------------------------------------------------------------------------
def get_task_id(task):
    """
    Retrieve task identifier associated with submitted
    Amazon Braket quantum task.

    Parameters
    ----------
    task :
        Amazon Braket quantum task object.

    Returns
    -------
    str
        Unique AWS task identifier.
    """

    # ---------------------------------------------------------
    # Extract AWS task identifier
    # ---------------------------------------------------------
    task_id = task.id

    return task_id


# ---------------------------------------------------------------------------
# Expose for import
# ---------------------------------------------------------------------------
__all__ = [
    "get_task_status",
    "get_queue_position",
    "get_task_id",
]