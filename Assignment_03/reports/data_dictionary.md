# Data Dictionary

| Field | Source / derived | Meaning | Type | Note |
|---|---|---|---|---|
| InvoiceNo | raw | Invoice number; a leading C marks a cancellation | text | read as text (mixed int/str in the file) |
| StockCode | raw | Product code | text | non-merchandise codes removed (POST, DOT, M, C2, BANK CHARGES, PADS, D, S, AMAZONFEE, B, CRUK, gift_*) |
| Description | raw | Product name | text | not used |
| Quantity | raw | Units per line | int | must be > 0 |
| InvoiceDate | raw | Invoice timestamp | datetime | used for cutoffs and windows |
| UnitPrice | raw | Price per unit in GBP | float | must be > 0 |
| CustomerID | raw | Customer identifier | float -> int | rows without it are dropped |
| Country | raw | Customer country | text | UK only |
| Value | derived | Quantity x UnitPrice (GBP) | float | line spend |
| Recency | derived | Days from the customer's last purchase date to the cutoff date | int | dates normalised to midnight (no timestamp off-by-one) |
| Frequency | derived | Number of distinct purchase invoices before the cutoff | int | |
| Monetary | derived | Sum of Value before the cutoff (GBP) | float | positive purchases only |
