# Assignment 02 

## Overview
The `PatientDataset` class is used to check the patient dataset, find errors, clean the records, and save an audit report in JSON format. It also creates a cleaned DataFrame without changing the original data.

## Files

- `patient_dataset.py`: Contains the required class and its five methods.
- `demo.py`: Runs the program, displays the results, and saves the output files.
- `test_patient_dataset.py`: Checks whether the program gives the correct results and handles errors properly.
- `data/patients_messy.csv`: The original dataset containing 100 patient records.
- `data/personal_cases.csv`: Contains six test records created to check the program.
- `output/audit.json`: Stores the audit results.
- `output/patients_clean.csv`: Stores the cleaned patient records.
- `AI_USE.md`: Contains details about AI assistance and testing.

## Rules

The dataset must contain four columns: `patient_id`, `age`, `heart_rate`, and `department`.

Empty values, `missing`, `N/A`, and `-` are treated as missing data. The audit checks missing values, exact duplicate rows, repeated patient IDs, invalid numeric values, nonnumeric entries, and department labels.

During cleaning, exact duplicate rows are removed first. Records with missing or repeated patient IDs are rejected. A copy of the original data is kept so that cleaning does not change it.

Age must be between 0 and 120, while heart rate must be between 30 and 220. Both limits are included. Missing, nonnumeric, and out-of-range values are replaced with the median of the valid values. Boolean flags are also added to show which values were replaced.

Department names are cleaned by removing extra spaces and converting them to uppercase. The labels `GEN MED`, `GENERAL MED`, and `GENERAL-MED` are changed to `GENERAL MEDICINE`. The label `CARDIO` becomes `CARDIOLOGY`, and blank department values are changed to `Unknown`.

## How to Run

Run these commands from the `Programming-for-AI-2026` repository folder using the course virtual environment:

```bash
uv run python Assignment_02/demo.py
uv run python Assignment_02/test_patient_dataset.py
```

## Results for the Supplied Dataset

| Check | Expected | Actual |
|---|---:|---:|
| Original rows | 100 | 100 |
| Number of columns | 4 | 4 |
| Exact duplicate rows | 1 | 1 |
| Repeated IDs after deduplication | 0 | 0 |
| Invalid age values | 4 | 4 |
| Invalid heart-rate values | 2 | 2 |
| Nonnumeric entries in each numeric column | 1 | 1 |
| Cleaned rows | 99 | 99 |
| Age median used for filling | 52 | 52 |
| Heart-rate median used for filling | 80.5 | 80.5 |
| Age imputation flags | 11 | 11 |
| Heart-rate imputation flags | 9 | 9 |

The missing values found before converting the numeric columns were:

- Patient ID: 0
- Age: 6
- Heart rate: 7
- Department: 1

## Results for Personal Test Cases

Before running the program, the expected results were calculated using the valid values in `personal_cases.csv`.

The valid ages are 0, 40, and 60, so the median is 40. The valid heart rates are 30, 80, 90, and 100. The middle two values are 80 and 90, giving a median of 85.

| Check | Expected Result | Actual Result |
|---|---|---|
| Invalid age values | 1 (`130`) | 1 |
| Invalid heart-rate values | 1 (`250`) | 1 |
| Nonnumeric age values | 1 (`abc`) | 1 |
| Age fill median | 40 | 40 |
| Heart-rate fill median | 85 | 85 |
| Age imputation flags | 3 | 3 |
| Heart-rate imputation flags | 2 | 2 |
| `Gen Med` department | `GENERAL MEDICINE` | `GENERAL MEDICINE` |
| `Cardio` department | `CARDIOLOGY` | `CARDIOLOGY` |
| Boundary age 0 and heart rate 30 | Remain unchanged | Remained unchanged |

## Five Main Decisions

1. **Keeping the original data:** A deep copy is used so that cleaning the records does not affect the original data used for the audit.

2. **Removing duplicates first:** Exact duplicate rows are removed before checking patient IDs. If different records have the same ID, they are treated as a conflict and rejected.

3. **Handling nonnumeric values:** `errors="coerce"` converts values such as `abc` into missing numeric values so they can be filled later.

4. **Calculating the median:** Invalid and out-of-range values are excluded before calculating the median. This prevents incorrect values from affecting the result.

5. **Adding imputation flags:** These flags show which age and heart-rate values were replaced during cleaning.

## Limitations

- Only the specified department names are standardized.
- Replacing missing or invalid values with medians can reduce variation in the data.
- Records with conflicting patient IDs need to be checked against the original source and are rejected.

## Example: Patient Record T004

Patient `T004` has an age of 130 and a heart rate of 250. Both values are outside the allowed ranges, so the program marks them for replacement.

For the personal test cases, the age is replaced with 40 and the heart rate with 85. The corresponding imputation flags are also set to `True`.

The supplied dataset also keeps valid boundary values such as ages 0 and 120 and heart rates 30 and 220 unchanged.