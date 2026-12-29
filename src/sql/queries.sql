USE ridershipiq;

-- 1. Total passengers
SELECT SUM(Passengers) FROM fact_station_daily;

-- 2. Top 5 busy stations (station split not officially verified)
SELECT s.Station_Name, SUM(f.Passengers) AS Total_Passengers
FROM fact_station_daily f
JOIN dim_station s ON f.Station_ID = s.Station_ID
GROUP BY s.Station_Name
ORDER BY Total_Passengers DESC
LIMIT 5;

-- 3. Peak hours
SELECT Hour, ROUND(AVG(Passengers)) AS Avg_Passengers
FROM fact_hourly
GROUP BY Hour
ORDER BY Avg_Passengers DESC
LIMIT 5;

-- 4. Year-wise passengers (2026-27 has 6 months only)
SELECT d.Financial_Year, SUM(f.Passengers) AS Total_Passengers
FROM fact_station_daily f
JOIN dim_date d ON f.Date = d.Date
GROUP BY d.Financial_Year
ORDER BY d.Financial_Year;