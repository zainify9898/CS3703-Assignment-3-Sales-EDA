# Cleaning Notes — Sample Superstore (Assignment 3)

**Source file:** `superstore_raw.csv` — downloaded from the public GitHub mirror
`https://raw.githubusercontent.com/dheerajsk26/AWS_Superstore_DataEngineering_Project/main/Sample%20-%20Superstore.csv`
(the Kaggle "Superstore Dataset Final" copy, 9,994 rows × 21 columns).
**Cleaned file:** `superstore_cleaned.csv` — 9,994 rows × 26 columns (21 original + 5 derived).

## What was checked

| Check | Result |
|---|---|
| Rows / columns (raw) | 9,994 rows × 21 columns |
| Missing values | 0 in every column |
| Exact duplicate rows | 0 |
| Duplicate `Row ID` | 0 |
| Duplicate `Order ID` | 4,985 — expected: one order has several lines, so `Order ID` repeats by design |
| Unparseable `Order Date` / `Ship Date` | 0 / 0 |
| Ship Date before Order Date | 0 |
| Negative `Sales` / `Quantity` | 0 / 0 |
| `Discount` outside 0–0.80 | 0 |
| Date range | 3 Jan 2014 – 30 Dec 2017 |
| Countries | United States only |

## Cleaning steps applied (all recorded in `analysis.py`)

1. **Parsed dates** — `Order Date` and `Ship Date` converted from `MM/DD/YYYY` text to
   real dates (0 values failed to parse).
2. **Postal codes fixed** — 449 postal codes had lost a leading zero when read as numbers
   (e.g. `05401` became `5401`). Converted to 5-character text with zero-padding.
   No postal code was dropped.
3. **Exact duplicates removed** — none found, so no rows were dropped.
4. **No rows were deleted at all.** Nothing was missing, nothing was invalid, so the
   cleaned file keeps all 9,994 rows. This was a deliberate choice: dropping rows
   without a reason would have thrown away real sales.

## Derived columns added (used in the analysis)

| Column | Definition |
|---|---|
| `Year` | Year of `Order Date` (2014–2017) |
| `YearMonth` | First day of the order month (for the trend chart) |
| `Month` | Calendar month 1–12 (for seasonality) |
| `Ship Delay (days)` | `Ship Date` − `Order Date` in days (median 4, max 7) |
| `Profit Margin` | `Profit` ÷ `Sales` (per order line) |
| `Discount Bin` | Discount grouped as 0%, 1–10%, …, 71–80% |

## Notes / cautions

- `Discount` only takes the values 0, 0.1, 0.2, …, 0.8 — it is a set price list,
  not a continuous variable. That is why the analysis groups it into bins instead
  of treating it as continuous.
- `Sales`, `Quantity`, `Discount` and `Profit` are per **order line**, not per order.
  Totals in the report are sums over lines; "orders" means distinct `Order ID`s
  (5,009).
- The dataset has no cost, returns, or marketing-spend columns, so the report
  cannot prove *why* a discount was given — it can only show the association
  between discount level and profit. That limitation is stated in the report.
