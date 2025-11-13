"""
Enrollment (student-course relationship) schemas.
"""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class EnrollmentRaw(BaseModel):
    """Raw enrollment record from PowerSchool."""

    model_config = ConfigDict(extra="allow")

    student_number: Optional[str] = None
    course_number: Optional[str] = None
    section_number: Optional[str] = None
    dateenrolled: Optional[str] = None
    dateleft: Optional[str] = None
    grade: Optional[str] = None


class Enrollment(BaseModel):
    """Clean, validated enrollment record."""

    student_number: str = Field(..., description="Student ID")
    course_number: str = Field(..., description="Course number")
    section_number: str = Field(..., description="Section number")
    dateenrolled: date = Field(..., description="Enrollment start date")
    dateleft: Optional[date] = Field(None, description="Enrollment end date")
    grade: Optional[str] = Field(None, max_length=5, description="Final grade")

    def is_active(self) -> bool:
        """Check if enrollment is currently active."""
        return self.dateleft is None
