# Decision Log

| ID | Decision | Alternatives | Reason |
|---|---|---|---|
| D1 | Cutoffs 1 Aug (dev) and 1 Sep (final) | Random split | Time-ordered split mimics real use and prevents leakage |
| D2 | Frequency = distinct invoices | Count of lines | A basket should count as one visit |
| D3 | Recency by calendar date | Timestamp .dt.days | Timestamp subtraction drops partial days (off by one) |
| D4 | Exclude non-merchandise codes | Keep them | Postage, fees and manual lines are not product demand |
| D5 | Compare Raw and log1p RFM | Raw only | Monetary and Frequency are heavily right-skewed |
| D6 | StandardScaler before K-Means | None | K-Means uses Euclidean distance; scales differ by orders of magnitude |
| D7 | k chosen from 3..6 by silhouette with min cluster share 3% | Choose k=2 | k=2 only splits big from small; 3+ is needed for actions |
| D8 | PCA for display only | Cluster on PCA | Avoid information loss in the model itself |
| D9 | Quotas by cluster spend share, largest remainder, redistribute overflow | Equal quotas | Allocates budget where value sits; deterministic |
| D10 | Baseline = top Monetary | Random | Simple rule a manager would use anyway |
| D11 | Freeze selection record before final run | Tune on final | Final window must stay unseen |
