# Demo: PowerSchool Data Janitor

This demo generates 500 synthetic students and shows the janitor in action.

## Quick Demo (2 minutes)

```bash
# Run the interactive demo
python demo/run_demo.py
```

This will:
1. Generate 500 synthetic students with quality issues
2. Show you the raw data
3. Run the janitor
4. Show you the cleaned data
5. Display before/after comparisons
6. Generate a full report

## Manual Demo

### Step 1: Generate Data

```bash
python demo/generate_demo_data.py
```

This creates `demo/demo_students_500.csv` with 500 students containing:
- Mixed date formats (6 different formats)
- Various phone formats (5 different formats)
- Inconsistent capitalization
- State code variations (CA, ca, California)
- ZIP code formats (5-digit, 9-digit, malformed)
- Missing values (~5% for optional fields)
- Email case variations

### Step 2: Run the Janitor

```bash
python -m powerschool_janitor clean \
  --input demo/demo_students_500.csv \
  --type students \
  --output demo/output
```

### Step 3: Review Results

```bash
# View the report
cat demo/output/report_students_*.md

# Compare raw vs clean
head demo/demo_students_500.csv
head demo/output/students_clean_*.csv

# Count issues by severity
grep "CRITICAL" demo/output/report_students_*.md | wc -l
grep "ERROR" demo/output/report_students_*.md | wc -l
grep "WARNING" demo/output/report_students_*.md | wc -l
```

## What Gets Cleaned

### Date Normalization (6 formats → 1)
```
Before:
- 01/15/2010
- 2010-01-15
- 01-15-2010
- 2010/01/15
- 01/15/10
- 15/01/2010

After:
- 2010-01-15 (all normalized to ISO format)
```

### Phone Normalization (5 formats → 1)
```
Before:
- (555) 555-1234
- 555-555-5678
- 555.555.9999
- 5555551234
- 555 555 1234

After:
- 5555551234 (all 10-digit)
```

### Name Standardization
```
Before:
- JOHN SMITH
- john smith
- JoHn SmItH
-   JOHN   SMITH

After:
- John Smith (all title case, trimmed)
```

### Email Normalization
```
Before:
- TEST@SCHOOL.EDU
- Test@School.Edu
- test@SCHOOL.EDU

After:
- test@school.edu (all lowercase)
```

### State Code Normalization
```
Before:
- ca
- CA
- California
-   CA

After:
- CA (all 2-letter uppercase)
```

### ZIP Code Normalization
```
Before:
- 12345
- 123456789
- 12345-6789

After:
- 12345 or 12345-6789 (properly formatted)
```

## Typical Results (500 Students)

Expected metrics:
- **Records Processed**: 500
- **Records Cleaned**: 475-490 (~95%)
- **Records Failed**: 10-25 (~5%)
- **Issues Found**: 150-300
  - Critical: 5-15 (missing required fields)
  - Errors: 20-40 (invalid data)
  - Warnings: 100-200 (data quality issues)
  - Info: 20-50 (minor issues)

## Performance Metrics

With 500 students:
- **Generation Time**: <1 second
- **Cleaning Time**: 0.2-0.5 seconds
- **Validation Time**: 0.1-0.3 seconds
- **Total Time**: <1 second

This demonstrates the janitor can easily handle:
- Small schools: <500 students
- Medium schools: 500-2000 students
- Large schools: 2000-5000 students
- Districts: 5000-50000 students

## Common Issues Found

### Critical Issues (Block Import)
- Missing student numbers (1-2%)
- Missing required names (1-2%)
- Duplicate student IDs (0-1%)

### Errors (Should Fix)
- Invalid phone formats (5-10%)
- Future birth dates (0-1%)
- Exit date before entry date (0-1%)
- Age out of K-12 range (2-5%)

### Warnings (Review)
- Missing optional fields (5-10%)
- Grade-age mismatch (5-10%)
- Inconsistent formatting (20-40%)

## Demo Data Characteristics

The synthetic data is:
- **Realistic**: Based on common US demographics
- **Diverse**: 60+ first names, 60+ last names from various cultures
- **Messy**: Contains all common quality issues
- **Safe**: 100% synthetic, no real student data
- **Reproducible**: Same seed generates same data

## Using Your Own Data

After the demo, try with your real PowerSchool exports:

```bash
# Export students from PowerSchool to CSV
# Save as data/raw/students.csv

# Run the janitor
python -m powerschool_janitor clean \
  --input data/raw/students.csv \
  --type students \
  --output data/clean

# Review results
cat data/clean/report_students_*.md
```

## Advanced Demo: Batch Processing

Generate and clean multiple entity types:

```bash
# Generate multiple files (you'd need to extend the generator)
python demo/generate_demo_data.py --type students --count 500
python demo/generate_demo_data.py --type staff --count 50
python demo/generate_demo_data.py --type courses --count 100

# Clean all at once
python -m powerschool_janitor batch \
  --input-dir demo \
  --output-dir demo/output
```

## Demo Output Files

After running the demo:

```
demo/
├── demo_students_500.csv           # Generated raw data
├── output/
│   ├── students_clean_*.csv        # Cleaned data
│   ├── report_students_*.md        # Quality report
│   └── ...
└── run_demo.py                     # This demo script
```

## Customizing the Demo

Edit `generate_demo_data.py` to:
- Change the number of students (default: 500)
- Adjust issue rates (e.g., more/fewer missing values)
- Add custom data quality problems
- Generate different demographics

Example:
```python
# Generate 1000 students
generator = SyntheticStudentGenerator(seed=42)
students = generator.generate_students(1000)
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'powerschool_janitor'"

Make sure you're in the project root and installed dependencies:
```bash
cd /path/to/powerschool-janitor
pip install -r requirements.txt
```

### "Permission denied"

Make the demo script executable:
```bash
chmod +x demo/run_demo.py
```

## Next Steps

1. Run the demo
2. Review the generated report
3. Compare raw vs clean CSVs
4. Understand what the janitor does
5. Try with your own PowerSchool data

## Questions?

See:
- [QUICKSTART.md](../QUICKSTART.md) - Getting started guide
- [USAGE.md](../USAGE.md) - Detailed documentation
- [PROJECT_OVERVIEW.md](../PROJECT_OVERVIEW.md) - Technical details
