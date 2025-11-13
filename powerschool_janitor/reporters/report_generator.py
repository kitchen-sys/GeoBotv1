"""
Generate human-readable data cleaning reports.
"""

from typing import List, Optional
from datetime import datetime
from pathlib import Path
from ..schemas.common import CleaningResult, ValidationIssue, IssueLevel


class ReportGenerator:
    """
    Generate markdown reports from cleaning results.
    Privacy-first: no PII in reports by default.
    """

    def __init__(self, include_record_ids: bool = False):
        """
        Initialize report generator.

        Args:
            include_record_ids: Include sanitized record IDs in reports (default: False)
        """
        self.include_record_ids = include_record_ids

    def generate_markdown(
        self,
        result: CleaningResult,
        title: str = "Data Cleaning Report",
        additional_context: Optional[str] = None,
    ) -> str:
        """
        Generate a markdown report from cleaning results.

        Args:
            result: CleaningResult object
            title: Report title
            additional_context: Optional additional text (e.g., LLM explanation)

        Returns:
            Markdown-formatted report
        """
        report_lines = []

        # Header
        report_lines.append(f"# {title}\n")
        report_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report_lines.append("---\n")

        # Summary
        report_lines.append("## Summary\n")
        report_lines.append(f"- **Records Processed:** {result.records_processed}")
        report_lines.append(f"- **Records Cleaned:** {result.records_cleaned}")
        report_lines.append(f"- **Records Failed:** {result.records_failed}")
        report_lines.append(f"- **Success Rate:** {self._success_rate(result):.1f}%\n")

        if result.started_at and result.completed_at:
            duration = (result.completed_at - result.started_at).total_seconds()
            report_lines.append(f"- **Processing Time:** {duration:.2f}s\n")

        # Issue breakdown
        report_lines.append("## Issues Breakdown\n")
        report_lines.append(f"- 🔴 **Critical:** {self._count_by_level(result.issues, IssueLevel.CRITICAL)}")
        report_lines.append(f"- ⚠️  **Errors:** {self._count_by_level(result.issues, IssueLevel.ERROR)}")
        report_lines.append(f"- ⚡ **Warnings:** {self._count_by_level(result.issues, IssueLevel.WARNING)}")
        report_lines.append(f"- ℹ️  **Info:** {self._count_by_level(result.issues, IssueLevel.INFO)}\n")

        # Group issues by type
        if result.issues:
            report_lines.append("## Detailed Issues\n")

            # Group by level
            for level in [IssueLevel.CRITICAL, IssueLevel.ERROR, IssueLevel.WARNING, IssueLevel.INFO]:
                level_issues = [i for i in result.issues if i.level == level]
                if level_issues:
                    report_lines.append(f"### {level.value.upper()} ({len(level_issues)})\n")

                    # Group by field
                    by_field = self._group_by_field(level_issues)

                    for field, issues in by_field.items():
                        report_lines.append(f"#### Field: `{field}`\n")

                        # Group by message
                        by_message = self._group_by_message(issues)

                        for message, issue_list in by_message.items():
                            count = len(issue_list)
                            report_lines.append(f"- **{message}** ({count} occurrence{'s' if count > 1 else ''})")

                            # Show example values (privacy-safe)
                            if issue_list[0].original_value is not None and count <= 5:
                                examples = [i.original_value for i in issue_list[:3]]
                                report_lines.append(f"  - Examples: `{examples}`")

                            if issue_list[0].suggested_value is not None:
                                report_lines.append(f"  - Suggested: `{issue_list[0].suggested_value}`")

                            # Optionally include record IDs (sanitized)
                            if self.include_record_ids and count <= 10:
                                record_ids = [i.record_id for i in issue_list if i.record_id][:10]
                                if record_ids:
                                    report_lines.append(f"  - Records: {', '.join(record_ids)}")

                        report_lines.append("")

        # Additional context (e.g., LLM explanation)
        if additional_context:
            report_lines.append("## AI Analysis\n")
            report_lines.append(additional_context)
            report_lines.append("")

        # Recommendations
        if result.errors_count > 0:
            report_lines.append("## Recommendations\n")
            report_lines.append("⚠️  **Action Required:** Critical errors and errors should be fixed before importing data.\n")

            if result.records_failed > result.records_processed * 0.1:
                report_lines.append("⚠️  **High Failure Rate:** More than 10% of records failed. Review source data quality.\n")

        return "\n".join(report_lines)

    def save_report(
        self,
        result: CleaningResult,
        output_path: str | Path,
        title: str = "Data Cleaning Report",
        additional_context: Optional[str] = None,
    ) -> Path:
        """
        Generate and save a markdown report.

        Args:
            result: CleaningResult object
            output_path: Path to save report
            title: Report title
            additional_context: Optional additional context

        Returns:
            Path to saved report
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        markdown = self.generate_markdown(result, title, additional_context)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(markdown)

        return output_path

    @staticmethod
    def _success_rate(result: CleaningResult) -> float:
        """Calculate success rate percentage."""
        if result.records_processed == 0:
            return 0.0
        return (result.records_cleaned / result.records_processed) * 100

    @staticmethod
    def _count_by_level(issues: List[ValidationIssue], level: IssueLevel) -> int:
        """Count issues by level."""
        return len([i for i in issues if i.level == level])

    @staticmethod
    def _group_by_field(issues: List[ValidationIssue]) -> dict:
        """Group issues by field name."""
        grouped = {}
        for issue in issues:
            if issue.field not in grouped:
                grouped[issue.field] = []
            grouped[issue.field].append(issue)
        return grouped

    @staticmethod
    def _group_by_message(issues: List[ValidationIssue]) -> dict:
        """Group issues by message."""
        grouped = {}
        for issue in issues:
            if issue.message not in grouped:
                grouped[issue.message] = []
            grouped[issue.message].append(issue)
        return grouped
