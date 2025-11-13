"""
Staff data schemas.
"""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator, ConfigDict


class StaffRaw(BaseModel):
    """Raw staff record from PowerSchool."""

    model_config = ConfigDict(extra="allow")

    teachernumber: Optional[str] = None
    last_name: Optional[str] = None
    first_name: Optional[str] = None
    email_addr: Optional[str] = None
    status: Optional[str] = None
    hire_date: Optional[str] = None
    schoolid: Optional[str] = None


class Staff(BaseModel):
    """Clean, validated staff record."""

    # Required
    teachernumber: str = Field(..., description="Staff/teacher ID")
    last_name: str = Field(..., min_length=1, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=100)

    # Optional
    email_addr: Optional[EmailStr] = None
    status: Optional[int] = Field(None, description="1=Active, 2=Inactive, 3=Pre-start")
    hire_date: Optional[date] = None
    schoolid: Optional[int] = None

    @field_validator("last_name", "first_name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        """Clean name fields."""
        return " ".join(v.split()).title()

    def is_active(self) -> bool:
        """Check if staff member is active."""
        return self.status == 1

    def full_name(self) -> str:
        """Get full name."""
        return f"{self.first_name} {self.last_name}"
