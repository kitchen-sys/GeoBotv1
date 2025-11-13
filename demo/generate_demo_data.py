"""
Generate synthetic student demographics for demonstration.
Creates realistic data with common quality issues.
"""

import random
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path


class SyntheticStudentGenerator:
    """Generate synthetic student data with realistic quality issues."""

    # Common names (diverse)
    FIRST_NAMES = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
        "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
        "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
        "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
        "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
        "Jose", "Maria", "Carlos", "Elena", "Juan", "Sofia", "Luis", "Isabella",
        "Miguel", "Valentina", "Wei", "Lily", "Chen", "Emma", "Raj", "Priya",
        "Mohammed", "Fatima", "Jamal", "Aisha", "Kwame", "Zuri", "Dmitri", "Olga"
    ]

    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White",
        "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young",
        "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
        "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
        "Carter", "Roberts", "Chen", "Wang", "Li", "Zhang", "Patel", "Kumar",
        "Singh", "Kim", "Park", "Mohammed", "Ahmed", "Hassan", "Ali", "Ibrahim"
    ]

    MIDDLE_NAMES = [
        "James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph",
        "Marie", "Ann", "Lynn", "Lee", "Rose", "Grace", "Mae", "Jean",
        "Alexander", "Elizabeth", "Nicole", "Michelle", "Christine", "Renee",
        None, None, None  # Some students don't have middle names
    ]

    CITIES = [
        "Springfield", "Riverside", "Oakland", "Fairview", "Madison", "Georgetown",
        "Franklin", "Clinton", "Arlington", "Salem", "Greenville", "Bristol",
        "Manchester", "Oxford", "Milton", "Newport", "Ashland", "Burlington"
    ]

    STATES = ["CA", "NY", "TX", "FL", "PA", "IL", "OH", "GA", "NC", "MI"]

    STREET_NAMES = [
        "Main St", "Oak Ave", "Maple Dr", "Pine Rd", "Cedar Ln", "Elm St",
        "Washington Blvd", "Park Ave", "Lake Dr", "Hill Rd", "Valley Way",
        "Sunset Blvd", "River Rd", "Forest Ave", "Mountain View Dr"
    ]

    DOMAINS = ["school.edu", "district.edu", "students.org", "academy.edu"]

    def __init__(self, seed=42):
        """Initialize generator with random seed for reproducibility."""
        random.seed(seed)

    def generate_students(self, count: int) -> pd.DataFrame:
        """
        Generate synthetic student data with realistic quality issues.

        Args:
            count: Number of students to generate

        Returns:
            DataFrame with student data
        """
        students = []

        for i in range(count):
            student = self._generate_student(i + 10000)
            students.append(student)

        return pd.DataFrame(students)

    def _generate_student(self, student_num: int) -> dict:
        """Generate a single student with potential quality issues."""

        # Basic info
        first_name = random.choice(self.FIRST_NAMES)
        last_name = random.choice(self.LAST_NAMES)
        middle_name = random.choice(self.MIDDLE_NAMES)

        # Age and grade (mostly correct, some inconsistencies)
        grade = random.randint(0, 12)
        expected_age = grade + 5
        # Sometimes off by a year or two
        age = expected_age + random.choice([-2, -1, 0, 0, 0, 1, 2])
        dob = datetime.now() - timedelta(days=age * 365 + random.randint(0, 365))

        # Generate data with various quality issues
        student = {
            "student_number": str(student_num),
            "state_studentnumber": self._generate_state_id(student_num),
            "last_name": self._apply_name_issues(last_name),
            "first_name": self._apply_name_issues(first_name),
            "middle_name": middle_name,
            "dob": self._format_date_with_issues(dob),
            "grade_level": str(grade) if random.random() > 0.05 else grade,  # Sometimes numeric
            "gender": self._generate_gender(),
            "home_phone": self._generate_phone_with_issues(),
            "student_email": self._generate_email(first_name, last_name),
            "street": self._generate_street(),
            "city": random.choice(self.CITIES),
            "state": self._apply_state_issues(random.choice(self.STATES)),
            "zip": self._generate_zip_with_issues(),
            "enroll_status": self._generate_enrollment_status(),
            "entrydate": self._format_date_with_issues(
                datetime.now() - timedelta(days=random.randint(30, 1000))
            ),
            "exitdate": self._generate_exit_date(),
        }

        return student

    def _generate_state_id(self, student_num: int) -> str:
        """Generate state student ID (sometimes missing)."""
        if random.random() < 0.95:  # 95% have state ID
            state = random.choice(self.STATES)
            return f"{state}{student_num}"
        return None

    def _apply_name_issues(self, name: str) -> str:
        """Apply common name formatting issues."""
        issue = random.random()

        if issue < 0.2:  # 20% UPPERCASE
            return name.upper()
        elif issue < 0.3:  # 10% lowercase
            return name.lower()
        elif issue < 0.35:  # 5% extra spaces
            return f"  {name}  "
        elif issue < 0.4:  # 5% inconsistent case
            return name.upper() if len(name) > 0 else name
        else:  # 60% normal
            return name

    def _format_date_with_issues(self, date: datetime) -> str:
        """Format date with various formats (quality issues)."""
        format_choice = random.random()

        if format_choice < 0.3:  # 30% MM/DD/YYYY
            return date.strftime("%m/%d/%Y")
        elif format_choice < 0.5:  # 20% YYYY-MM-DD (correct)
            return date.strftime("%Y-%m-%d")
        elif format_choice < 0.6:  # 10% MM-DD-YYYY
            return date.strftime("%m-%d-%Y")
        elif format_choice < 0.7:  # 10% YYYY/MM/DD
            return date.strftime("%Y/%m/%d")
        elif format_choice < 0.8:  # 10% MM/DD/YY
            return date.strftime("%m/%d/%y")
        else:  # 20% DD/MM/YYYY (ambiguous!)
            return date.strftime("%d/%m/%Y")

    def _generate_gender(self) -> str:
        """Generate gender code (sometimes with issues)."""
        gender = random.choice(["M", "F", "M", "F", "M", "F", "X"])

        if random.random() < 0.1:  # 10% lowercase
            return gender.lower()
        return gender

    def _generate_phone_with_issues(self) -> str:
        """Generate phone number in various formats."""
        # Generate a random 10-digit phone
        area_code = random.randint(200, 999)
        prefix = random.randint(200, 999)
        number = random.randint(1000, 9999)

        if random.random() < 0.1:  # 10% missing
            return None

        format_choice = random.random()

        if format_choice < 0.25:  # (555) 555-5555
            return f"({area_code}) {prefix}-{number}"
        elif format_choice < 0.5:  # 555-555-5555
            return f"{area_code}-{prefix}-{number}"
        elif format_choice < 0.7:  # 555.555.5555
            return f"{area_code}.{prefix}.{number}"
        elif format_choice < 0.85:  # 5555555555
            return f"{area_code}{prefix}{number}"
        else:  # Invalid format
            return f"{area_code} {prefix} {number}"

    def _generate_email(self, first: str, last: str) -> str:
        """Generate email with formatting issues."""
        if random.random() < 0.05:  # 5% missing
            return None

        domain = random.choice(self.DOMAINS)
        email = f"{first.lower()}.{last.lower()}@{domain}"

        if random.random() < 0.3:  # 30% UPPERCASE
            email = email.upper()
        elif random.random() < 0.2:  # Some mixed case
            email = f"{first.upper()}.{last.lower()}@{domain}"

        return email

    def _generate_street(self) -> str:
        """Generate street address."""
        number = random.randint(100, 9999)
        street = random.choice(self.STREET_NAMES)
        return f"{number} {street}"

    def _apply_state_issues(self, state: str) -> str:
        """Apply state code formatting issues."""
        issue = random.random()

        if issue < 0.15:  # 15% lowercase
            return state.lower()
        elif issue < 0.2:  # 5% full name (invalid)
            state_names = {
                "CA": "California", "NY": "New York", "TX": "Texas",
                "FL": "Florida", "PA": "Pennsylvania"
            }
            return state_names.get(state, state)
        elif issue < 0.25:  # 5% extra spaces
            return f" {state} "
        else:  # 75% correct
            return state

    def _generate_zip_with_issues(self) -> str:
        """Generate ZIP code with various formats."""
        zip5 = random.randint(10000, 99999)

        format_choice = random.random()

        if format_choice < 0.7:  # 70% 5-digit
            return str(zip5)
        elif format_choice < 0.9:  # 20% 9-digit
            zip4 = random.randint(1000, 9999)
            return f"{zip5}-{zip4}"
        else:  # 10% 9-digit without hyphen (invalid)
            zip4 = random.randint(1000, 9999)
            return f"{zip5}{zip4}"

    def _generate_enrollment_status(self) -> str:
        """Generate enrollment status."""
        # 0=Active, 1=Inactive, 2=Pre-enrolled, 3=Graduated
        weights = [85, 5, 5, 5]  # Mostly active
        status = random.choices([0, 1, 2, 3], weights=weights)[0]
        return str(status)

    def _generate_exit_date(self) -> str:
        """Generate exit date (only for inactive students)."""
        if random.random() < 0.9:  # 90% don't have exit date (active)
            return None

        # Generate exit date in the past
        exit_date = datetime.now() - timedelta(days=random.randint(1, 365))
        return self._format_date_with_issues(exit_date)


