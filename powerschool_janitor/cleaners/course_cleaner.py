"""
Course-specific cleaning rules.
"""

import pandas as pd
from .base import BaseCleaner
from ..schemas.course import Course, CourseRaw


class CourseCleaner(BaseCleaner):
    """Cleaner for course data."""

    def clean_courses(self, raw_data: pd.DataFrame) -> tuple[pd.DataFrame, "CleaningResult"]:
        """Clean course records."""
        self.result.records_processed = len(raw_data)
        cleaned_records = []

        for idx, row in raw_data.iterrows():
            record_id = str(row.get("course_number", f"row_{idx}"))
            row_dict = row.where(pd.notna(row), None).to_dict()

            cleaned = self.clean_record(
                raw_data=row_dict,
                raw_schema=CourseRaw,
                clean_schema=Course,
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
        """Apply course-specific cleaning."""
        cleaned = data.copy()

        # Clean course number (uppercase, trim)
        if cleaned.get("course_number"):
            cleaned["course_number"] = self.clean_whitespace(
                str(cleaned["course_number"])
            ).upper()

        # Clean course name
        if cleaned.get("course_name"):
            cleaned["course_name"] = self.clean_whitespace(cleaned["course_name"])

        # Normalize credit hours
        if cleaned.get("credit_hours"):
            cleaned["credit_hours"] = self.to_float(cleaned["credit_hours"])

        return cleaned
