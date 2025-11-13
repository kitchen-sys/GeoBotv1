"""
Main JanitorAgent orchestrator.
Coordinates extraction, cleaning, validation, and reporting.
"""

import pandas as pd
from pathlib import Path
from typing import Optional, Literal
from datetime import datetime

from .extractors import CSVExtractor
from .cleaners import StudentCleaner, StaffCleaner, CourseCleaner, EnrollmentCleaner
from .validators import StudentValidator, BusinessRulesValidator
from .reporters import ReportGenerator, LLMExplainer
from .schemas import CleaningResult


DataType = Literal["students", "staff", "courses", "enrollments"]


class JanitorAgent:
    """
    Main orchestrator for PowerSchool data cleaning.

    Usage:
        agent = JanitorAgent()
        result = agent.clean_data("data/raw/students.csv", data_type="students")
        print(result.summary())
    """

    def __init__(
        self,
        use_llm_explanations: bool = False,
        anthropic_api_key: Optional[str] = None,
    ):
        """
        Initialize the janitor agent.

        Args:
            use_llm_explanations: Enable LLM-powered explanations (default: False)
            anthropic_api_key: Anthropic API key for LLM features
        """
        self.csv_extractor = CSVExtractor()
        self.report_generator = ReportGenerator(include_record_ids=True)

        # LLM explainer (optional)
        self.llm_explainer = None
        if use_llm_explanations:
            self.llm_explainer = LLMExplainer(api_key=anthropic_api_key)
            if not self.llm_explainer.is_available():
                print("⚠ LLM explanations requested but not available")

    def clean_data(
        self,
        input_path: str | Path,
        data_type: DataType,
        output_dir: Optional[str | Path] = None,
        generate_report: bool = True,
    ) -> CleaningResult:
        """
        Clean PowerSchool data from a CSV file.

        Args:
            input_path: Path to raw CSV file
            data_type: Type of data (students, staff, courses, enrollments)
            output_dir: Directory to save cleaned data and report (optional)
            generate_report: Generate markdown report (default: True)

        Returns:
            CleaningResult with issues and statistics
        """
        print(f"🧹 Starting data cleaning: {data_type}")
        print(f"📂 Input: {input_path}")

        # Extract data
        print("📥 Extracting data...")
        raw_df = self.csv_extractor.extract(input_path)
        print(f"   Loaded {len(raw_df)} records")

        # Clean based on type
        print("🧼 Cleaning data...")
        cleaned_df, result = self._clean_by_type(raw_df, data_type)
        print(f"   ✓ Cleaned: {result.records_cleaned}")
        print(f"   ✗ Failed: {result.records_failed}")

        # Validate
        print("✅ Validating data...")
        validation_issues = self._validate_by_type(cleaned_df, data_type)
        result.issues.extend(validation_issues)
        print(f"   Found {len(validation_issues)} validation issues")

        # Save outputs
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

            # Save cleaned data
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            clean_file = output_dir / f"{data_type}_clean_{timestamp}.csv"

            if not cleaned_df.empty:
                cleaned_df.to_csv(clean_file, index=False)
                print(f"💾 Saved clean data: {clean_file}")

            # Generate report
            if generate_report:
                report_file = output_dir / f"report_{data_type}_{timestamp}.md"

                # Optional LLM explanation
                llm_context = None
                if self.llm_explainer and self.llm_explainer.is_available():
                    print("🤖 Generating AI explanation...")
                    llm_context = self.llm_explainer.explain_issues(result)

                self.report_generator.save_report(
                    result,
                    report_file,
                    title=f"{data_type.title()} Data Cleaning Report",
                    additional_context=llm_context,
                )
                print(f"📄 Saved report: {report_file}")

        print("\n" + result.summary())
        return result

    def clean_multiple(
        self,
        input_files: dict[DataType, str | Path],
        output_dir: Optional[str | Path] = None,
    ) -> dict[DataType, CleaningResult]:
        """
        Clean multiple data files.

        Args:
            input_files: Dictionary mapping data types to file paths
            output_dir: Output directory for all cleaned data

        Returns:
            Dictionary mapping data types to CleaningResults
        """
        results = {}

        for data_type, input_path in input_files.items():
            print(f"\n{'='*60}")
            try:
                result = self.clean_data(input_path, data_type, output_dir)
                results[data_type] = result
            except Exception as e:
                print(f"❌ Failed to clean {data_type}: {e}")
                continue

        # Cross-entity validation
        if len(results) > 1 and output_dir:
            print(f"\n{'='*60}")
            print("🔗 Running cross-entity validation...")

            validator = BusinessRulesValidator()
            data_dict = {}

            # Load cleaned data for validation
            for data_type, result in results.items():
                # Find the most recent clean file
                output_dir = Path(output_dir)
                clean_files = list(output_dir.glob(f"{data_type}_clean_*.csv"))
                if clean_files:
                    latest = max(clean_files, key=lambda p: p.stat().st_mtime)
                    data_dict[data_type] = pd.read_csv(latest)

            if data_dict:
                cross_issues = validator.validate_referential_integrity(data_dict)
                print(f"   Found {len(cross_issues)} cross-entity issues")

                # Add to reports
                # (Could save a combined report here)

        return results

    def _clean_by_type(
        self, df: pd.DataFrame, data_type: DataType
    ) -> tuple[pd.DataFrame, CleaningResult]:
        """Route cleaning to appropriate cleaner."""
        if data_type == "students":
            cleaner = StudentCleaner()
            return cleaner.clean_students(df)
        elif data_type == "staff":
            cleaner = StaffCleaner()
            return cleaner.clean_staff(df)
        elif data_type == "courses":
            cleaner = CourseCleaner()
            return cleaner.clean_courses(df)
        elif data_type == "enrollments":
            cleaner = EnrollmentCleaner()
            return cleaner.clean_enrollments(df)
        else:
            raise ValueError(f"Unknown data type: {data_type}")

    def _validate_by_type(self, df: pd.DataFrame, data_type: DataType) -> list:
        """Route validation to appropriate validator."""
        if data_type == "students":
            validator = StudentValidator()
            return validator.validate_dataframe(df)
        # Add more validators as needed
        return []