def main():
    """Generate demo data."""
    print("🎲 Generating 500 synthetic students with realistic quality issues...")

    generator = SyntheticStudentGenerator(seed=42)
    students_df = generator.generate_students(500)

    # Save to demo directory
    output_dir = Path(__file__).parent
    output_file = output_dir / "demo_students_500.csv"

    students_df.to_csv(output_file, index=False)

    print(f"✅ Generated {len(students_df)} students")
    print(f"💾 Saved to: {output_file}")
    print(f"\n📊 Data quality issues included:")
    print("   - Mixed date formats (MM/DD/YYYY, YYYY-MM-DD, DD/MM/YYYY, etc.)")
    print("   - Various phone formats ((555) 555-5555, 555-555-5555, etc.)")
    print("   - Inconsistent name capitalization (UPPERCASE, lowercase, Title Case)")
    print("   - Mixed state formats (CA, ca, California)")
    print("   - Various ZIP formats (5-digit, 9-digit, malformed)")
    print("   - Missing values (~5% for optional fields)")
    print("   - Email case variations")
    print(f"\n🧹 Now run the janitor:")
    print(f"   python -m powerschool_janitor clean \\")
    print(f"     --input {output_file} \\")
    print(f"     --type students \\")
    print(f"     --output demo/output")


if __name__ == "__main__":
    main()
