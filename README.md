# Chennai Metro Passenger Ridership Analytics (RidershipIQ)

Internship project analysing Chennai Metro ridership with MySQL and Power BI.

## My contribution (Member 3)
MySQL database, SQL queries, data validation, data model, DAX and dashboard.

## Status
- Done: MySQL database, data loading, validation, KPI queries, Power BI relationships
- Pending: DAX measures, four dashboard pages, final report

## Data
1 April 2023 to 30 September 2026. CSV files are not included in this repository.

| Table | Rows |
|---|---|
| dim_date | 1279 |
| dim_station | 41 |
| dim_ticket | 3 |
| fact_station_daily | 152315 |
| fact_hourly | 23022 |

## Results
- Total passengers: 376,393,135
- No daily mismatch between hourly and station-level totals

| Financial year | Passengers |
|---|---|
| 2023-24 | 97,137,553 |
| 2024-25 | 106,008,387 |
| 2025-26 | 114,605,653 |
| 2026-27 (April to September only) | 58,641,542 |

Station-level data is unverified.

## How to reproduce
1. Run `sql/01_create_tables.sql`.
2. Load the CSV files with `sql/02_load_data.sql`.
3. Run `sql/03_validation.sql` and `sql/04_kpi_queries.sql`.
