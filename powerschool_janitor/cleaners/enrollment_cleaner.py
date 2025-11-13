"""
Enrollment-specific cleaning rules.
"""

import pandas as pd
from .base import BaseCleaner
from ..schemas.enrollment import Enrollment, EnrollmentRaw


class EnrollmentCleaner(BaseCleaner):
    """Cleaner for enrollment data."""

    def clean_enrollments(
        self, raw_data: pd.DataFrame
    ) -> tuple[pd.DataFrame, "CleaningResult"]:
        """Clean enrollment records."""
        self.result.records_processed = len(raw_data)
        cleaned_records = []

        for idx, row in raw_data.iterrows():
            record_id = f"{row.get('student_number', 'unknown')}_{row.get('course_number', 'unknown')}"
            row_dict = row.where(pd.notna(row), None).to_dict()

            cleaned = self.clean_record(
                raw_data=row_dict,
                raw_schema=EnrollmentRaw,
                clean_schema=Enrollment,
                record_id=record_id,
            )

            if cleaned:
                cleaned_records.append(cleaned.model_dump())

        if cleaned_records:
            cleaned_df = pd.DataFrame(cleaned_records)
        else:
            cleaned_df = pd.DataFrame()

        self.result.complete()
        return cleaned_df, self.result

    def pre_clean(self, data: dict) -> dict:
        """Apply enrollment-specific cleaning."""
        cleaned = data.copy()

        # Normalize dates
        for field in ["dateenrolled", "dateleft"]:
            if cleaned.get(field):
                cleaned[field] = self.normalize_date(cleaned[field])

        # Clean identifiers
        for field in ["student_number", "course_number", "section_number"]:
            if cleaned.get(field):
                cleaned[field] = self.clean_whitespace(str(cleaned[field]))

        return cleaned
