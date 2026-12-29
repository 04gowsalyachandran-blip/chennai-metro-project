
from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # save charts to files, do not open windows
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
CHARTS = ROOT / "outputs" / "charts"
RESULTS = ROOT / "outputs" / "results"
CHARTS.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)

daily = pd.read_csv(DATA / "integrated_station_daily.csv", parse_dates=["Date"])
hourly = pd.read_csv(DATA / "fact_hourly.csv", parse_dates=["Date"])
date = pd.read_csv(DATA / "dim_date.csv", parse_dates=["Date"])

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def save(name, title, ylabel=None):
    plt.title(title)
    if ylabel:
        plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=150)
    plt.close()
    print("Saved", name)


# 1. Monthly trend
monthly = daily.groupby(daily["Date"].dt.to_period("M"))["Passengers"].sum()
plt.figure(figsize=(12, 5))
plt.plot(monthly.index.to_timestamp(), monthly.values / 1e5, marker="o")
save("01_monthly_trend.png", "Monthly passenger flow", "Passengers (lakh)")

# 2. Financial year totals (2026-27 has only Apr-Sep)
fy = daily.groupby("Financial_Year")["Passengers"].sum()
plt.figure(figsize=(8, 5))
labels = [y + " (Apr-Sep)" if y == "2026-27" else y for y in fy.index]
plt.bar(labels, fy.values / 1e7)
save("02_financial_year.png", "Passengers by financial year", "Passengers (crore)")

# 3. Ticket type share by month
ticket = daily.pivot_table(index=daily["Date"].dt.to_period("M"),
                           columns="Ticket_Type", values="Passengers",
                           aggfunc="sum").fillna(0)
share = ticket.div(ticket.sum(axis=1), axis=0) * 100
share.index = share.index.astype(str)
share.plot(kind="bar", stacked=True, figsize=(14, 5), width=0.9)
save("03_ticket_share.png", "Ticket type share by month", "Share (%)")

# 4. Average passengers in each hour
by_hour = hourly.groupby("Hour")["Passengers"].mean()
plt.figure(figsize=(10, 5))
plt.bar(by_hour.index, by_hour.values)
plt.xticks(by_hour.index)
plt.xlabel("Hour of day")
save("04_hourly_average.png", "Average passengers per hour", "Passengers")

# 5. Heatmap: day of week x hour
hd = hourly.merge(date[["Date", "Day_Name"]], on="Date")
heat = hd.pivot_table(index="Day_Name", columns="Hour",
                      values="Passengers", aggfunc="mean").reindex(DAYS)
plt.figure(figsize=(13, 5))
sns.heatmap(heat, cmap="YlOrRd")
save("05_day_hour_heatmap.png", "Average passengers: day and hour")

# 6. Weekday, Saturday, Sunday and Holiday (daily average)
day_total = daily.groupby(["Date", "Day_Type"])["Passengers"].sum().reset_index()
by_type = day_total.groupby("Day_Type")["Passengers"].mean().sort_values(ascending=False)
plt.figure(figsize=(8, 5))
plt.bar(by_type.index, by_type.values)
save("06_day_type.png", "Daily average by day type", "Passengers")

# 7. Top 10 stations (station values are not yet verified)
stations = daily.groupby("Station_Name")["Passengers"].sum().sort_values(ascending=False)
top10 = stations.head(10)[::-1]
plt.figure(figsize=(10, 6))
plt.barh(top10.index, top10.values / 1e5)
plt.xlabel("Passengers (lakh)")
save("07_top10_stations.png", "Top 10 stations (unverified station data)")

# Key numbers for the report
per_day = daily.groupby("Date")["Passengers"].sum()
findings = {
    "Total passengers": f"{per_day.sum():,}",
    "Daily average": f"{per_day.mean():,.0f}",
    "Highest month": f"{monthly.idxmax()} : {monthly.max():,}",
    "Lowest month": f"{monthly.idxmin()} : {monthly.min():,}",
    "Highest day": f"{per_day.idxmax().date()} : {per_day.max():,}",
    "Lowest day": f"{per_day.idxmin().date()} : {per_day.min():,}",
    "Peak hour (hour starting)": f"{by_hour.idxmax()}:00 : {by_hour.max():,.0f}",
    "Busiest station (unverified)": f"{stations.index[0]} : {stations.iloc[0]:,}",
}
for y in ["2024-25", "2025-26"]:
    prev = f"{int(y[:4]) - 1}-{y[2:4]}"
    findings[f"Growth FY {y}"] = f"{(fy[y] / fy[prev] - 1) * 100:.1f}%"

pd.DataFrame(findings.items(), columns=["Measure", "Value"]).to_csv(
    RESULTS / "key_findings.csv", index=False)
print()
for measure, value in findings.items():
    print(f"{measure}: {value}")