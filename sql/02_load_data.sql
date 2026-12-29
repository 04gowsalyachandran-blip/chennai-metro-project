-- Run in the mysql command-line client started with --local-infile=1
-- Server setting needed: SET GLOBAL local_infile = 1;
-- Replace DATA_FOLDER with the folder that holds the CSV files.
USE ridershipiq;

LOAD DATA LOCAL INFILE 'DATA_FOLDER/dim_date.csv'
INTO TABLE dim_date
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(Date, Year, Month_No, Month_Name, Financial_Year, FY_Quarter,
 Day_Name, Day_Type, Holiday_Name, Is_Festival_Eve, Season);

LOAD DATA LOCAL INFILE 'DATA_FOLDER/dim_station.csv'
INTO TABLE dim_station
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES;

LOAD DATA LOCAL INFILE 'DATA_FOLDER/dim_ticket.csv'
INTO TABLE dim_ticket
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(Ticket_ID, Ticket_Type, @Description);

LOAD DATA LOCAL INFILE 'DATA_FOLDER/fact_station_daily.csv'
INTO TABLE fact_station_daily
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES;

LOAD DATA LOCAL INFILE 'DATA_FOLDER/fact_hourly.csv'
INTO TABLE fact_hourly
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES;
