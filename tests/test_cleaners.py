"""
Tests for data cleaners.
"""

import pytest
import pandas as pd
from powerschool_janitor.cleaners import StudentCleaner, BaseCleaner


class TestBaseCleaner:
    """Test base cleaner utilities."""

    def test_clean_whitespace(self):
        cleaner = BaseCleaner()
        assert cleaner.clean_whitespace("  hello  world  ") == "hello world"
        assert cleaner.clean_whitespace("no-spaces") == "no-spaces"
        assert cleaner.clean_whitespace(None) is None

    def test_normalize_phone(self):
        cleaner = BaseCleaner()

        # Valid formats
        assert cleaner.normalize_phone("(555) 555-1234") == "5555551234"
        assert cleaner.normalize_phone("555-555-5678") == "5555555678"
        assert cleaner.normalize_phone("555.555.9999") == "5555559999"
        assert cleaner.normalize_phone("5555551234") == "5555551234"

        # Invalid
        assert cleaner.normalize_phone("123") is None
        assert cleaner.normalize_phone("not a phone") is None
        assert cleaner.normalize_phone(None) is None

    def test_normalize_date(self):
        cleaner = BaseCleaner()

        # Various formats
        assert cleaner.normalize_date("01/15/2024") == "2024-01-15"
        assert cleaner.normalize_date("2024-01-15") == "2024-01-15"
        assert cleaner.normalize_date("01-15-2024") == "2024-01-15"
        assert cleaner.normalize_date("2024/01/15") == "2024-01-15"

        # Invalid
        assert cleaner.normalize_date("not a date") is None
        assert cleaner.normalize_date(None) is None

    def test_normalize_email(self):
        cleaner = BaseCleaner()
        assert cleaner.normalize_email("TEST@EXAMPLE.COM") == "test@example.com"
        assert cleaner.normalize_email("  test@example.com  ") == "test@example.com"
        assert cleaner.normalize_email(None) is None

    def test_normalize_state(self):
        cleaner = BaseCleaner()
        assert cleaner.normalize_state("ca") == "CA"
        assert cleaner.normalize_state("CA") == "CA"
        assert cleaner.normalize_state("  ny  ") == "NY"
        assert cleaner.normalize_state("California") is None  # Full name not supported
        assert cleaner.normalize_state(None) is None

    def test_normalize_zip(self):
        cleaner = BaseCleaner()
        assert cleaner.normalize_zip("12345") == "12345"
        assert cleaner.normalize_zip("123456789") == "12345-6789"
        assert cleaner.normalize_zip("12345-6789") == "12345-6789"
        assert cleaner.normalize_zip("1234") is None
        assert cleaner.normalize_zip(None) is None


class TestStudentCleaner:
    """Test student-specific cleaning."""

    def test_clean_students_basic(self):
        """Test basic student cleaning."""
        cleaner = StudentCleaner()

        raw_data = pd.DataFrame([
            {
                "student_number": "12345",
                "first_name": "JOHN",
                "last_name": "SMITH",
                "dob": "01/15/2010",
                "grade_level": "8",
                "home_phone": "(555) 555-1234",
                "student_email": "JOHN.SMITH@SCHOOL.EDU",
                "state": "ca",
                "zip": "12345",
            }
        ])

        cleaned_df, result = cleaner.clean_students(raw_data)

        assert result.records_processed == 1
        assert result.records_cleaned == 1
        assert result.records_failed == 0

        # Check cleaning
        row = cleaned_df.iloc[0]
        assert row["first_name"] == "John"
        assert row["last_name"] == "Smith"
        assert row["dob"] == "2010-01-15"
        assert row["grade_level"] == 8
        assert row["home_phone"] == "5555551234"
        assert row["student_email"] == "john.smith@school.edu"
        assert row["state"] == "CA"
        assert row["zip"] == "12345"

    def test_clean_students_missing_required(self):
        """Test handling of missing required fields."""
        cleaner = StudentCleaner()

        raw_data = pd.DataFrame([
            {
                "student_number": None,  # Missing required field
                "first_name": "John",
                "last_name": "Smith",
            }
        ])

        cleaned_df, result = cleaner.clean_students(raw_data)

        assert result.records_processed == 1
        assert result.records_failed == 1
        assert len(result.issues) > 0

    def test_clean_students_invalid_phone(self):
        """Test handling of invalid phone numbers."""
        cleaner = StudentCleaner()

        raw_data = pd.DataFrame([
            {
                "student_number": "12345",
                "first_name": "John",
                "last_name": "Smith",
                "home_phone": "123",  # Invalid phone
            }
        ])

        cleaned_df, result = cleaner.clean_students(raw_data)

        # Should still clean the record, but log a warning
        assert result.records_processed == 1
        # Phone warning should be logged
        phone_issues = [i for i in result.issues if i.field == "home_phone"]
        assert len(phone_issues) > 0


def test_integration_example_data():
    """Test cleaning the example data file."""
    from pathlib import Path
    from powerschool_janitor.extractors import CSVExtractor

    example_file = Path(__file__).parent.parent / "examples" / "sample_students_raw.csv"

    if not example_file.exists():
        pytest.skip("Example data not found")

    extractor = CSVExtractor()
    raw_df = extractor.extract(example_file)

    cleaner = StudentCleaner()
    cleaned_df, result = cleaner.clean_students(raw_df)

    # Should process all records
    assert result.records_processed == len(raw_df)

    # Most should clean successfully
    assert result.records_cleaned >= result.records_processed * 0.7

    # Should find some issues
    assert len(result.issues) > 0
