# Requirements Brief (Hasnain Qazi, 82739)

**Decision question:** Does K-Means grouping help choose a better contact list than picking the top past spenders?

**Eligible customers:** UK customers with a CustomerID and at least one valid purchase (Quantity > 0, UnitPrice > 0, invoice not starting with C) before the cutoff.

**Objective:** choose B = min(200, floor(0.10 x N)) customers. Main measure: next-month repeat purchase rate. Coverage measure: share of all eligible customers' next-month spend captured by the list. Also report spend per selected customer, customers per cluster and cost.

**Constraints:** GBP 2 per contact, total at most GBP 400; list is deterministic, ranked, unique, with a reason for each customer.

**Time order:** development = features before 2011-08-01, outcomes in August 2011; final = features before 2011-09-01, outcomes in September 2011. Procedure fixed before September is examined.

**Acceptance:** no future data in features; scaling before K-Means; raw vs log1p and k = 2..6 compared; fair baseline; honest recommendation even if clustering loses.

**Out of scope:** causal claims, profit, campaign design, non-UK customers.
