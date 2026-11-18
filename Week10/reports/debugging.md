# Week 10 Debugging Record

## E3. Leakage

- **Problem:** If `StandardScaler` is fitted on the full dataset (or all development rows) before cross-validation, the validation scores come out too optimistic.
- **Cause:** The scaler learns the mean and standard deviation from rows that later act as validation or test data, so information from those rows "leaks" into training.
- **Correction:** Put `StandardScaler` inside `make_pipeline(...)` for k-NN and Logistic Regression. During each CV fold it is fitted only on that fold's training rows and only *transforms* the validation rows. At final refit it learns from development rows only. Never call `fit_transform()` on validation or test rows.

## E4. Unfair comparison

- **Problem:** Models evaluated on different splits, different folds, or with the test set used to pick the winner cannot be compared fairly, and the final score becomes biased.
- **Cause:** Different random folds give each model easier or harder validation data; choosing using `X_test` turns the test set into another validation set.
- **Correction:** Create `folds = list(cv.split(X_dev, y_dev))` once and pass the same `folds` to every `cross_validate` call. Use only `X_dev` / `y_dev` for comparison and selection. `X_test` is used once, after the model is frozen.

## E5. Metric meaning

- **Problem:** Precision/recall can be misread if the positive class is unclear.
- **Cause:** scikit-learn's binary metrics treat label `1` as positive by default.
- **Correction:** Confirmed `1 = spam`, `0 = legitimate` (no remapping). A false positive (FP = 38) means a legitimate email was flagged as spam; a false negative (FN = 42) means spam reached the inbox. Used `labels=[0, 1]` in `confusion_matrix` so the order is fixed.

## E6. Schema mismatch

- **Problem:** Predicting on a table with missing, extra, or reordered columns can raise an error or silently give wrong predictions.
- **Cause:** The model expects exactly the 57 features in the order it was trained on.
- **Correction:** Saved the ordered `FEATURES` list inside the joblib bundle and always select `new_data[loaded["features"]]` before `predict()`. This restores the correct order and raises a `KeyError` if a column is missing.

## Other common issue

- **Problem:** Script could not find `week10/data/...` (FileNotFoundError).
- **Cause:** Script was run from inside the `week10` folder instead of the course root.
- **Correction:** `cd Programming-for-AI-2026` then run `uv run python week10/compare_classifiers.py`.
