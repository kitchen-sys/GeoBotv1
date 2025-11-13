"""
Base cleaner class with common cleaning utilities.
"""

from typing import Any, Optional, Type
from datetime import datetime, date
from pydantic import BaseModel, ValidationError
import re

from ..schemas.common import CleaningResult, IssueLevel


class BaseCleaner:
    """
    Base class for all data cleaners.
    Provides common cleaning utilities.
    """

    def __init__(self):
        self.result = CleaningResult()

    def clean_record(
        self,
        raw_data: dict,
        raw_schema: Type[BaseModel],
        clean_schema: Type[BaseModel],
        record_id: Optional[str] = None,
    ) -> Optional[BaseModel]:
        """
        Clean a single record using deterministic rules.

        Args:
            raw_data: Raw data dictionary
            raw_schema: Pydantic model for raw data (permissive)
            clean_schema: Pydantic model for clean data (strict)
            record_id: Optional record identifier for error reporting

        Returns:
            Cleaned record or None if cleaning failed critically
        """
        try:
            # Parse as raw (permissive)
            raw_record = raw_schema.model_validate(raw_data)

            # Pre-clean: Apply deterministic transformations
            cleaned_data = self.pre_clean(raw_record.model_dump())

            # Validate against clean schema
            try:
                clean_record = clean_schema.model_validate(cleaned_data)
                self.result.records_cleaned += 1
                return clean_record

            except ValidationError as e:
                # Log validation errors
                for error in e.errors():
                    field = ".".join(str(x) for x in error["loc"])
                    self.result.add_issue(
                        level=IssueLevel.ERROR,
                        field=field,
                        message=error["msg"],
                        original_value=raw_data.get(field),
                        record_id=record_id,
                        rule_id="validation_error",
                    )
                self.result.records_failed += 1
                return None

        except Exception as e:
            self.result.add_issue(
                level=IssueLevel.CRITICAL,
                field="*",
                message=f"Failed to process record: {str(e)}",
                record_id=record_id,
                rule_id="processing_error",
            )
            self.result.records_failed += 1
            return None

    def pre_clean(self, data: dict) -> dict:
        """
        Apply deterministic pre-cleaning transformations.
        Override this in subclasses for entity-specific cleaning.
        """
        return data

    # Common cleaning utilities

    @staticmethod
    def clean_whitespace(value: Optional[str]) -> Optional[str]:
        """Remove extra whitespace."""
        if value is None or not isinstance(value, str):
            return value
        return " ".join(value.split()).strip() or None

    @staticmethod
    def normalize_date(value: Optional[str]) -> Optional[str]:
        """
        Normalize date to YYYY-MM-DD format.
        Handles common PowerSchool date formats.
        """
        if not value or not isinstance(value, str):
            return None

        # Try common formats
        formats = [
            "%Y-%m-%d",  # 2024-01-15
            "%m/%d/%Y",  # 01/15/2024
            "%m-%d-%Y",  # 01-15-2024
            "%Y/%m/%d",  # 2024/01/15
            "%m/%d/%y",  # 01/15/24
            "%m-%d-%y",  # 01-15-24
        ]

        for fmt in formats:
            try:
                dt = datetime.strptime(value.strip(), fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue

        return None  # Could not parse

    @staticmethod
    def normalize_phone(value: Optional[str]) -> Optional[str]:
        """
        Normalize phone to 10-digit format.
        Returns None if invalid.
        """
        if not value or not isinstance(value, str):
            return None

        # Extract digits only
        digits = re.sub(r"\D", "", value)

        # Must be exactly 10 digits (US phones)
        if len(digits) != 10:
            return None

        return digits

    @staticmethod
    def normalize_email(value: Optional[str]) -> Optional[str]:
        """Normalize email to lowercase."""
        if not value or not isinstance(value, str):
            return None
        return value.strip().lower()

    @staticmethod
    def normalize_state(value: Optional[str]) -> Optional[str]:
        """Normalize state to 2-letter uppercase code."""
        if not value or not isinstance(value, str):
            return None

        cleaned = value.strip().upper()

        # If it's already 2 letters, return it
        if len(cleaned) == 2 and cleaned.isalpha():
            return cleaned

        # Could add state name -> code mapping here
        # For now, just return None if not 2 letters
        return None

    @staticmethod
    def normalize_zip(value: Optional[str]) -> Optional[str]:
        """Normalize ZIP code to 5 or 9 digit format."""
        if not value or not isinstance(value, str):
            return None

        # Extract digits only
        digits = re.sub(r"\D", "", value)

        # 5-digit ZIP
        if len(digits) == 5:
            return digits

        # 9-digit ZIP
        if len(digits) == 9:
            return f"{digits[:5]}-{digits[5:]}"

        return None

    @staticmethod
    def to_int(value: Any) -> Optional[int]:
        """Safely convert to int."""
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def to_float(value: Any) -> Optional[float]:
        """Safely convert to float."""
        if value is None:
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None
