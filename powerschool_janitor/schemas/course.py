"""
Course data schemas.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict


class CourseRaw(BaseModel):
    """Raw course record from PowerSchool."""

    model_config = ConfigDict(extra="allow")

    course_number: Optional[str] = None
    course_name: Optional[str] = None
    credit_hours: Optional[str] = None
    sched_department: Optional[str] = None
    grade_level: Optional[str] = None


class Course(BaseModel):
    """Clean, validated course record."""

    course_number: str = Field(..., description="Unique course number")
    course_name: str = Field(..., min_length=1, max_length=200)
    credit_hours: Optional[float] = Field(None, ge=0, le=10)
    sched_department: Optional[str] = Field(None, max_length=100)
    grade_level: Optional[str] = Field(None, description="e.g., '9-12' or '10'")

    @field_validator("course_number")
    @classmethod
    def uppercase_course_number(cls, v: str) -> str:
        """Uppercase course numbers for consistency."""
        return v.upper().strip()

    @field_validator("course_name")
    @classmethod
    def clean_course_name(cls, v: str) -> str:
        """Clean course name."""
        return " ".join(v.split()).title()
