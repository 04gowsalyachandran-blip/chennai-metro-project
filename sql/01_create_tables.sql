CREATE DATABASE ridershipiq;
USE ridershipiq;

CREATE TABLE dim_date (
 Date DATE PRIMARY KEY, Year INT, Month_No INT, Month_Name VARCHAR(3),
 Financial_Year VARCHAR(7), FY_Quarter VARCHAR(2), Day_Name VARCHAR(10),
 Day_Type VARCHAR(10), Holiday_Name VARCHAR(60), Is_Festival_Eve VARCHAR(3),
 Season VARCHAR(20), Is_Weekend VARCHAR(3));

CREATE TABLE dim_station (
 Station_ID INT PRIMARY KEY, Station_Name VARCHAR(60), Line VARCHAR(20),
 Is_Interchange VARCHAR(3), Area_Type VARCHAR(30), Zone VARCHAR(10));

CREATE TABLE dim_ticket (
 Ticket_ID INT PRIMARY KEY, Ticket_Type VARCHAR(20));

CREATE TABLE fact_station_daily (
 Date DATE, Station_ID INT, Ticket_ID INT, Passengers INT,
 PRIMARY KEY (Date, Station_ID, Ticket_ID),
 FOREIGN KEY (Date) REFERENCES dim_date(Date),
 FOREIGN KEY (Station_ID) REFERENCES dim_station(Station_ID),
 FOREIGN KEY (Ticket_ID) REFERENCES dim_ticket(Ticket_ID));

CREATE TABLE fact_hourly (
 Date DATE, Hour INT, Passengers INT,
 PRIMARY KEY (Date, Hour),
 FOREIGN KEY (Date) REFERENCES dim_date(Date));
