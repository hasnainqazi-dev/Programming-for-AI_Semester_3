# Outreach Policy (Hasnain Qazi, 82739)

1. **Recommendation:** use the highest-Monetary baseline list (`baseline_list_september_final.csv`) for the next round. In both August and September it had a higher repeat rate and spend coverage than the cluster policy, at the same cost.
2. **Size and cost:** B = min(200, floor(0.10 x N)) = 200 customers at GBP 2 each = GBP 400 (limit GBP 400).
3. **Ranking:** highest past Monetary first; CustomerID breaks exact ties. Each customer has a written reason.
4. **Segments:** the 4 RFM segments (log1p, K-Means) describe the customer base. They are not used to choose the list.
5. **Customers:** one contact per customer per round; remove anyone who opts out; only transaction data is used.
6. **Limit:** later purchases show association, not the effect of contact. No response or profit figures are claimed.
7. **Next step:** a small pilot with a random holdout group to measure the real effect of contacting.
8. **Refresh:** rebuild features each month with the same code and frozen settings; re-check segment profiles for drift.
