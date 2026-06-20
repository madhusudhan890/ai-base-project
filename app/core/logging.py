"""
app/core/logging.py
-------------------
Centralised logger factory.
All modules should call `get_logger(__name__)` instead of `logging.getLogger`.
"""

from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "info") -> None:
    """
    Configure the root logger once at application startup.
    Call this from the app factory before anything else logs.
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    
    # Configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    
    # Remove any existing handlers
    root_logger.handlers.clear()
    
    # Create the JSON formatter and StreamHandler
    from pythonjsonlogger import jsonlogger
    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S"
    )
    handler.setFormatter(formatter)
    
    # Add handler to root logger
    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """Return a named logger. Usage: logger = get_logger(__name__)"""
    return logging.getLogger(name)
