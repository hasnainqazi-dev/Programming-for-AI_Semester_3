# Assumptions

1. Only UK customers are in scope, because the contact budget and prices are in GBP.
2. A customer is anyone with a valid CustomerID and at least one clean purchase before the cutoff.
3. Frequency counts distinct invoices, not lines, so a large basket counts once.
4. Recency is measured between calendar dates (time of day ignored).
5. Cancellations are not netted off purchases; cancelled invoices are excluded entirely (conservative, documented in audit.csv).
6. A repeat purchase means at least one clean purchase invoice inside the evaluation window.
7. The data are a historical sample; results describe association, not the causal effect of contacting someone.
8. The file was not modified after download; its SHA256 is stored in the audit and the selection record.
