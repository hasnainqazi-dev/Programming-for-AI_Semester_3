# Assignment No. 1 - Student Support Rule Engine

This program checks student attendance, assignment average, and missed submissions to decide the support category.

## Rules

1. High priority: Attendance below 60 or 4+ missed submissions.
2. Moderate priority: Attendance below 75, average below 60, or 2+ missed submissions.
3. Routine monitoring: If none of the above rules apply.

## Files

- `support_engine.py` - Main program.
- `test_support_engine.py` - Contains the tests.
- `README.md` - Information about the program.

## Run

`uv run python Assignment_01/support_engine.py`

`uv run python Assignment_01/test_support_engine.py`

## Limitations

- Uses fixed rules only.
- Does not save student records.