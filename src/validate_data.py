
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Read the four files
date = pd.read_excel(RAW / "dim_date.xlsx")
station = pd.read_excel(RAW / "dim_station.xlsx")
hourly = pd.read_excel(RAW / "fact_hourly.xlsx")
daily = pd.read_excel(RAW / "fact_station_daily.xlsx")

# 2. Run the checks
results = []

def check(name, ok):
    results.append({"Check": name, "Result": "PASS" if ok else "FAIL"})
    print(f"{'PASS' if ok else 'FAIL'}  {name}")

tables = {"dim_date": date, "dim_station": station,
          "fact_hourly": hourly, "fact_station_daily": daily}
for name, df in tables.items():
    print(f"\n{name}: {df.shape[0]} rows, {df.shape[1]} columns")
    check(f"{name}: no missing values", df.isna().sum().sum() == 0)
    check(f"{name}: no duplicate rows", not df.duplicated().any())

print()
check("Date is unique in dim_date", date["Date"].is_unique)
check("Station_ID is unique", station["Station_ID"].is_unique)
check("Date + Hour is unique", not hourly.duplicated(["Date", "Hour"]).any())
check("Date + Station + Ticket is unique",
      not daily.duplicated(["Date", "Station_ID", "Ticket_ID"]).any())
all_days = pd.date_range(date["Date"].min(), date["Date"].max())
check("No missing dates", len(all_days.difference(date["Date"])) == 0)
check("All fact dates exist in dim_date",
      daily["Date"].isin(date["Date"]).all() and hourly["Date"].isin(date["Date"]).all())
check("All stations exist in dim_station",
      daily["Station_ID"].isin(station["Station_ID"]).all())
check("No negative passenger counts",
      (daily["Passengers"] >= 0).all() and (hourly["Passengers"] >= 0).all())

hour_total = hourly.groupby("Date")["Passengers"].sum()
station_total = daily.groupby("Date")["Passengers"].sum()
check("Hourly total = station total on every day", hour_total.equals(station_total))

# 3. Add derived columns (original values are not changed)
ticket = pd.DataFrame({"Ticket_ID": [1, 2, 3],
                       "Ticket_Type": ["Closed Loop", "QR", "NCMC"]})
date["Is_Weekend"] = date["Day_Name"].isin(["Saturday", "Sunday"]).map({True: "Yes", False: "No"})

# 4. Save clean files
date.to_csv(OUT / "dim_date.csv", index=False)
station.to_csv(OUT / "dim_station.csv", index=False)
ticket.to_csv(OUT / "dim_ticket.csv", index=False)
hourly.to_csv(OUT / "fact_hourly.csv", index=False)
daily.to_csv(OUT / "fact_station_daily.csv", index=False)

integrated = (daily.merge(date, on="Date", how="left")
                   .merge(station, on="Station_ID", how="left")
                   .merge(ticket, on="Ticket_ID", how="left"))
check("Integrated data keeps the same row count", len(integrated) == len(daily))
integrated.to_csv(OUT / "integrated_station_daily.csv", index=False)
pd.DataFrame(results).to_csv(OUT / "validation_results.csv", index=False)

print(f"\nTotal passengers: {daily['Passengers'].sum():,}")
failed = sum(r["Result"] == "FAIL" for r in results)
print(f"Checks: {len(results)}, failed: {failed}")
print(f"Clean files saved in: {OUT}")