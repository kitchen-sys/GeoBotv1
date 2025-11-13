"""
Setup configuration for PowerSchool Data Janitor.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="powerschool-janitor",
    version="0.1.0",
    description="Privacy-first data cleaning agent for PowerSchool SIS",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/powerschool-janitor",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "pydantic>=2.5.0",
        "pandas>=2.0.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.0",
        "click>=8.1.0",
        "phonenumbers>=8.13.0",
        "email-validator>=2.1.0",
        "requests>=2.31.0",
    ],
    extras_require={
        "ai": ["anthropic>=0.18.0"],
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "ruff>=0.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "powerschool-janitor=powerschool_janitor.__main__:cli",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "Topic :: Education",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    keywords="powerschool education data-cleaning etl school-data",
)
