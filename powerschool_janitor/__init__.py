"""
PowerSchool Data Janitor Agent.

A privacy-first, deterministic data cleaning agent for PowerSchool SIS.
"""

from .agent import JanitorAgent
from .schemas import (
    Student,
    Staff,
    Course,
    Enrollment,
    CleaningResult,
    ValidationIssue,
    IssueLevel,
)

__version__ = "0.1.0"

__all__ = [
    "JanitorAgent",
    "Student",
    "Staff",
    "Course",
    "Enrollment",
    "CleaningResult",
    "ValidationIssue",
    "IssueLevel",
]
