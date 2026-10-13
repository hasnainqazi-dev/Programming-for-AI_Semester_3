"""Demonstrate auditing and cleaning the provided patient CSV."""

from pathlib import Path

import pandas as pd
from patient_dataset import PatientDataset


def main():
    """Run the dataset audit, cleaning, and file exports."""
    folder = Path(__file__).resolve().parent
    csv_path = folder / "data" / "patients_messy.csv"
    audit_path = folder / "output" / "audit.json"
    clean_path = folder / "output" / "patients_clean.csv"

    try:
        dataset = PatientDataset(csv_path)
        summary = dataset.audit()
        print("Patient Dataset Audit")
        print(f"Original rows: {summary['row_count']}")
        print(f"Original columns: {summary['column_count']}")
        print(f"Missing values: {summary['missing_counts']}")
        print(f"Exact duplicates to remove: {summary['exact_duplicate_count']}")
        print(f"Repeated IDs after exact deduplication: {summary['repeated_id_count']}")
        print(f"Invalid numeric values: {summary['invalid_value_counts']}")
        print(f"Nonnumeric entries: {summary['nonnumeric_counts']}")
        print(f"Department labels: {summary['department_labels']}")

        clean = dataset.cleaned()
        print("\nCleaning completed")
        print(clean.to_string(index=False))
        print(f"Cleaned rows: {len(clean)}")
        print(f"Age values imputed: {int(clean['age_imputed'].sum())}")
        print(f"Heart-rate values imputed: {int(clean['heart_rate_imputed'].sum())}")

        dataset.save_audit(audit_path)
        clean_path.parent.mkdir(parents=True, exist_ok=True)
        clean.to_csv(clean_path, index=False)
        print("\nSaved: output/audit.json")
        print("Saved: output/patients_clean.csv")
    except FileNotFoundError as error:
        print(f"File not found: {error}. Add the provided 100-row CSV to data/.")
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        print(f"Cannot read CSV: {error}")
    except ValueError as error:
        print(f"Dataset validation/cleaning error: {error}")
    except OSError as error:
        print(f"File input/output error: {error}")


if __name__ == "__main__":
    main()
