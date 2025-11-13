"""
CLI interface for PowerSchool Data Janitor.
"""

import click
from pathlib import Path
from .agent import JanitorAgent


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """
    PowerSchool Data Janitor Agent.

    Clean and validate PowerSchool SIS data with deterministic rules.
    Privacy-first: never edits live data, always export → clean → review → import.
    """
    pass


@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    type=click.Path(exists=True),
    help="Path to raw CSV file",
)
@click.option(
    "--type",
    "-t",
    "data_type",
    required=True,
    type=click.Choice(["students", "staff", "courses", "enrollments"]),
    help="Type of data to clean",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(),
    default="data/clean",
    help="Output directory for cleaned data and reports",
)
@click.option(
    "--use-ai",
    is_flag=True,
    help="Use AI to generate human-readable explanations (requires ANTHROPIC_API_KEY)",
)
@click.option(
    "--no-report",
    is_flag=True,
    help="Skip generating markdown report",
)
def clean(input_path, data_type, output_dir, use_ai, no_report):
    """
    Clean PowerSchool data from a CSV file.

    Example:
        powerschool-janitor clean --input data/raw/students.csv --type students
    """
    agent = JanitorAgent(use_llm_explanations=use_ai)

    try:
        result = agent.clean_data(
            input_path=input_path,
            data_type=data_type,
            output_dir=output_dir,
            generate_report=not no_report,
        )

        # Exit with error code if there are critical issues
        if result.errors_count > 0:
            click.echo("\n⚠️  Critical issues found. Review report before importing data.")
            raise SystemExit(1)

    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        raise SystemExit(1)


@cli.command()
@click.option(
    "--input-dir",
    "-i",
    type=click.Path(exists=True),
    required=True,
    help="Directory containing raw CSV files",
)
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(),
    default="data/clean",
    help="Output directory for cleaned data and reports",
)
@click.option(
    "--use-ai",
    is_flag=True,
    help="Use AI for explanations",
)
def batch(input_dir, output_dir, use_ai):
    """
    Clean multiple data files in batch.

    Expects files named: students.csv, staff.csv, courses.csv, enrollments.csv

    Example:
        powerschool-janitor batch --input-dir data/raw --output-dir data/clean
    """
    input_dir = Path(input_dir)
    agent = JanitorAgent(use_llm_explanations=use_ai)

    # Discover files
    input_files = {}
    for data_type in ["students", "staff", "courses", "enrollments"]:
        file_path = input_dir / f"{data_type}.csv"
        if file_path.exists():
            input_files[data_type] = file_path
            click.echo(f"📂 Found: {file_path}")

    if not input_files:
        click.echo("❌ No data files found in input directory", err=True)
        raise SystemExit(1)

    # Clean all
    results = agent.clean_multiple(input_files, output_dir)

    # Summary
    click.echo(f"\n{'='*60}")
    click.echo("📊 Batch Summary")
    click.echo(f"{'='*60}")

    total_errors = 0
    for data_type, result in results.items():
        click.echo(f"\n{data_type.upper()}:")
        click.echo(f"  Processed: {result.records_processed}")
        click.echo(f"  Cleaned: {result.records_cleaned}")
        click.echo(f"  Failed: {result.records_failed}")
        click.echo(f"  Issues: {result.errors_count} errors, {result.warnings_count} warnings")
        total_errors += result.errors_count

    if total_errors > 0:
        click.echo("\n⚠️  Issues found. Review reports before importing data.")
        raise SystemExit(1)


@cli.command()
def info():
    """Show information about the janitor."""
    click.echo("PowerSchool Data Janitor Agent v0.1.0")
    click.echo("\nSupported data types:")
    click.echo("  - students: Student demographic and enrollment data")
    click.echo("  - staff: Staff/teacher information")
    click.echo("  - courses: Course catalog")
    click.echo("  - enrollments: Student-course relationships")
    click.echo("\nPhilosophy:")
    click.echo("  ✓ Deterministic rules first, AI second")
    click.echo("  ✓ Privacy-first (FERPA compliant)")
    click.echo("  ✓ Never edit live SIS data directly")
    click.echo("  ✓ Export → Clean → Review → Import")


if __name__ == "__main__":
    cli()
