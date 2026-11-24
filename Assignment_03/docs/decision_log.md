# Decision log

Entries are appended in time order. Entry 1 was written before any model comparison.

## D1 — 2026-11-24 — Objective and design intent (before comparing models)
*My intent, in my own words, before asking an AI tool to draft code:*
- I will treat a customer as "valuable to contact" if they are likely to make positive purchases next month, and I will measure that as the **share of next-month purchase value** captured by the B contacted customers (capture share). Coverage = how many of the k behaviour groups get at least one contact.
- I expect the plain "top B by Monetary" baseline to be strong, because past spend persists. I expect clusters to help only if they find customers the baseline misses (e.g. frequent, recent but moderate-spend customers).
- Recency = whole calendar days between the latest valid purchase date and the cutoff (brief: 20 Jul → 1 Aug = 12 days). Frequency = distinct valid invoices. Monetary = sum of valid positive line values in GBP; cancellations are excluded from Monetary but kept in a separate audit.
- Row exclusion is a waterfall so each row is counted once: non-UK → missing CustomerID → exact duplicate → cancellation invoice → non-merchandise stock code → Quantity ≤ 0 or UnitPrice ≤ 0.
- Representations to compare: StandardScaler(raw RFM) and StandardScaler(log1p(RFM)); k = 2…6; seed 42, n_init = 20.
- Candidate allocation rules to compare on **August only**: proportional-to-size, equal, proportional-to-spend, hybrid 50/50; within-group ranking by Monetary or the composite score. First guess: hybrid + composite.
- I will not use anything from September until the selection record is committed.

*Evidence:* none yet (this entry precedes the comparison).
