"""
Student-specific cleaning rules.
"""

from typing import List, Optional
import pandas as pd

from .base import BaseCleaner
from ..schemas.student import Student, StudentRaw
from ..schemas.common import IssueLevel


class StudentCleaner(BaseCleaner):
    """Cleaner for student data with PowerSchool-specific rules."""

    def clean_students(self, raw_data: pd.DataFrame) -> tuple[pd.DataFrame, "CleaningResult"]:
        """
        Clean a DataFrame of student records.

        Args:
            raw_data: Raw student data from PowerSchool

        Returns:
            Tuple of (cleaned DataFrame, CleaningResult)
        """
        self.result.records_processed = len(raw_data)
        cleaned_records = []

        for idx, row in raw_data.iterrows():
            record_id = str(row.get("student_number", f"row_{idx}"))

            # Convert row to dict, handling NaN values
            row_dict = row.where(pd.notna(row), None).to_dict()

            # Clean the record
            cleaned = self.clean_record(
                raw_data=row_dict,
                raw_schema=StudentRaw,
                clean_schema=Student,
                record_id=record_id,
            )

            if cleaned:
                cleaned_records.append(cleaned.model_dump())

        # Convert to DataFrame
        if cleaned_records:
            cleaned_df = pd.DataFrame(cleaned_records)
        else:
            cleaned_df = pd.DataFrame()

        self.result.complete()
        return cleaned_df, self.result

    def pre_clean(self, data: dict) -> dict:
        """
        Apply student-specific deterministic cleaning.
        This runs BEFORE Pydantic validation.
        """
        cleaned = data.copy()

        # Clean names
        for field in ["first_name", "last_name", "middle_name"]:
            if cleaned.get(field):
                cleaned[field] = self.clean_whitespace(cleaned[field])

        # Normalize dates
        for field in ["dob", "entrydate", "exitdate"]:
            if cleaned.get(field):
                cleaned[field] = self.normalize_date(cleaned[field])

        # Normalize phone
        if cleaned.get("home_phone"):
            cleaned["home_phone"] = self.normalize_phone(cleaned["home_phone"])
            if cleaned["home_phone"] is None:
                # Log issue but don't fail
                self.result.add_issue(
                    level=IssueLevel.WARNING,
                    field="home_phone",
                    message="Invalid phone number format",
                    original_value=data.get("home_phone"),
                    record_id=str(data.get("student_number", "unknown")),
                )

        # Normalize email
        if cleaned.get("student_email"):
            cleaned["student_email"] = self.normalize_email(cleaned["student_email"])

        # Normalize address
        if cleaned.get("state"):
            cleaned["state"] = self.normalize_state(cleaned["state"])

        if cleaned.get("zip"):
            cleaned["zip"] = self.normalize_zip(cleaned["zip"])

        # Normalize grade level
        if cleaned.get("grade_level"):
            cleaned["grade_level"] = self.to_int(cleaned["grade_level"])

        # Normalize enrollment status
        if cleaned.get("enroll_status"):
            cleaned["enroll_status"] = self.to_int(cleaned["enroll_status"])

        # Validate required fields early
        if not cleaned.get("student_number"):
            self.result.add_issue(
                level=IssueLevel.CRITICAL,
                field="student_number",
                message="Missing required field",
                record_id=str(data.get("student_number", "unknown")),
            )

        return cleaned

    def detect_duplicates(self, df: pd.DataFrame) -> List[dict]:
        """
        Detect duplicate students (deterministic check).

        Returns:
            List of duplicate groups
        """
        duplicates = []

        # Check for duplicate student numbers
        if "student_number" in df.columns:
            dup_mask = df.duplicated(subset=["student_number"], keep=False)
            if dup_mask.any():
                dup_groups = df[dup_mask].groupby("student_number")
                for student_num, group in dup_groups:
                    duplicates.append({
                        "type": "duplicate_student_number",
                        "student_number": student_num,
                        "count": len(group),
                        "records": group.index.tolist(),
                    })

        # Check for potential duplicates (same name + DOB)
        if all(col in df.columns for col in ["first_name", "last_name", "dob"]):
            dup_mask = df.duplicated(
                subset=["first_name", "last_name", "dob"], keep=False
            )
            if dup_mask.any():
                dup_groups = df[dup_mask].groupby(["first_name", "last_name", "dob"])
                for (first, last, dob), group in dup_groups:
                    duplicates.append({
                        "type": "potential_duplicate",
                        "name": f"{first} {last}",
                        "dob": dob,
                        "count": len(group),
                        "records": group.index.tolist(),
                    })

        return duplicates
