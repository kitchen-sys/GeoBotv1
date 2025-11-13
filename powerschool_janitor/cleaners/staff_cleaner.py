"""
Staff-specific cleaning rules.
"""

import pandas as pd
from .base import BaseCleaner
from ..schemas.staff import Staff, StaffRaw


class StaffCleaner(BaseCleaner):
    """Cleaner for staff data."""

    def clean_staff(self, raw_data: pd.DataFrame) -> tuple[pd.DataFrame, "CleaningResult"]:
        """Clean staff records."""
        self.result.records_processed = len(raw_data)
        cleaned_records = []

        for idx, row in raw_data.iterrows():
            record_id = str(row.get("teachernumber", f"row_{idx}"))
            row_dict = row.where(pd.notna(row), None).to_dict()

            cleaned = self.clean_record(
                raw_data=row_dict,
                raw_schema=StaffRaw,
                clean_schema=Staff,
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
        """Apply staff-specific cleaning."""
        cleaned = data.copy()

        # Clean names
        for field in ["first_name", "last_name"]:
            if cleaned.get(field):
                cleaned[field] = self.clean_whitespace(cleaned[field])

        # Normalize email
        if cleaned.get("email_addr"):
            cleaned["email_addr"] = self.normalize_email(cleaned["email_addr"])

        # Normalize dates
        if cleaned.get("hire_date"):
            cleaned["hire_date"] = self.normalize_date(cleaned["hire_date"])

        # Normalize status and schoolid
        if cleaned.get("status"):
            cleaned["status"] = self.to_int(cleaned["status"])

        if cleaned.get("schoolid"):
            cleaned["schoolid"] = self.to_int(cleaned["schoolid"])

        return cleaned
