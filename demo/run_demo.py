#!/usr/bin/env python3
"""
PowerSchool Data Janitor - Demo Script

This script demonstrates the full capabilities of the janitor with 500 synthetic students.
Shows before/after data and generates a comprehensive report.
"""

import sys
import subprocess
from pathlib import Path
from datetime import datetime


def print_banner(text, char="="):
    """Print a banner."""
    width = 70
    print(f"\n{char * width}")
    print(f"{text:^{width}}")
    print(f"{char * width}\n")


def run_command(cmd, description):
    """Run a shell command and handle output."""
    print(f"▶ {description}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        return False

    print(result.stdout)
    return True


def main():
    """Run the demo."""
    print_banner("PowerSchool Data Janitor - Live Demo", "=")

    demo_dir = Path(__file__).parent
    output_dir = demo_dir / "output"
    output_dir.mkdir(exist_ok=True)

    # Step 1: Generate synthetic data
    print_banner("STEP 1: Generate Synthetic Student Data", "-")
    print("Creating 500 students with realistic data quality issues...\n")

    if not run_command(
        "python demo/generate_demo_data.py",
        "Generating 500 synthetic students"
    ):
        return 1

    # Verify file exists
    demo_file = demo_dir / "demo_students_500.csv"
    if not demo_file.exists():
        print("❌ Error: Demo data file not created")
        return 1

    # Step 2: Show sample of raw data
    print_banner("STEP 2: Preview Raw Data (First 5 Records)", "-")
    print("Notice the data quality issues:\n")

    run_command(
        f"head -6 {demo_file}",
        "Showing first 5 students"
    )

    input("\nPress Enter to continue...")

    # Step 3: Run the janitor
    print_banner("STEP 3: Run the Data Janitor", "-")
    print("Cleaning 500 students with deterministic rules...\n")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if not run_command(
        f"python -m powerschool_janitor clean "
        f"--input {demo_file} "
        f"--type students "
        f"--output {output_dir}",
        "Running janitor on 500 students"
    ):
        return 1

    # Step 4: Show results
    print_banner("STEP 4: Preview Cleaned Data (First 5 Records)", "-")

    # Find the most recent clean file
    clean_files = list(output_dir.glob("students_clean_*.csv"))
    if clean_files:
        latest_clean = max(clean_files, key=lambda p: p.stat().st_mtime)

        print("Notice how the janitor cleaned the data:\n")
        run_command(
            f"head -6 {latest_clean}",
            "Showing cleaned students"
        )

    # Step 5: Show before/after comparison
    print_banner("STEP 5: Before/After Comparison", "-")

    print("📋 Example transformations:\n")
    print("Dates:")
    print("  01/15/2010      → 2010-01-15")
    print("  2010-01-15      → 2010-01-15")
    print("  01-15-2010      → 2010-01-15")
    print()
    print("Phones:")
    print("  (555) 555-1234  → 5555551234")
    print("  555-555-5678    → 5555555678")
    print("  555.555.9999    → 5555559999")
    print()
    print("Names:")
    print("  JOHN SMITH      → John Smith")
    print("  john smith      → John Smith")
    print("    JOHN          → John")
    print()
    print("Emails:")
    print("  TEST@SCHOOL.EDU → test@school.edu")
    print("  Test@SCHOOL.EDU → test@school.edu")
    print()
    print("States:")
    print("  ca              → CA")
    print("  California      → CA")
    print("    CA            → CA")
    print()
    print("ZIPs:")
    print("  12345           → 12345")
    print("  123456789       → 12345-6789")
    print()

    input("Press Enter to continue...")

    # Step 6: Show the report
    print_banner("STEP 6: Review Data Quality Report", "-")

    report_files = list(output_dir.glob("report_students_*.md"))
    if report_files:
        latest_report = max(report_files, key=lambda p: p.stat().st_mtime)

        print(f"📄 Full report saved to: {latest_report}\n")

        # Show key sections of the report
        with open(latest_report) as f:
            report_content = f.read()

            # Extract summary section
            if "## Summary" in report_content:
                summary_start = report_content.find("## Summary")
                summary_end = report_content.find("## ", summary_start + 10)
                if summary_end == -1:
                    summary_end = len(report_content)
                print(report_content[summary_start:summary_end])

        print(f"\n📖 View full report: cat {latest_report}")

    # Step 7: Summary
    print_banner("STEP 7: Demo Complete!", "-")

    print("✅ What just happened:\n")
    print("1. Generated 500 synthetic students with realistic quality issues")
    print("2. Ran deterministic cleaning rules (dates, phones, names, etc.)")
    print("3. Validated against business rules (age ranges, duplicates, etc.)")
    print("4. Generated human-readable report with all issues found")
    print()
    print("🎯 Key Points:\n")
    print("• ALL cleaning was deterministic (pure Python rules)")
    print("• NO 'AI magic' touched the actual data")
    print("• Privacy-first: all processing happened locally")
    print("• Ready for production: use with real PowerSchool data")
    print()
    print("📂 Demo files saved to:")
    print(f"   Raw data:    {demo_file}")
    print(f"   Clean data:  {output_dir}/students_clean_*.csv")
    print(f"   Report:      {output_dir}/report_students_*.md")
    print()
    print("🚀 Next steps:")
    print("   1. Review the full report")
    print("   2. Compare raw vs clean CSVs")
    print("   3. Try with your own PowerSchool exports")
    print()
    print("For more info, see:")
    print("   - QUICKSTART.md (5-minute guide)")
    print("   - USAGE.md (detailed documentation)")
    print("   - PROJECT_OVERVIEW.md (technical details)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
