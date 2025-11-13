"""
Student-specific validation rules.
"""

import pandas as pd
from datetime import datetime, date
from typing import List
from ..schemas.common import ValidationIssue, IssueLevel


class StudentValidator:
    """Validates student data against business rules."""

    def __init__(self):
        self.issues: List[ValidationIssue] = []

    def validate_dataframe(self, df: pd.DataFrame) -> List[ValidationIssue]:
        """
        Run all validation checks on a student DataFrame.

        Args:
            df: Cleaned student data

        Returns:
            List of validation issues found
        """
        self.issues = []

        self._check_required_fields(df)
        self._check_age_ranges(df)
        self._check_grade_consistency(df)
        self._check_enrollment_dates(df)
        self._check_duplicates(df)

        return self.issues

    def _check_required_fields(self, df: pd.DataFrame):
        """Check that required fields are present and non-empty."""
        required = ["student_number", "first_name", "last_name"]

        for field in required:
            if field not in df.columns:
                self.issues.append(
                    ValidationIssue(
                        level=IssueLevel.CRITICAL,
                        field=field,
                        message=f"Required field missing from dataset",
                        rule_id="required_field",
                    )
                )
                continue

            # Check for empty values
            empty_mask = df[field].isna() | (df[field] == "")
            if empty_mask.any():
                count = empty_mask.sum()
                self.issues.append(
                    ValidationIssue(
                        level=IssueLevel.ERROR,
                        field=field,
                        message=f"Required field is empty in {count} records",
                        rule_id="required_field_empty",
                    )
                )

    def _check_age_ranges(self, df: pd.DataFrame):
        """Check that student ages are reasonable."""
        if "dob" not in df.columns:
            return

        today = date.today()

        for idx, row in df.iterrows():
            if pd.isna(row.get("dob")):
                continue

            try:
                dob = pd.to_datetime(row["dob"]).date()
                age = (today - dob).days // 365

                # Reasonable age range for K-12: 4-20 years
                if age < 4 or age > 20:
                    self.issues.append(
                        ValidationIssue(
                            level=IssueLevel.WARNING,
                            field="dob",
                            message=f"Student age ({age}) outside typical K-12 range (4-20)",
                            original_value=str(dob),
                            record_id=str(row.get("student_number")),
                            rule_id="age_range",
                        )
                    )

                # Future DOB is always wrong
                if dob > today:
                    self.issues.append(
                        ValidationIssue(
                            level=IssueLevel.ERROR,
                            field="dob",
                            message="Date of birth is in the future",
                            original_value=str(dob),
                            record_id=str(row.get("student_number")),
                            rule_id="future_dob",
                        )
                    )

            except (ValueError, TypeError):
                # Already caught by schema validation
                pass

    def _check_grade_consistency(self, df: pd.DataFrame):
        """Check grade level consistency with age."""
        if "dob" not in df.columns or "grade_level" not in df.columns:
            return

        today = date.today()

        for idx, row in df.iterrows():
            if pd.isna(row.get("dob")) or pd.isna(row.get("grade_level")):
                continue

            try:
                dob = pd.to_datetime(row["dob"]).date()
                age = (today - dob).days // 365
                grade = int(row["grade_level"])

                # Typical age-grade relationship (with 2-year tolerance)
                # Kindergarten (0) = ~5 years, 1st grade = ~6, etc.
                expected_age = grade + 5
                tolerance = 2

                if abs(age - expected_age) > tolerance:
                    self.issues.append(
                        ValidationIssue(
                            level=IssueLevel.WARNING,
                            field="grade_level",
                            message=f"Grade {grade} inconsistent with age {age} (expected ~{expected_age}±{tolerance})",
                            original_value=grade,
                            record_id=str(row.get("student_number")),
                            rule_id="grade_age_mismatch",
                        )
                    )

            except (ValueError, TypeError):
                pass

    def _check_enrollment_dates(self, df: pd.DataFrame):
        """Check enrollment date logic."""
        if "entrydate" not in df.columns:
            return

        today = date.today()

        for idx, row in df.iterrows():
            if pd.isna(row.get("entrydate")):
                continue

            try:
                entry_date = pd.to_datetime(row["entrydate"]).date()

                # Entry date in future (unless pre-enrolled)
                if entry_date > today and row.get("enroll_status") != 2:
                    self.issues.append(
                        ValidationIssue(
                            level=IssueLevel.WARNING,
                            field="entrydate",
                            message="Entry date is in the future but status is not pre-enrolled",
                            original_value=str(entry_date),
                            record_id=str(row.get("student_number")),
                            rule_id="future_entry_date",
                        )
                    )

                # Exit date before entry date
                if not pd.isna(row.get("exitdate")):
                    exit_date = pd.to_datetime(row["exitdate"]).date()
                    if exit_date < entry_date:
                        self.issues.append(
                            ValidationIssue(
                                level=IssueLevel.ERROR,
                                field="exitdate",
                                message="Exit date is before entry date",
                                original_value=f"entry={entry_date}, exit={exit_date}",
                                record_id=str(row.get("student_number")),
                                rule_id="exit_before_entry",
                            )
                        )

            except (ValueError, TypeError):
                pass

    def _check_duplicates(self, df: pd.DataFrame):
        """Check for duplicate student numbers."""
        if "student_number" not in df.columns:
            return

        duplicates = df[df.duplicated(subset=["student_number"], keep=False)]

        if not duplicates.empty:
            for student_num in duplicates["student_number"].unique():
                count = len(df[df["student_number"] == student_num])
                self.issues.append(
                    ValidationIssue(
                        level=IssueLevel.CRITICAL,
                        field="student_number",
                        message=f"Duplicate student number found {count} times",
                        original_value=student_num,
                        record_id=str(student_num),
                        rule_id="duplicate_id",
                    )
                )
