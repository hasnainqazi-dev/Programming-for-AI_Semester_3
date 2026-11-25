# Decision Log

| ID | Stage | Decision | Reason / evidence | Status |
|---|---|---|---|---|
| D01 | A (before models) | Use UK transactions only | The brief defines UK customers as the target group | Fixed |
| D02 | A (before models) | Features = Recency, Frequency, Monetary | They describe buying behaviour per customer | Fixed |
| D03 | A (before models) | Do not use CustomerID, InvoiceNo or Country as features | They are labels, not measures of similarity | Fixed |
| D04 | A (before models) | StandardScaler before K-Means | K-Means uses distance; R, F and M have very different scales | Fixed |
| D05 | A (before models) | Compare raw RFM and log1p RFM | Spend and frequency are expected to be very skewed | To investigate |
| D06 | A (before models) | Test k = 2 to 6, seed 42, n_init = 20 | Compare different numbers of groups fairly | To investigate |
| D07 | A (before models) | Baseline = top-B past Monetary, CustomerID breaks ties | Simple rule a manager would use anyway | Fixed |
| D08 | A (before models) | Freeze the full procedure before September | September results must not change my choices | Fixed |
| P1 | A (my plan before AI code) | RFM: keep valid rows before cutoff; per customer take last date (calendar days to cutoff), count distinct invoices, sum Quantity x UnitPrice | Written in my own words before asking AI to draft code | Plan |
| P2 | A (my plan before AI code) | Policy: give each cluster places in proportion to its share of past spend, round with largest remainder, never more than the cluster size, move unused places to other clusters | Written in my own words before asking AI to draft code | Plan |
| D09 | C (development) | Chosen design: log1p RFM, k = 4, seed 42, n_init 20 | Best silhouette among k = 3..6 with every group >= 3%; clear medians; ARI >= 0.99 across seeds; stable under 95th pct cap | Fixed |
| D10 | C (development) | Rejected: raw RFM k = 2 (and raw k = 4) | Highest silhouette, but a group of only about 21-24 customers; not usable by account managers | Rejected |
| D11 | C (development) | Rejected: log1p k = 2 | Higher silhouette but only splits active vs inactive; too broad for contact planning | Rejected |
| D12 | C (development) | Keep Monetary uncapped | Cap changes little; capping would hide real top spenders | Fixed |
| D13 | D (August, development) | Policy first choice: quotas by cluster spend share; rank Recency asc, Frequency desc, CustomerID asc | August: cluster repeat rate 53.5% vs baseline 73.5%; coverage 24.3% vs 51.8% | Kept (no change) |
| D14 | D (August, development) | Main measure = repeat purchase rate; coverage = share of eligible spend; zero denominator -> NaN | Defined before the final run | Fixed |
