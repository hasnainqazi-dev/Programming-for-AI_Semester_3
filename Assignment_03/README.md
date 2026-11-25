# Assignment 3: Customer Segmentation and Contact Priorities

**Student:** Hasnain Qazi | **SAP ID:** 82739
**Course:** Programming for AI (BS AI, Semester 3), Riphah International University, Islamabad | **Instructor:** Sir Musharraf
**Dataset:** UCI Online Retail (UK customers, Dec 2010 to Dec 2011)

## What this project does
Builds RFM features (Recency, Frequency, Monetary) from UK purchase history, segments customers with K-Means (Raw vs log1p, k = 2..6), and turns the segments into a budget-limited contact list (B = min(200, floor(10% of customers)) contacts at GBP 2 each, max GBP 400). The list is compared with a highest-Monetary baseline on a development window (August 2011) and a final window (September 2011). No causal claims are made.

## Folder layout
```
Assignment_03/
  Assignment_03_Customer_Segmentation.ipynb   main notebook (A1-A5, B1-B7, C1-C5, D1-D4, E1-E6 + own-words answers; outputs saved)
  Assignment_03_Report.pdf                    written report with 1-page management summary
  data/raw/Online Retail.xlsx                 raw file (not committed, see .gitignore)
  data/processed/                             clean purchase lines, RFM tables
  figures/                                    skew, silhouette/inertia, PCA plots
  reports/                                    audit, cancellations audit, dictionary, decision log, shortlist profiles,
                                              selection record, outcomes, coverage comparison, contact lists
  models/customer_segmentation_bundle.joblib  scaler + K-Means + schema + versions
  requirements.txt, .gitignore, README.md
```

## How to run
1. Put `Online Retail.xlsx` in `data/raw/`.
2. `pip install -r requirements.txt`
3. Open the notebook in `Assignment_03/` and choose **Restart & Run All** (about 1 minute), or:
   `jupyter nbconvert --to notebook --execute --inplace Assignment_03_Customer_Segmentation.ipynb`

Seed 42 everywhere; results are repeatable. Raw file SHA256: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`.

## Key results
| Item | Result |
|---|---|
| Raw rows to clean UK purchase lines | 541,909 to 348,872 (64.4% kept) |
| Customers (dev / final) | 2,845 / 2,986 |
| Chosen model | log1p RFM, StandardScaler, K-Means k = 4 (silhouette 0.374) |
| Seed stability (ARI) | 0.996 to 1.0 |
| Cap sensitivity (ARI) | 0.891 |
| September repeat rate: cluster policy / baseline | 54.0% / 74.0% |
| September value per selected: cluster policy / baseline | GBP 900 / GBP 1,688 |
| September spending coverage: cluster policy / baseline | 27.5% / 51.6% |
| Cost | GBP 400 (200 contacts) |

**Honest finding:** the simple highest-Monetary baseline beat my cluster-quota policy in both windows. The segments describe the customer base well, but past spend alone ranks next-month buyers better. Recommendation: use the baseline list and run a small pilot with a random holdout before using clusters. See notebook Part D4 and the report.

## Important notes
* **Selection record:** `reports/selection_record.md` freezes the settings before the September evaluation. Commit it to git before the final assessment.
* Recency uses calendar dates (a timestamp `.dt.days` would be off by one).
* The raw file date in the logs is the file-copy date, not necessarily the UCI download date.
* AI assistance (Claude) was used and is declared in the notebook (E6, AI use log).
