"""
Student data schemas.
"""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator, ConfigDict
import re


class StudentRaw(BaseModel):
    """Raw student record as it comes from PowerSchool (permissive)."""

    model_config = ConfigDict(extra="allow")  # Allow extra fields

    student_number: Optional[str] = None
    state_studentnumber: Optional[str] = None
    last_name: Optional[str] = None
    first_name: Optional[str] = None
    middle_name: Optional[str] = None
    dob: Optional[str] = None  # May be string in various formats
    grade_level: Optional[str] = None  # May be numeric or string
    gender: Optional[str] = None
    home_phone: Optional[str] = None
    student_email: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    enroll_status: Optional[str] = None
    entrydate: Optional[str] = None
    exitdate: Optional[str] = None


class Student(BaseModel):
    """
    Clean, validated student record.
    This is what we expect after cleaning.
    """

    # Required fields
    student_number: str = Field(..., description="Local student ID")
    last_name: str = Field(..., min_length=1, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=100)

    # Optional but important
    state_studentnumber: Optional[str] = Field(None, description="State student ID")
    middle_name: Optional[str] = Field(None, max_length=100)
    dob: Optional[date] = Field(None, description="Date of birth")
    grade_level: Optional[int] = Field(None, ge=-1, le=12, description="-1=Pre-K, 0=K, 1-12=Grades")

    # Demographics
    gender: Optional[str] = Field(None, pattern="^(M|F|X)$", description="M, F, or X")

    # Contact info
    home_phone: Optional[str] = Field(None, description="10-digit phone")
    student_email: Optional[EmailStr] = None

    # Address
    street: Optional[str] = Field(None, max_length=200)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, pattern="^[A-Z]{2}$", description="Two-letter state code")
    zip: Optional[str] = Field(None, pattern="^\\d{5}(-\\d{4})?$", description="5 or 9 digit ZIP")

    # Enrollment
    enroll_status: Optional[int] = Field(None, description="0=Active, 1=Inactive, 2=Pre-enrolled, 3=Graduated")
    entrydate: Optional[date] = None
    exitdate: Optional[date] = None

    @field_validator("last_name", "first_name", "middle_name")
    @classmethod
    def clean_name(cls, v: Optional[str]) -> Optional[str]:
        """Clean name fields: title case, no extra spaces."""
        if v is None:
            return None
        # Remove extra spaces and title case
        cleaned = " ".join(v.split()).title()
        return cleaned if cleaned else None

    @field_validator("state")
    @classmethod
    def uppercase_state(cls, v: Optional[str]) -> Optional[str]:
        """Ensure state is uppercase."""
        if v is None:
            return None
        return v.upper()

    @field_validator("home_phone")
    @classmethod
    def clean_phone(cls, v: Optional[str]) -> Optional[str]:
        """
        Clean phone number to 10-digit format.
        Accepts: (555) 555-5555, 555-555-5555, 5555555555
        Returns: 5555555555
        """
        if v is None:
            return None

        # Remove all non-digit characters
        digits = re.sub(r"\D", "", v)

        # Must be exactly 10 digits
        if len(digits) != 10:
            raise ValueError(f"Phone must be 10 digits, got {len(digits)}")

        return digits

    def is_active(self) -> bool:
        """Check if student is currently enrolled."""
        return self.enroll_status == 0

    def full_name(self) -> str:
        """Get full name."""
        parts = [self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        parts.append(self.last_name)
        return " ".join(parts)
