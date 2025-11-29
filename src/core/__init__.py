"""
Core modules for Work Time & Sleep Tracker

This package contains the core functionality modules:
- InputTracker: Monitors keyboard and mouse activity
- SleepDetector: Handles camera-based sleep detection and alerts
"""

from .input_tracker import InputTracker
from .sleep_detector import SleepDetector

__all__ = ['InputTracker', 'SleepDetector']