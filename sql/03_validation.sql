USE ridershipiq;

-- Total: expected 376393135
SELECT SUM(Passengers) AS total_passengers FROM fact_station_daily;

-- Daily mismatch between station and hourly totals: expected no rows
SELECT a.Date, a.total, b.total
FROM (SELECT Date, SUM(Passengers) AS total FROM fact_station_daily GROUP BY Date) a
JOIN (SELECT Date, SUM(Passengers) AS total FROM fact_hourly GROUP BY Date) b
ON a.Date = b.Date
WHERE a.total <> b.total;

-- Dates missing from either fact table: expected no rows
SELECT d.Date FROM dim_date d
WHERE NOT EXISTS (SELECT 1 FROM fact_station_daily s WHERE s.Date = d.Date)
   OR NOT EXISTS (SELECT 1 FROM fact_hourly h WHERE h.Date = d.Date);

-- Missing values: expected 0 (Is_Weekend excluded, not in the source CSV)
SELECT 'dim_date' AS table_name,
       SUM(Year IS NULL OR Month_No IS NULL OR Month_Name IS NULL
        OR Financial_Year IS NULL OR FY_Quarter IS NULL OR Day_Name IS NULL
        OR Day_Type IS NULL OR Holiday_Name IS NULL
        OR Is_Festival_Eve IS NULL OR Season IS NULL) AS missing_rows
FROM dim_date
UNION ALL SELECT 'dim_station', SUM(Station_Name IS NULL OR Line IS NULL
       OR Is_Interchange IS NULL OR Area_Type IS NULL OR Zone IS NULL)
FROM dim_station
UNION ALL SELECT 'dim_ticket', SUM(Ticket_Type IS NULL) FROM dim_ticket
UNION ALL SELECT 'fact_station_daily', SUM(Passengers IS NULL) FROM fact_station_daily
UNION ALL SELECT 'fact_hourly', SUM(Passengers IS NULL) FROM fact_hourly;
