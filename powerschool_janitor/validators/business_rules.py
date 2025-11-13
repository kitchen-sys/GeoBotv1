"""
Cross-entity business rules validation.
"""

import pandas as pd
from typing import List, Dict
from ..schemas.common import ValidationIssue, IssueLevel


class BusinessRulesValidator:
    """
    Validates business rules across multiple data entities.
    Example: checking that enrollments reference valid students/courses.
    """

    def __init__(self):
        self.issues: List[ValidationIssue] = []

    def validate_referential_integrity(
        self,
        data: Dict[str, pd.DataFrame],
    ) -> List[ValidationIssue]:
        """
        Check referential integrity across datasets.

        Args:
            data: Dictionary of DataFrames (students, staff, courses, enrollments)

        Returns:
            List of validation issues
        """
        self.issues = []

        # Check enrollment references
        if "enrollments" in data and "students" in data:
            self._check_enrollment_student_refs(
                data["enrollments"], data["students"]
            )

        if "enrollments" in data and "courses" in data:
            self._check_enrollment_course_refs(
                data["enrollments"], data["courses"]
            )

        return self.issues

    def _check_enrollment_student_refs(
        self, enrollments: pd.DataFrame, students: pd.DataFrame
    ):
        """Check that all enrollments reference valid students."""
        if "student_number" not in enrollments.columns:
            return
        if "student_number" not in students.columns:
            return

        valid_students = set(students["student_number"].dropna())
        enrollment_students = set(enrollments["student_number"].dropna())

        orphaned = enrollment_students - valid_students

        for student_num in orphaned:
            count = len(enrollments[enrollments["student_number"] == student_num])
            self.issues.append(
                ValidationIssue(
                    level=IssueLevel.ERROR,
                    field="student_number",
                    message=f"Enrollment references non-existent student ({count} enrollments)",
                    original_value=student_num,
                    rule_id="orphaned_enrollment_student",
                )
            )

    def _check_enrollment_course_refs(
        self, enrollments: pd.DataFrame, courses: pd.DataFrame
    ):
        """Check that all enrollments reference valid courses."""
        if "course_number" not in enrollments.columns:
            return
        if "course_number" not in courses.columns:
            return

        valid_courses = set(courses["course_number"].dropna())
        enrollment_courses = set(enrollments["course_number"].dropna())

        orphaned = enrollment_courses - valid_courses

        for course_num in orphaned:
            count = len(enrollments[enrollments["course_number"] == course_num])
            self.issues.append(
                ValidationIssue(
                    level=IssueLevel.ERROR,
                    field="course_number",
                    message=f"Enrollment references non-existent course ({count} enrollments)",
                    original_value=course_num,
                    rule_id="orphaned_enrollment_course",
                )
            )
