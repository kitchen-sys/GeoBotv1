"""
Common schemas and enums used across the janitor.
"""

from enum import Enum
from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field


class IssueLevel(str, Enum):
    """Severity levels for validation issues."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationIssue(BaseModel):
    """A single data quality issue found during cleaning/validation."""

    level: IssueLevel
    field: str
    message: str
    original_value: Optional[Any] = None
    suggested_value: Optional[Any] = None
    record_id: Optional[str] = None
    rule_id: Optional[str] = None

    def __str__(self) -> str:
        parts = [f"[{self.level.value.upper()}]"]
        if self.record_id:
            parts.append(f"Record {self.record_id}")
        parts.append(f"{self.field}: {self.message}")
        if self.original_value is not None:
            parts.append(f"(was: {self.original_value})")
        if self.suggested_value is not None:
            parts.append(f"(suggest: {self.suggested_value})")
        return " ".join(parts)


class CleaningResult(BaseModel):
    """Result of a cleaning operation."""

    records_processed: int = 0
    records_cleaned: int = 0
    records_failed: int = 0
    issues: List[ValidationIssue] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    @property
    def issues_count(self) -> int:
        return len(self.issues)

    @property
    def errors_count(self) -> int:
        return len([i for i in self.issues if i.level in (IssueLevel.ERROR, IssueLevel.CRITICAL)])

    @property
    def warnings_count(self) -> int:
        return len([i for i in self.issues if i.level == IssueLevel.WARNING])

    def add_issue(
        self,
        level: IssueLevel,
        field: str,
        message: str,
        original_value: Any = None,
        suggested_value: Any = None,
        record_id: str = None,
        rule_id: str = None,
    ):
        """Add a validation issue to the result."""
        self.issues.append(
            ValidationIssue(
                level=level,
                field=field,
                message=message,
                original_value=original_value,
                suggested_value=suggested_value,
                record_id=record_id,
                rule_id=rule_id,
            )
        )

    def complete(self):
        """Mark the cleaning as completed."""
        self.completed_at = datetime.now()

    def summary(self) -> str:
        """Get a human-readable summary."""
        duration = (self.completed_at or datetime.now()) - self.started_at
        return (
            f"Processed {self.records_processed} records in {duration.total_seconds():.2f}s\n"
            f"✓ Cleaned: {self.records_cleaned}\n"
            f"✗ Failed: {self.records_failed}\n"
            f"Issues: {self.errors_count} errors, {self.warnings_count} warnings"
        )


class Address(BaseModel):
    """Standard address schema."""

    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None

    def is_complete(self) -> bool:
        """Check if address has all required fields."""
        return all([self.street, self.city, self.state, self.zip_code])
