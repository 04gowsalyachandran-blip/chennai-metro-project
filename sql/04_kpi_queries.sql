USE ridershipiq;

-- Financial year totals
SELECT d.Financial_Year, SUM(f.Passengers) AS total
FROM fact_station_daily f JOIN dim_date d ON f.Date = d.Date
GROUP BY d.Financial_Year ORDER BY d.Financial_Year;

-- Ticket totals by month
SELECT DATE_FORMAT(f.Date, '%Y-%m') AS month, t.Ticket_Type,
       SUM(f.Passengers) AS total
FROM fact_station_daily f JOIN dim_ticket t ON f.Ticket_ID = t.Ticket_ID
GROUP BY month, t.Ticket_Type ORDER BY month, t.Ticket_Type;

-- Top 10 stations (station data is unverified)
SELECT s.Station_Name, SUM(f.Passengers) AS total
FROM fact_station_daily f JOIN dim_station s ON f.Station_ID = s.Station_ID
GROUP BY s.Station_Name ORDER BY total DESC LIMIT 10;
