"""
CSV file extractor for PowerSchool exports.
"""

import pandas as pd
from pathlib import Path
from typing import Optional


class CSVExtractor:
    """
    Extract data from PowerSchool CSV exports.
    Handles various CSV formats and encodings.
    """

    def __init__(self, encoding: str = "utf-8"):
        """
        Initialize CSV extractor.

        Args:
            encoding: CSV file encoding (default: utf-8)
        """
        self.encoding = encoding

    def extract(
        self,
        file_path: str | Path,
        delimiter: str = ",",
        skip_rows: int = 0,
    ) -> pd.DataFrame:
        """
        Extract data from a CSV file.

        Args:
            file_path: Path to CSV file
            delimiter: CSV delimiter (default: comma)
            skip_rows: Number of rows to skip at the start

        Returns:
            DataFrame with raw data

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file is empty or invalid
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")

        try:
            # Try primary encoding
            df = pd.read_csv(
                file_path,
                delimiter=delimiter,
                skiprows=skip_rows,
                encoding=self.encoding,
                dtype=str,  # Keep everything as strings initially
                na_values=["", "NULL", "null", "N/A", "n/a"],
                keep_default_na=True,
            )
        except UnicodeDecodeError:
            # Fallback to common alternative encodings
            for alt_encoding in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    df = pd.read_csv(
                        file_path,
                        delimiter=delimiter,
                        skiprows=skip_rows,
                        encoding=alt_encoding,
                        dtype=str,
                        na_values=["", "NULL", "null", "N/A", "n/a"],
                        keep_default_na=True,
                    )
                    print(f"⚠ Used fallback encoding: {alt_encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError(f"Could not decode CSV file: {file_path}")

        if df.empty:
            raise ValueError(f"CSV file is empty: {file_path}")

        # Clean column names (lowercase, strip spaces, replace spaces with underscores)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        return df

    def extract_multiple(
        self,
        file_paths: list[str | Path],
        delimiter: str = ",",
    ) -> dict[str, pd.DataFrame]:
        """
        Extract data from multiple CSV files.

        Args:
            file_paths: List of paths to CSV files
            delimiter: CSV delimiter

        Returns:
            Dictionary mapping file names to DataFrames
        """
        results = {}

        for file_path in file_paths:
            file_path = Path(file_path)
            try:
                df = self.extract(file_path, delimiter=delimiter)
                results[file_path.stem] = df
            except Exception as e:
                print(f"⚠ Failed to extract {file_path}: {e}")
                continue

        return results
