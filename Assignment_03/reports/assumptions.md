# Assumptions
1. Only UK customers are in scope.
2. Monetary = total valid positive purchases (GBP); not profit, not net of returns.
3. Frequency = distinct purchase invoices.
4. Recency = calendar days from last purchase date to the cutoff.
5. Non-merchandise codes (postage, fees, manual lines) are not products.
6. Repeat purchaser = at least one valid invoice in the month after the cutoff.
7. CustomerID is used only for identity and tie-breaking.
8. Results show association, not the effect of contacting a customer.
