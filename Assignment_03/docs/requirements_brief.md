# Part A – Requirements brief (written BEFORE any model comparison)

## 1. Main decision question
> *At each cutoff date, which at most B = min(200, floor(0.10 × N)) of the N eligible UK customers should the account team contact, and does using k-Means customer groups to share those places produce a better contact list than simply contacting the B highest past spenders?*

## 2. Scope and eligible customers
* Data: UCI Online Retail (DOI 10.24432/C5BW33, CC BY 4.0), **United Kingdom rows only**. Conclusions apply to UK identified customers of this retailer in 2011 and nothing else.
* Eligible at cutoff C: an identified (non-missing CustomerID) UK customer with ≥1 valid positive purchase dated before C. Valid purchase = Quantity>0, UnitPrice>0, invoice not starting with "C", merchandise stock code, not an exact duplicate row.
* A customer whose first purchase is on/after C is **not eligible** and never enters a denominator.

## 3. Measurable objective (defined by us – the brief leaves it open)
| Item | Definition |
|---|---|
| **Contact priority** | Score used to decide who is contacted first. Baseline: past Monetary. Cluster policy: within-cluster composite = 0.5·pct(Monetary)+0.3·pct(Frequency)+0.2·pct(−Recency), computed at the cutoff only. |
| **Main evaluation measure** | *Capture share*: share of all eligible customers' positive purchase value in the following month that is made by the selected customers (value-oriented, matches Sales/Finance). |
| **Secondary measures** | Repeat purchase rate of the list; positive value per selected customer (GBP); actual cost = £2 × contacts. |
| **Coverage measure** | *Cluster coverage* = (number of customer groups that receive ≥1 contact) / k, reported with the contacts per group. |
| **Why they conflict** | Capture share is maximised by contacting the few biggest spenders (one or two groups). Coverage wants every behaviour group represented, which spends places on groups that spend less. |

## 4. Acceptance criteria (the solution must…)
1. Select exactly B distinct eligible customers (B = min(200, floor(0.1N))), cost ≤ £400, no duplicates, same ranking on every rerun.
2. Build every feature only from transactions strictly before the cutoff (asserted in code).
3. Reconcile every row of the raw file in the audit (rows counted once; GBP totals reconciled).
4. Choose representation/k/policy on the development stage (features < 1 Aug, outcomes = August) and freeze them in a Git-committed record before September outcomes are computed.
5. Compare against the baseline using identical eligibility, capacity and observation windows.
6. Report honestly if the cluster policy does not beat the baseline; recommending the baseline is an acceptable outcome.
7. Reload of the saved model reproduces cluster assignments for all final customers; invalid inputs fail loudly.

## 5. Discovering groups vs predicting a label
k-Means is **unsupervised**: there is no target column, the groups are whatever structure the chosen distance finds, and "accuracy" cannot be measured. A supervised model would learn a mapping to a known label (e.g. "bought next month") and be scored against it. Here the groups are only an *input* to a decision rule; the later purchases are used afterwards, as an external check of whether the rule is useful. Silhouette measures cohesion, not business usefulness.

## 6. Stakeholder table
| Stakeholder | Wants | Worries | How the design responds |
|---|---|---|---|
| **Sales** | Contact the largest spenders | Missing big accounts | Monetary is the baseline and is part of the composite score; capture share is the main measure |
| **Account managers** | Contact a variety of buying patterns; groups they can describe | Opaque or tiny groups | Groups profiled in original units with plain labels; quotas guarantee coverage; small-group rule |
| **Finance** | Hard budget, a simple comparator | Spending above £400, unproven complexity | B and £2 cost enforced by assertion; baseline reported side-by-side; cost reported |
| **Customers** | Relevant, not excessive contact; privacy | Being over-contacted, profiled | Only ≤10% contacted, one contact each; CustomerID used only as list key/tie-break, never as a feature; no personal data beyond ID |

### Conflicts and how they are handled
1. **Sales (spend) vs Account managers (variety).** Handled by a *hybrid quota*: half of the places follow group head-count, half follow group spend (compared in development with pure-size/equal/value quotas). The trade-off is made visible by reporting capture share **and** cluster coverage for both policies.
2. **Finance (simplicity) vs Account managers (segmentation complexity).** Clustering is only recommended if it beats the baseline in the development stage *and* final stage; baseline is always reported next to it.
3. **Customers (limited contact) vs Sales (more contacts).** Budget cap is fixed at B; no customer is contacted twice; the policy never exceeds the cap.

## 7. Assumptions
* Later purchases are only a *historical indicator* of value; there are no campaign responses or randomisation, so no causal claim is possible.
* Monetary = gross positive purchases, **not** profit and **not** net of returns; returns are kept in a separate audit.
* Each contact costs £2 and the budget is fixed at ≤£400.
* Non-merchandise stock codes (postage, fees, manual adjustments) are not product spend; exact duplicate rows are data-entry repeats.
* **Needs confirmation by the business:** whether duplicates are real, whether returns should reduce a customer's priority, margin by product, whether one month is the right horizon, consent for contact.
* **What the data can answer:** which lists would have captured more of the next month's purchase value historically. **It cannot answer:** whether contact causes purchases, or profit.
* **Advise against use** if: the list does not beat the baseline on the untouched final month; groups are unstable (low ARI); the customer base differs from UK 2011 retail; or consent/privacy rules prohibit contact.

## 8. Workflow and dependencies
```
raw xlsx (SHA256 recorded)
   │  S1 audit: types, dates, missing IDs, duplicates, cancellations, ≤0 values, large lines
   ▼
classified rows (one exclusion reason per row; cancellations kept in separate audit)
   │  S2 build_rfm(cutoff)  ← LEAK POINT 1: only InvoiceDate < cutoff
   ▼
RFM table @ 1 Aug (dev)  ──► S3 scalers (fit on this table only)   ← LEAK POINT 2: never fit a scaler/cluster on later data
   ▼
k-Means for {raw, log1p} × k=2..6 ──► metrics, profiles, seeds, sensitivity
   ▼
choose design + allocation policy using AUGUST outcomes only ← LEAK POINT 3: outcomes are used only for selection in dev
   ▼
FREEZE: selection_record.md committed to Git
   ▼
refit same procedure on features < 1 Sep ──► lists saved (baseline + cluster)
   ▼
ONLY THEN read September purchases ← LEAK POINT 4 ──► final_outcomes.csv, recommendation
   ▼
joblib bundle + reload / invalid-input checks
```
**Information leakage risks:** (1) using transactions on/after the cutoff in R/F/M; (2) fitting scaler/log/cap percentile on future-inclusive data; (3) tuning on September results; (4) including customers whose first purchase is in the outcome month in the denominator; (5) using CustomerID order as a feature.

## 9. Own words question A
See `docs/reflections.md`.
