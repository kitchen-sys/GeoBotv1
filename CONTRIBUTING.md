# Contributing to PowerSchool Data Janitor

Thank you for considering contributing! This is an open-source project designed to help schools clean and validate their SIS data.

## Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/powerschool-janitor.git
cd powerschool-janitor

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install in development mode with dev dependencies
pip install -e ".[dev,ai]"

# Install pre-commit hooks (optional)
pip install pre-commit
pre-commit install
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=powerschool_janitor --cov-report=html

# Run specific test file
pytest tests/test_cleaners.py

# Run with verbose output
pytest -v
```

## Code Style

We use `black` for formatting and `ruff` for linting:

```bash
# Format code
black powerschool_janitor/ tests/

# Lint code
ruff check powerschool_janitor/ tests/

# Fix auto-fixable issues
ruff check --fix powerschool_janitor/ tests/
```

## Project Structure

```
powerschool_janitor/
├── extractors/       # Data extraction (CSV, API)
├── cleaners/         # Deterministic cleaning rules
├── validators/       # Business rule validation
├── reporters/        # Report generation
├── schemas/          # Pydantic data models
├── config/           # Configuration files
└── __main__.py       # CLI interface
```

## Adding New Features

### Adding a New Cleaner

1. Create a new file in `powerschool_janitor/cleaners/`
2. Inherit from `BaseCleaner`
3. Implement `pre_clean()` method
4. Add tests in `tests/test_cleaners.py`

Example:

```python
from .base import BaseCleaner

class MyDataCleaner(BaseCleaner):
    def clean_mydata(self, raw_data: pd.DataFrame):
        self.result.records_processed = len(raw_data)
        cleaned_records = []

        for idx, row in raw_data.iterrows():
            cleaned = self.clean_record(
                raw_data=row.to_dict(),
                raw_schema=MyDataRaw,
                clean_schema=MyData,
                record_id=str(row.get("id")),
            )
            if cleaned:
                cleaned_records.append(cleaned.model_dump())

        cleaned_df = pd.DataFrame(cleaned_records) if cleaned_records else pd.DataFrame()
        self.result.complete()
        return cleaned_df, self.result

    def pre_clean(self, data: dict) -> dict:
        cleaned = data.copy()
        # Add your cleaning logic here
        return cleaned
```

### Adding a New Schema

1. Create a new file in `powerschool_janitor/schemas/`
2. Define `Raw` and clean versions
3. Add validation rules using Pydantic

Example:

```python
from pydantic import BaseModel, Field, field_validator

class MyDataRaw(BaseModel):
    model_config = ConfigDict(extra="allow")
    field1: Optional[str] = None

class MyData(BaseModel):
    field1: str = Field(..., min_length=1)

    @field_validator("field1")
    @classmethod
    def clean_field1(cls, v: str) -> str:
        return v.strip().upper()
```

### Adding New Validation Rules

1. Create a validator in `powerschool_janitor/validators/`
2. Implement validation methods
3. Add tests

Example:

```python
from ..schemas.common import ValidationIssue, IssueLevel

class MyValidator:
    def __init__(self):
        self.issues = []

    def validate_dataframe(self, df: pd.DataFrame):
        self._check_my_rule(df)
        return self.issues

    def _check_my_rule(self, df: pd.DataFrame):
        # Validation logic
        pass
```

## Testing Guidelines

- Write tests for all new features
- Maintain >80% code coverage
- Use descriptive test names
- Include edge cases

Example test:

```python
import pytest
from powerschool_janitor.cleaners import StudentCleaner
import pandas as pd

def test_clean_phone_number():
    cleaner = StudentCleaner()

    # Test various formats
    assert cleaner.normalize_phone("(555) 555-1234") == "5555551234"
    assert cleaner.normalize_phone("555-555-5678") == "5555555678"
    assert cleaner.normalize_phone("5555559999") == "5555559999"

    # Test invalid
    assert cleaner.normalize_phone("123") is None
    assert cleaner.normalize_phone("not a phone") is None
```

## Privacy & Security

**IMPORTANT**: This project handles student data (FERPA-protected).

When contributing:

- ✅ **DO** use anonymized/synthetic test data
- ✅ **DO** sanitize data before sending to LLMs
- ✅ **DO** keep all processing local
- ❌ **DON'T** commit real student data
- ❌ **DON'T** send PII to cloud services without sanitization
- ❌ **DON'T** store API keys or credentials in code

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Add tests
5. Run tests and linters
6. Commit with clear messages
7. Push to your fork
8. Open a pull request

### PR Checklist

- [ ] Tests pass
- [ ] Code is formatted with `black`
- [ ] No linting errors from `ruff`
- [ ] Documentation updated (if needed)
- [ ] No PII in test data
- [ ] Changes are backwards compatible

## Questions?

- Open an issue on GitHub
- Tag it with `question` label
- Be specific about what you're trying to do

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
