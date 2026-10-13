"""Test the assigned 100-row dataset and additional temporary failure cases."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from patient_dataset import REQUIRED_COLUMNS, PatientDataset


def expect_value_error(action):
    """Verify that an operation rejects its invalid input."""
    try:
        action()
    except ValueError:
        return
    assert False, "Expected ValueError was not raised"


def main():
    """Run assertion checks on source, cleaning, and exception handling."""
    folder = Path(__file__).resolve().parent
    source = folder / "data" / "patients_messy.csv"
    assert source.exists(), "Provide the original patients_messy.csv (100 rows) first."
    dataset = PatientDataset(source)
    original = dataset.raw.copy(deep=True)
    assert dataset.validate_required(REQUIRED_COLUMNS) is None
    audit = dataset.audit()
    assert audit["row_count"] == 100
    assert audit["column_count"] == 4
    assert audit["exact_duplicate_count"] == 1
    assert audit["repeated_id_count"] == 0
    assert audit["invalid_value_counts"] == {"age": 4, "heart_rate": 2}
    assert audit["nonnumeric_counts"] == {"age": 1, "heart_rate": 1}
    clean = dataset.cleaned()
    assert len(clean) == 99
    assert clean["age"].between(0, 120).all()
    assert clean["heart_rate"].between(30, 220).all()
    assert int(clean["age_imputed"].sum()) == 11
    assert int(clean["heart_rate_imputed"].sum()) == 9
    assert clean.loc[clean["age_imputed"], "age"].eq(52).all()
    assert clean.loc[clean["heart_rate_imputed"], "heart_rate"].eq(80.5).all()
    assert clean["age_imputed"].dtype == bool
    assert clean["heart_rate_imputed"].dtype == bool
    assert clean.loc[clean["patient_id"].eq("P1020"), "age"].iloc[0] == 0
    assert clean.loc[clean["patient_id"].eq("P1040"), "age"].iloc[0] == 120
    assert clean.loc[clean["patient_id"].eq("P1060"), "heart_rate"].iloc[0] == 30
    assert clean.loc[clean["patient_id"].eq("P1080"), "heart_rate"].iloc[0] == 220
    pd.testing.assert_frame_equal(dataset.raw, original)
    clean.loc[0, "age"] = 999
    pd.testing.assert_frame_equal(dataset.raw, original)

    with TemporaryDirectory() as temporary:
        directory = Path(temporary)
        bad_columns = directory / "bad_columns.csv"
        pd.DataFrame({"patient_id": ["T1"], "age": [20]}).to_csv(bad_columns, index=False)
        expect_value_error(lambda: PatientDataset(bad_columns).validate_required(REQUIRED_COLUMNS))

        conflict = directory / "conflict.csv"
        pd.DataFrame({
            "patient_id": ["X1", "X1"],
            "age": [20, 21],
            "heart_rate": [70, 80],
            "department": ["Cardio", "Cardiology"],
        }).to_csv(conflict, index=False)
        expect_value_error(lambda: PatientDataset(conflict).cleaned())

        empty_id = directory / "empty_id.csv"
        pd.DataFrame({
            "patient_id": ["", "X2"], "age": [25, 35],
            "heart_rate": [80, 90], "department": ["Cardio", "Gen Med"],
        }).to_csv(empty_id, index=False)
        expect_value_error(lambda: PatientDataset(empty_id).cleaned())

        no_valid_age = directory / "no_valid_age.csv"
        pd.DataFrame({
            "patient_id": ["X1", "X2"], "age": ["bad", "130"],
            "heart_rate": [80, 90], "department": ["Cardio", "Gen Med"],
        }).to_csv(no_valid_age, index=False)
        expect_value_error(lambda: PatientDataset(no_valid_age).cleaned())

        audit_path = directory / "nested" / "audit.json"
        dataset.save_audit(audit_path)
        with audit_path.open(encoding="utf-8") as handle:
            assert json.load(handle) == audit

    print("All tests passed.")


if __name__ == "__main__":
    main()
