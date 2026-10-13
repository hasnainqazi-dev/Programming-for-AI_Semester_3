"""Load, audit, and clean synthetic patient records."""

import json
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["patient_id", "age", "heart_rate", "department"]
NUMERIC_RANGES = {"age": (0, 120), "heart_rate": (30, 220)}
DEPARTMENT_MAP = {
    "GEN MED": "GENERAL MEDICINE",
    "GENERAL MED": "GENERAL MEDICINE",
    "GENERAL-MED": "GENERAL MEDICINE",
    "CARDIO": "CARDIOLOGY",
}


class PatientDataset:
    """Keep original patient records and provide independent audits and cleaning."""

    def __init__(self, path):
        """Load the supplied CSV without modifying its records."""
        self.path = Path(path)
        self.raw = pd.read_csv(
            self.path,
            dtype={"patient_id": "string"},
            na_values=["", "missing", "N/A", "-"],
            keep_default_na=True,
        )

    def validate_required(self, columns):
        """Raise ValueError listing required columns that are absent."""
        missing = [column for column in columns if column not in self.raw.columns]
        if missing:
            raise ValueError("Missing required columns: " + ", ".join(missing))

    def audit(self):
        """Return JSON-compatible counts describing the original loaded rows."""
        self.validate_required(REQUIRED_COLUMNS)
        raw = self.raw
        normalized_ids = raw.drop_duplicates()["patient_id"].astype("string").str.strip()
        repeated_ids = normalized_ids[normalized_ids.notna() & normalized_ids.ne("")]
        repeated_id_count = int(repeated_ids.duplicated().sum())
        invalid_counts = {}
        nonnumeric_counts = {}

        for column, (minimum, maximum) in NUMERIC_RANGES.items():
            converted = pd.to_numeric(raw[column], errors="coerce")
            nonnumeric = raw[column].notna() & converted.isna()
            invalid = converted.notna() & ~converted.between(minimum, maximum)
            nonnumeric_counts[column] = int(nonnumeric.sum())
            invalid_counts[column] = int(invalid.sum())

        return {
            "row_count": len(raw),
            "column_count": len(raw.columns),
            "missing_counts": {key: int(value) for key, value in raw.isna().sum().items()},
            "exact_duplicate_count": int(raw.duplicated().sum()),
            "repeated_id_count": repeated_id_count,
            "invalid_value_counts": invalid_counts,
            "nonnumeric_counts": nonnumeric_counts,
            "department_labels": sorted(raw["department"].dropna().astype(str).unique().tolist()),
        }

    def cleaned(self):
        """Return an independently cleaned DataFrame with imputation flags."""
        self.validate_required(REQUIRED_COLUMNS)
        result = self.raw.copy(deep=True).drop_duplicates().reset_index(drop=True)
        result["patient_id"] = result["patient_id"].astype("string").str.strip()
        ids = result["patient_id"]
        if ids.isna().any() or ids.eq("").fillna(False).any():
            raise ValueError("Patient IDs must not be missing or empty.")
        if ids.duplicated().any():
            repeated = ids[ids.duplicated()].tolist()
            raise ValueError(f"Conflicting repeated patient ID(s): {repeated}")

        departments = result["department"].astype("string").str.strip().str.upper()
        departments = departments.replace(DEPARTMENT_MAP)
        result["department"] = departments.fillna("Unknown")
        result.loc[result["department"].eq(""), "department"] = "Unknown"

        for column, (minimum, maximum) in NUMERIC_RANGES.items():
            numeric = pd.to_numeric(result[column], errors="coerce")
            numeric = numeric.where(numeric.between(minimum, maximum))
            result[f"{column}_imputed"] = numeric.isna().astype(bool)
            median = numeric.median()
            if pd.isna(median):
                raise ValueError(f"No valid {column} values available to calculate a median.")
            result[column] = numeric.fillna(median)
        return result

    def save_audit(self, path):
        """Write original-record audit information as indented UTF-8 JSON."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8") as handle:
            json.dump(self.audit(), handle, indent=4, ensure_ascii=False)
