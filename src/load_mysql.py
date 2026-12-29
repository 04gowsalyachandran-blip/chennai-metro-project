from getpass import getpass
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.types import Date

password = input("MySQL password: ")
url = URL.create("mysql+pymysql", username="root", password=password,
                 host="localhost", database="ridershipiq")
engine = create_engine(url)

tables = ["dim_date", "dim_station", "dim_ticket",
          "fact_hourly", "fact_station_daily"]

for name in tables:
    df = pd.read_csv(f"data/processed/{name}.csv")
    types = {}
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"]).dt.date
        types["Date"] = Date()
    df.to_sql(name, engine, if_exists="replace", index=False,
              chunksize=5000, dtype=types)
    print(name, len(df), "rows loaded")

print("Done")
