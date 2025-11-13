# PowerSchool Data Janitor Agent

**Step 1 = Clean, consistent data. Step 2+ = anything "AI".**

A privacy-first, deterministic data cleaning agent for PowerSchool SIS data.

## Philosophy

- **Never edit live SIS data directly** - Always export → clean → review → import
- **Deterministic rules first, AI second** - Python rules for cleaning, LLM for explanations
- **Respect FERPA** - No raw PII sent to cloud models
- **Validation before action** - Strict schemas and rule checking

## What This Agent Does

1. **Extracts** data from PowerSchool (API or CSV export)
2. **Cleans** using deterministic Python rules (dates, codes, spacing, capitalization)
3. **Validates** against strict schemas and business rules
4. **Reports** issues in human-readable format (optional LLM explanations)
5. **Outputs** clean CSVs ready for review and re-import

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure (edit config/settings.yaml)
cp config/settings.example.yaml config/settings.yaml

# Run the janitor
python -m powerschool_janitor clean --input data/raw/students.csv --output data/clean/

# View the report
cat data/reports/cleaning_report_*.md
```

## Architecture

```
powerschool_janitor/
├── extractors/      # Pull data from PowerSchool API or files
├── cleaners/        # Deterministic cleaning rules
├── validators/      # Schema validation & rule checking
├── reporters/       # Generate reports (privacy-safe LLM integration)
├── schemas/         # Pydantic models for data structures
└── config/          # Configuration files
```

## Example Workflow

```python
from powerschool_janitor import JanitorAgent

# Initialize
janitor = JanitorAgent(config_path="config/settings.yaml")

# Run cleaning pipeline
results = janitor.clean_data(
    input_path="data/raw/students.csv",
    data_type="students"
)

# Review results
print(f"Cleaned {results.records_processed} records")
print(f"Found {results.issues_count} issues")
print(f"Report saved to: {results.report_path}")
```

## Privacy & Safety

- **No raw PII to LLMs** - Only patterns and sanitized examples
- **Deterministic cleaning** - All data transformations use pure Python rules
- **Audit trail** - Every change is logged and reversible
- **Human review required** - Agent never writes back to SIS directly

## License

MIT
