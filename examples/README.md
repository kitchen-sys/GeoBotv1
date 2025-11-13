# Example Data

This directory contains sample PowerSchool data for testing the janitor.

## Files

- `sample_students_raw.csv` - Example student data with common quality issues
- `sample_staff_raw.csv` - Example staff data with quality issues

## Issues Demonstrated

The sample data includes common real-world issues:

### Formatting Issues
- Mixed date formats (MM/DD/YYYY, YYYY-MM-DD, DD/MM/YYYY, etc.)
- Phone numbers in various formats
- Inconsistent capitalization (UPPERCASE, lowercase, Mixed)
- Extra whitespace in names
- State codes (ca vs CA vs California)
- ZIP codes (5-digit vs 9-digit vs malformed)

### Data Quality Issues
- Missing state student numbers
- Missing middle names
- Missing emails
- Invalid phone formats
- Inconsistent enrollment status

### Validation Issues
- Students with future entry dates (pre-enrolled)
- Students with exit dates (withdrawn)
- Age/grade mismatches

## Running Examples

```bash
# Clean the sample student data
python -m powerschool_janitor clean \
  --input examples/sample_students_raw.csv \
  --type students \
  --output examples/output

# Check the results
cat examples/output/report_students_*.md
cat examples/output/students_clean_*.csv
```

## Expected Results

The janitor should:

1. **Normalize all dates** to YYYY-MM-DD format
2. **Normalize all phones** to 10-digit format
3. **Standardize names** with title case
4. **Normalize state codes** to 2-letter uppercase (CA)
5. **Normalize ZIP codes** to 5 or 9-digit format
6. **Lowercase emails**
7. **Flag validation issues**:
   - Missing required fields
   - Invalid data formats
   - Inconsistent enrollment status

## After Cleaning

Compare the raw and clean data to see the transformations:

```bash
# Before
john.smith@school.edu    -> john.smith@school.edu
SARAH.JOHNSON@SCHOOL.EDU -> sarah.johnson@school.edu

# Phone normalization
(555) 555-1234 -> 5555551234
555-555-5678   -> 5555555678
555.555.1111   -> 5555551111

# Date normalization
01/15/2010 -> 2010-01-15
2011-03-22 -> 2011-03-22
15/05/2012 -> (flagged as invalid)

# Name normalization
SMITH        -> Smith
johnson      -> Johnson
  DAVID      -> David
  noah       -> Noah
```

## Creating Your Own Test Data

To test with your own data:

1. Export a small sample from PowerSchool (10-20 records)
2. Save in `data/raw/`
3. Run the janitor
4. Review the report
5. Iterate on cleaning rules as needed
