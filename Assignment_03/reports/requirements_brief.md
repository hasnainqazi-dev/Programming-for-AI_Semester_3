# Requirements Brief

**Business question:** Which customers should the marketing team contact next month, given a limited budget?

**Deliverable:** A segmentation of UK customers (RFM + K-Means) and a ranked contact list.

**Constraints**
- Cost: GBP 2 per contact, total cap GBP 400.
- Contacts: B = min(200, floor(0.10 x eligible customers)).
- Leakage control: features use only transactions before the cutoff; outcomes come only from the window after it.
- Final assessment (September 2011) is run once, after the configuration is frozen and recorded.

**Success measures:** repeat purchase rate of the selected group, value per selected customer, spending coverage, cluster counts, cost - compared with a highest-Monetary baseline.

**Out of scope:** causal claims, campaign design, individual-level prediction.
