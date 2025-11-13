"""
Privacy-safe LLM integration for generating explanations.
NEVER sends raw PII to the LLM - only patterns and anonymized examples.
"""

import os
from typing import Optional, List
from ..schemas.common import CleaningResult, ValidationIssue


class LLMExplainer:
    """
    Use Claude to generate human-readable explanations of data issues.
    Privacy-first: only sends sanitized patterns, never raw PII.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LLM explainer.

        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.client = None

        if self.api_key:
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
            except ImportError:
                print("⚠ anthropic package not installed. LLM explanations disabled.")
                print("  Install with: pip install anthropic")

    def is_available(self) -> bool:
        """Check if LLM explanations are available."""
        return self.client is not None

    def explain_issues(
        self,
        result: CleaningResult,
        max_issues_to_explain: int = 20,
    ) -> Optional[str]:
        """
        Generate a human-readable explanation of data quality issues.

        PRIVACY NOTE: This method extracts patterns and anonymizes data
        before sending to the LLM. No raw PII is transmitted.

        Args:
            result: CleaningResult with issues
            max_issues_to_explain: Max number of issues to include

        Returns:
            Markdown-formatted explanation, or None if unavailable
        """
        if not self.is_available():
            return None

        if not result.issues:
            return "**Good news!** No data quality issues found. All records cleaned successfully."

        # Sanitize issues for LLM (remove PII)
        sanitized_summary = self._sanitize_issues(result.issues[:max_issues_to_explain])

        # Build prompt
        prompt = f"""You are a data quality expert helping a school district clean their PowerSchool student information system data.

I've run automated cleaning and validation on their data. Here's a summary of the issues found (all PII has been removed):

{sanitized_summary}

Please provide:
1. A brief, non-technical explanation of what these issues mean
2. Why these issues matter for school operations
3. Practical recommendations for fixing them at the source
4. Any patterns you notice that suggest systemic data entry problems

Keep it concise (3-4 paragraphs) and actionable for school administrators."""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}],
            )

            return response.content[0].text

        except Exception as e:
            print(f"⚠ LLM explanation failed: {e}")
            return None

    def _sanitize_issues(self, issues: List[ValidationIssue]) -> str:
        """
        Create a privacy-safe summary of issues.
        Removes all PII, keeps only patterns and counts.
        """
        lines = []

        # Group by field and message
        by_field = {}
        for issue in issues:
            key = (issue.level.value, issue.field, issue.message)
            if key not in by_field:
                by_field[key] = []
            by_field[key].append(issue)

        # Format summary
        for (level, field, message), issue_list in by_field.items():
            count = len(issue_list)
            lines.append(f"- [{level.upper()}] {field}: {message} ({count} occurrences)")

            # Add anonymized example if available
            if issue_list[0].original_value is not None:
                # Sanitize the value (remove anything that looks like PII)
                sanitized_value = self._sanitize_value(str(issue_list[0].original_value))
                if sanitized_value:
                    lines.append(f"  Example pattern: {sanitized_value}")

        return "\n".join(lines)

    @staticmethod
    def _sanitize_value(value: str) -> str:
        """
        Sanitize a value by describing its pattern rather than showing the actual value.
        This prevents sending PII to the LLM.
        """
        # For phone numbers, describe the format
        if any(c.isdigit() for c in value):
            digit_count = sum(1 for c in value if c.isdigit())
            if digit_count > 0:
                return f"<{digit_count} digits with formatting characters>"

        # For emails
        if "@" in value:
            return "<email address>"

        # For dates
        if any(sep in value for sep in ["/", "-"]) and any(c.isdigit() for c in value):
            return "<date in mixed format>"

        # For names (if it contains only letters and spaces)
        if value.replace(" ", "").isalpha():
            parts = value.split()
            return f"<{len(parts)} word name>"

        # Generic
        return f"<{len(value)} character string>"
