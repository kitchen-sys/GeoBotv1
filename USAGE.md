# Usage Guide

## Installation

```bash
# Clone repository
git clone https://github.com/yourusername/powerschool-janitor.git
cd powerschool-janitor

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

## Configuration

1. Copy example config:
```bash
cp config/settings.example.yaml config/settings.yaml
cp .env.example .env
```

2. Edit `config/settings.yaml` for your environment
3. (Optional) Add your Anthropic API key to `.env` for AI explanations

## Basic Usage

### Clean a single file

```bash
# Using CLI
python -m powerschool_janitor clean \
  --input data/raw/students.csv \
  --type students \
  --output data/clean

# Or if installed as package
powerschool-janitor clean -i data/raw/students.csv -t students
```

### Clean multiple files in batch

```bash
powerschool-janitor batch \
  --input-dir data/raw \
  --output-dir data/clean
```

### Use AI explanations (optional)

```bash
# Set API key
export ANTHROPIC_API_KEY=your_key_here

# Run with AI
powerschool-janitor clean \
  --input data/raw/students.csv \
  --type students \
  --use-ai
```

## Python API

```python
from powerschool_janitor import JanitorAgent

# Initialize agent
agent = JanitorAgent(use_llm_explanations=False)

# Clean data
result = agent.clean_data(
    input_path="data/raw/students.csv",
    data_type="students",
    output_dir="data/clean",
)

# Check results
print(result.summary())
print(f"Errors: {result.errors_count}")
print(f"Warnings: {result.warnings_count}")

# Review issues
for issue in result.issues:
    print(issue)
```

## Workflow

1. **Export from PowerSchool**
   - Export students, staff, courses, enrollments to CSV
   - Save in `data/raw/`

2. **Run the janitor**
   ```bash
   powerschool-janitor batch --input-dir data/raw
   ```

3. **Review the report**
   - Check `data/reports/report_*.md`
   - Review all CRITICAL and ERROR issues

4. **Fix issues at the source**
   - Don't manually edit CSVs!
   - Fix data in PowerSchool directly
   - Re-export and re-clean

5. **Use clean data**
   - Once errors are resolved, use cleaned CSVs
   - Import back to PowerSchool (if needed)
   - Or load into analytics database

## Common Issues

### Phone Numbers

**Problem:** Phone numbers in various formats
```
(555) 555-5555
555-555-5555
5555555555
```

**Solution:** Janitor normalizes all to 10-digit format: `5555555555`

### Dates

**Problem:** Mixed date formats
```
01/15/2024
2024-01-15
01-15-24
```

**Solution:** Janitor normalizes all to ISO format: `2024-01-15`

### Names

**Problem:** Inconsistent capitalization
```
JOHN SMITH
john smith
JoHn SmItH
```

**Solution:** Janitor applies title case: `John Smith`

### Missing Data

**Problem:** Critical fields are empty

**Solution:** Janitor flags these as ERROR level issues. Fix in PowerSchool before importing.

## Data Types

### Students (`students`)

Required fields:
- `student_number` - Local student ID
- `first_name` - First name
- `last_name` - Last name

Cleaned fields:
- Names: Title case, trimmed
- Phone: 10-digit format
- Email: Lowercase
- State: 2-letter uppercase
- ZIP: 5 or 9-digit format
- Dates: YYYY-MM-DD

### Staff (`staff`)

Required fields:
- `teachernumber` - Staff/teacher ID
- `first_name` - First name
- `last_name` - Last name

### Courses (`courses`)

Required fields:
- `course_number` - Course code (uppercase)
- `course_name` - Course name

### Enrollments (`enrollments`)

Required fields:
- `student_number` - Student ID
- `course_number` - Course code
- `section_number` - Section number
- `dateenrolled` - Enrollment date

## Privacy & FERPA

The janitor is designed with FERPA compliance in mind:

- **No raw PII to cloud**: LLM explanations only receive anonymized patterns
- **Local processing**: All cleaning happens locally
- **Audit trail**: Every change is logged
- **Review required**: Never writes back to SIS automatically

When using LLM explanations:
- Names, IDs, addresses are sanitized
- Only patterns are sent (e.g., "<10 digit phone>")
- No student data leaves your environment

## Advanced Usage

### Validate referential integrity

```python
from powerschool_janitor import JanitorAgent
import pandas as pd

agent = JanitorAgent()

# Clean all files
input_files = {
    "students": "data/raw/students.csv",
    "enrollments": "data/raw/enrollments.csv",
    "courses": "data/raw/courses.csv",
}

results = agent.clean_multiple(input_files, "data/clean")
```

The janitor will check:
- Enrollments reference valid students
- Enrollments reference valid courses
- No orphaned records

### Detect duplicates

```python
from powerschool_janitor.cleaners import StudentCleaner
import pandas as pd

cleaner = StudentCleaner()
df = pd.read_csv("data/raw/students.csv")

# Clean
cleaned_df, result = cleaner.clean_students(df)

# Detect duplicates
duplicates = cleaner.detect_duplicates(cleaned_df)

for dup in duplicates:
    print(f"Type: {dup['type']}")
    print(f"Count: {dup['count']}")
    print(f"Records: {dup['records']}")
```

### Custom validation rules

```python
from powerschool_janitor.validators import StudentValidator
import pandas as pd

validator = StudentValidator()
df = pd.read_csv("data/clean/students_clean.csv")

issues = validator.validate_dataframe(df)

for issue in issues:
    if issue.level == "error":
        print(f"ERROR: {issue.field} - {issue.message}")
```

## Troubleshooting

### CSV encoding issues

If you get encoding errors:

```python
from powerschool_janitor.extractors import CSVExtractor

# Try different encoding
extractor = CSVExtractor(encoding="latin-1")
df = extractor.extract("data/raw/students.csv")
```

### API authentication

If using PowerSchool API:

1. Install PowerSchool API plugin
2. Create OAuth credentials
3. Add to `config/settings.yaml`:
   ```yaml
   powerschool:
     enabled: true
     base_url: "https://your-school.powerschool.com"
     client_id: "your_id"
     client_secret: "your_secret"
   ```

### LLM not working

Check:
1. API key is set: `echo $ANTHROPIC_API_KEY`
2. `anthropic` package installed: `pip install anthropic`
3. Internet connection available

## Next Steps

After cleaning your data:

1. **Analytics** - Load clean CSVs into your analytics database
2. **Reporting** - Use clean data for dashboards and reports
3. **Integration** - Feed clean data to other systems
4. **Automation** - Schedule regular cleaning jobs

## Getting Help

- Check the [README](README.md) for architecture details
- Review example data in `examples/`
- Open an issue on GitHub
