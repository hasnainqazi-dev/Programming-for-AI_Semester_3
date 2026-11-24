# Selection Record (frozen before the final September assessment)

- Student: Hasnain Qazi, SAP ID 82739
- Recorded at: 2026-11-24 23:03:04
- Git commit at record time: 3b2b14b
- Raw file SHA256: 43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d
- Cleaning: see reports/audit.csv (348872 clean purchase lines)
- Development cutoff: 2011-08-01 (window: August 2011)
- Final cutoff: 2011-09-01 (window: September 2011) - NOT yet evaluated at this point
- Representation: log1p (StandardScaler then K-Means)
- k: 4; random_state: 42; n_init: 20
- Selection rule: highest silhouette among k=3..6 with smallest cluster >= 3% of customers
- Policy: B=min(200,floor(0.10 N)); quotas proportional to cluster spend share (largest remainder, capped, redistributed); rank by Recency asc, Frequency desc, CustomerID asc
- Baseline: top-B Monetary
- Sensitivity cap (dev 95th pct of Monetary): GBP 3917.96
- Development result (August): cluster policy repeat rate 53.5% vs baseline 73.5%
- No settings may change after this record is committed.
