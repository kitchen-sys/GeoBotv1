# Quick Start Guide

Get up and running with PowerSchool Data Janitor in 5 minutes.

## 1. Installation (2 minutes)

```bash
# Clone the repository
git clone https://github.com/yourusername/powerschool-janitor.git
cd powerschool-janitor

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Try the Example (1 minute)

Test the janitor with sample data:

```bash
# Clean the example student data
python -m powerschool_janitor clean \
  --input examples/sample_students_raw.csv \
  --type students \
  --output examples/output
```

You should see output like:

```
🧹 Starting data cleaning: students
📂 Input: examples/sample_students_raw.csv
📥 Extracting data...
   Loaded 10 records
🧼 Cleaning data...
   ✓ Cleaned: 9
   ✗ Failed: 1
✅ Validating data...
   Found 3 validation issues
💾 Saved clean data: examples/output/students_clean_20241113_120000.csv
📄 Saved report: examples/output/report_students_20241113_120000.md

Processed 10 records in 0.15s
✓ Cleaned: 9
✗ Failed: 1
Issues: 1 errors, 3 warnings
```

## 3. Review the Results (1 minute)

Check what the janitor found:

```bash
# View the report
cat examples/output/report_students_*.md

# Compare raw vs clean data
head examples/sample_students_raw.csv
head examples/output/students_clean_*.csv
```

You'll see:
- **Names** normalized to title case
- **Phone numbers** converted to 10-digit format
- **Dates** standardized to YYYY-MM-DD
- **Emails** lowercased
- **State codes** uppercased to 2 letters
- **Issues flagged** (missing data, invalid formats, etc.)

## 4. Use Your Own Data (1 minute)

Now clean your actual PowerSchool export:

```bash
# 1. Export students from PowerSchool to CSV
# 2. Save it as data/raw/students.csv
# 3. Run the janitor

python -m powerschool_janitor clean \
  --input data/raw/students.csv \
  --type students \
  --output data/clean
```

## What Happens During Cleaning?

The janitor:

1. ✅ **Extracts** data from your CSV
2. ✅ **Cleans** using deterministic rules:
   - Normalizes dates, phones, emails
   - Standardizes capitalization
   - Trims whitespace
   - Formats addresses
3. ✅ **Validates** against business rules:
   - Required fields present
   - Age ranges make sense
   - No duplicates
   - Dates are logical
4. ✅ **Reports** issues in human-readable format
5. ✅ **Outputs** clean CSV ready for use

## Supported Data Types

```bash
# Students
python -m powerschool_janitor clean -i students.csv -t students

# Staff
python -m powerschool_janitor clean -i staff.csv -t staff

# Courses
python -m powerschool_janitor clean -i courses.csv -t courses

# Enrollments
python -m powerschool_janitor clean -i enrollments.csv -t enrollments
```

## Batch Mode

Clean multiple files at once:

```bash
# Put all CSV files in data/raw/:
# - students.csv
# - staff.csv
# - courses.csv
# - enrollments.csv

python -m powerschool_janitor batch \
  --input-dir data/raw \
  --output-dir data/clean
```

The janitor will:
- Clean each file
- Check cross-entity references (enrollments → students, courses)
- Generate individual reports
- Show summary statistics

## Optional: AI Explanations

Get human-readable explanations of data issues using Claude:

```bash
# 1. Get Anthropic API key from https://console.anthropic.com
# 2. Set environment variable
export ANTHROPIC_API_KEY=your_key_here

# 3. Run with --use-ai flag
python -m powerschool_janitor clean \
  --input data/raw/students.csv \
  --type students \
  --use-ai
```

The report will include an AI-generated "Analysis" section explaining:
- What the issues mean
- Why they matter for school operations
- How to fix them at the source
- Patterns suggesting systemic problems

**Note:** Only anonymized patterns are sent to the AI, never raw student data.

## Next Steps

- Read [USAGE.md](USAGE.md) for detailed documentation
- Check [examples/README.md](examples/README.md) for more examples
- Review the [architecture](README.md#architecture) to understand how it works
- Customize [config/settings.yaml](config/settings.example.yaml) for your needs

## Common First-Time Issues

### "No module named 'powerschool_janitor'"

Make sure you're in the project directory and virtual environment is activated:

```bash
cd powerschool-janitor
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### "File not found"

Use absolute paths or make sure you're in the right directory:

```bash
# Check current directory
pwd

# List files
ls data/raw/
```

### "Encoding error"

If your CSV uses a different encoding:

```python
from powerschool_janitor.extractors import CSVExtractor

extractor = CSVExtractor(encoding="latin-1")
df = extractor.extract("data/raw/students.csv")
```

## Get Help

- Check the [FAQ](USAGE.md#troubleshooting) in USAGE.md
- Review [examples](examples/)
- Open an issue on GitHub

## What's Next?

After cleaning your data:

1. **Review the report** - Fix critical errors at the source (in PowerSchool)
2. **Re-export and re-clean** - Iterate until clean
3. **Use clean data** for:
   - Analytics and reporting
   - Data warehouse loading
   - Integration with other systems
   - Machine learning / AI projects

Remember: **Never import dirty data back to PowerSchool!** Always fix issues at the source.
