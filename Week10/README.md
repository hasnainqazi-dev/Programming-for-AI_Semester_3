# Week 10 Lab — Comparing Classification Algorithms with Spambase
This lab compares four classifiers (Decision Tree, k-NN, Logistic Regression, Gaussian Naive Bayes) and a majority baseline on the Spambase email dataset. Models are compared fairly using the same five cross-validation folds, the best one is selected using validation evidence only, and that single model is evaluated once on a reserved test set. The fitted model is then saved and reloaded.
> This is a classroom benchmark, not a production email filter.

## 1. Dataset and attribution

- **Name:** Spambase (UCI Machine Learning Repository)
- **Source:** https://archive.ics.uci.edu/dataset/94/spambase
- **Creators:** Mark Hopkins, Erik Reeber, George Forman, Jaap Suermondt (Hewlett-Packard Labs), donated 1999
- **License:** CC BY 4.0
- The original archive (`spambase.data`, `spambase.names`, `spambase.DOCUMENTATION`) is kept unchanged in `data/spambase.zip`.

### Feature groups (57 inputs)

| Group | Count | Meaning |
|---|---|---|
| `word_freq_*` | 48 | % of words in the email that match a given word (e.g. `free`, `money`, `george`) |
| `char_freq_*` | 6 | % of characters that match a given character (`;` `(` `[` `!` `$` `#`) |
| `capital_run_length_*` | 3 | Average, longest, and total length of runs of capital letters |

Frequencies are percentages (0–100) while capital-run values are counts that can reach thousands, so the features have different units.

### Label mapping

`is_spam` is the last column and is **never** used as an input.

- `0` = legitimate email
- `1` = spam (positive class for precision, recall, F1)

## 2. Cleaning rule (decided before any modelling)

1. Remove exact full-row duplicates.
2. If two rows have identical features but opposite labels, exclude **both** (we do not relabel them, because identical summaries can come from different real emails).

| Step | Rows |
|---|---|
| Raw rows | 4,601 (58 columns incl. target) |
| Missing values | 0 |
| Exact duplicates removed | 391 |
| Ambiguous (conflicting-label) rows excluded | 6 |
| **Usable rows** | **4,204** × 57 features |
| Legitimate (0) / Spam (1) | 2,528 (60.1%) / 1,676 (39.9%) |

Why: duplicates could land in both development and test sets, which would make the test score look better than it really is.

## 3. Split and cross-validation settings

- **Split:** `train_test_split(test_size=0.25, stratify=y, random_state=42)`
  - Development: 3,153 rows (1,896 legitimate, 1,257 spam)
  - Final test: 1,051 rows (632 legitimate, 419 spam)
- `stratify=y` keeps the ~60/40 class ratio in both parts; `random_state=42` makes the split repeatable.
- **CV:** `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` on development rows only. The same five folds are reused for every model.
- **Leakage prevention:** `StandardScaler` sits inside a pipeline for k-NN and Logistic Regression, so it is fitted only on each fold's training rows.

## 4. Models

| Model | Settings | Scaling |
|---|---|---|
| Decision Tree | `max_depth=4, random_state=42` | No |
| k-NN | `n_neighbors=5` | Yes (pipeline) |
| Logistic Regression | `max_iter=2000` | Yes (pipeline) |
| Gaussian NB | default | No |
| Majority baseline | `DummyClassifier(strategy="most_frequent")` | No |

## 5. Selection rule (declared in advance)

Pick the model with the **highest unrounded mean CV F1**. An exact tie is broken by alphabetical model name. The test set is **not** used for selection.

## 6. Validation results (5-fold CV, mean ± fold std)

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| **Logistic Regression** | **0.923 ± 0.007** | **0.920 ± 0.017** | 0.884 ± 0.010 | **0.901 ± 0.008** |
| Decision Tree | 0.893 ± 0.015 | 0.912 ± 0.039 | 0.811 ± 0.009 | 0.858 ± 0.017 |
| k-NN | 0.890 ± 0.022 | 0.886 ± 0.032 | 0.831 ± 0.028 | 0.858 ± 0.029 |
| Gaussian NB | 0.826 ± 0.020 | 0.712 ± 0.026 | **0.951 ± 0.013** | 0.814 ± 0.017 |
| Majority baseline | 0.601 ± 0.001 | 0.000 | 0.000 | 0.000 |

Full unrounded values: `reports/model_comparison.csv`. Chart: `figures/model_comparison.png`.

**Observations**

- Every classifier beats the majority baseline. The baseline gets 60% accuracy just by always saying "legitimate", but it catches zero spam (F1 = 0) — this shows why accuracy alone is misleading.
- Logistic Regression has the best mean accuracy, precision and F1, and the smallest spread across folds.
- Gaussian NB has the highest recall (catches 95% of spam) but the lowest precision (wrongly flags many legitimate emails). This is the precision–recall trade-off.
- Decision Tree and k-NN are almost tied on F1 (0.8580 vs 0.8579); the difference is far smaller than their fold standard deviations, so it is not meaningful.
- Standard deviation here shows variation across folds; it is not a confidence interval.

**Selected model:** Logistic Regression (highest mean CV F1 = 0.9014).

## 7. Final test result (evaluated once)

The selected model was refitted on all 3,153 development rows and evaluated once on the 1,051 test rows.

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic Regression | 0.924 | 0.908 | 0.900 | 0.904 |

The test scores are close to the CV scores, so the CV estimate was reliable.

### Confusion matrix (rows = actual, columns = predicted, labels [0, 1])

|  | Pred legitimate (0) | Pred spam (1) |
|---|---|---|
| **Actual legitimate (0)** | TN = 594 | FP = 38 |
| **Actual spam (1)** | FN = 42 | TP = 377 |

**Error interpretation**

- **False positives (38):** legitimate emails wrongly marked as spam. These are the more harmful errors, since a user could miss an important email.
- **False negatives (42):** spam that got through to the inbox. Annoying, but usually less costly.
- A real email service would choose its decision threshold based on these error costs. This lab uses F1 only as a teaching rule.

## 8. Saved model

`models/spam_predictor.joblib` contains the fitted pipeline (scaler + Logistic Regression), the ordered list of 57 feature names, the target mapping, the model name, and the scikit-learn version. After reloading, its predictions on the test set exactly match the original predictions. A demo prediction on the first test row gave *legitimate* (actual: *legitimate*).

The model takes the 57 numeric summaries as input, not raw email text. Only load joblib files from trusted sources.

## 9. Limitations

- Spambase was collected in 1999 from one organisation's mail. Features like `word_freq_george` and `word_freq_650` are specific to that corpus and won't generalise to today's email.
- Curation removed duplicates and conflicting rows, so the evaluated population is slightly "cleaner" than real unfiltered email; real-world performance could be lower.
- Only one setting per model was tried (no hyperparameter tuning), so this compares default-ish models, not each algorithm's best.

## 10. Environment

- Python 3.13, scikit-learn 1.9.1 (version saved inside the model bundle — use your own `sklearn.__version__` output)
- Shared course environment (`.venv`, `pyproject.toml`, `uv.lock`) at `Programming-for-AI-2026/`; no separate environment inside `week10`.

## Folder layout

```
week10/
├── README.md
├── compare_classifiers.ipynb
├── compare_classifiers.py
├── data/spambase.zip
├── figures/model_comparison.png
├── models/spam_predictor.joblib
└── reports/
    ├── model_comparison.csv
    ├── final_test_metrics.csv
    ├── confusion_matrix.csv
    └── debugging.md
```
