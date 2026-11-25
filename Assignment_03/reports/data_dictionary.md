# Data Dictionary

| Field | Raw / derived | Meaning | Type | Unit | How it is used |
|---|---|---|---|---|---|
| InvoiceNo | raw | Invoice number; leading C = cancellation | text | - | identifier only; counts invoices; never a feature |
| StockCode | raw | Product code | text | - | used to drop non-merchandise codes |
| Description | raw | Product name | text | - | used only to inspect records |
| Quantity | raw | Units on the line | int | units | must be > 0 |
| InvoiceDate | raw | Date and time of the invoice | datetime | - | cutoffs and outcome windows |
| UnitPrice | raw | Price per unit | float | GBP | must be > 0 |
| CustomerID | raw | Customer number | float -> int | - | identifier and final tie-breaker; never a feature |
| Country | raw | Customer country | text | - | filter to United Kingdom; never a feature |
| Value | derived | Quantity x UnitPrice | float | GBP | line spend |
| Recency | derived | Days from last purchase date to cutoff date | int | days | feature |
| Frequency | derived | Distinct purchase invoices before cutoff | int | invoices | feature |
| Monetary | derived | Sum of Value before cutoff (positive purchases only) | float | GBP | feature; not profit, not net of returns |
