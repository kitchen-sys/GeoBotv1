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

### Try the Demo (30 seconds)

```bash
# Install dependencies
pip install -r requirements.txt

# Run interactive demo with 500 synthetic students
python demo/run_demo.py
```

This will generate 500 synthetic students with realistic quality issues and show you the janitor in action!

### Use with Your Data

```bash
# Configure (optional)
cp config/settings.example.yaml config/settings.yaml

# Run the janitor on your PowerSchool export
python -m powerschool_janitor clean --input data/raw/students.csv --output data/clean/

# View the report
cat data/clean/report_*.md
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

### Interactive Demo

```bash
# Generate 500 synthetic students with quality issues
python demo/generate_demo_data.py

# Run the janitor
python -m powerschool_janitor clean \
  --input demo/demo_students_500.csv \
  --type students \
  --output demo/output

# Compare before/after
./demo/compare_before_after.sh
```

### Python API

```python
from powerschool_janitor import JanitorAgent

# Initialize
janitor = JanitorAgent()

# Run cleaning pipeline
result = janitor.clean_data(
    input_path="data/raw/students.csv",
    data_type="students",
    output_dir="data/clean"
)

# Review results
print(result.summary())
print(f"Cleaned: {result.records_cleaned}")
print(f"Failed: {result.records_failed}")
print(f"Issues: {result.errors_count} errors, {result.warnings_count} warnings")
```

## Privacy & Safety

- **No raw PII to LLMs** - Only patterns and sanitized examples
- **Deterministic cleaning** - All data transformations use pure Python rules
- **Audit trail** - Every change is logged and reversible
- **Human review required** - Agent never writes back to SIS directly

## Portfolio Website

This repository includes a modern portfolio website showcasing this and other projects. The site is ready to deploy to Netlify and includes:

- Responsive design that works on all devices
- Project showcase featuring the PowerSchool Janitor Agent
- Links to GitHub, AI models, and Discord
- Modern animations and interactive elements

See [PORTFOLIO.md](PORTFOLIO.md) for deployment instructions and customization guide.

**Quick Deploy:**
```bash
# The portfolio site is in the public/ directory
# Deploy to Netlify by connecting this repo or dragging the public/ folder
```

## License

MIT
