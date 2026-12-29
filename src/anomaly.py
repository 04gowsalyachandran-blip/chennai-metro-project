
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "outputs" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

hourly = pd.read_csv(DATA / "fact_hourly.csv", parse_dates=["Date"])
date = pd.read_csv(DATA / "dim_date.csv", parse_dates=["Date"])
df = hourly.groupby("Date")["Passengers"].sum().rename("Actual").reset_index()
df = df.merge(date[["Date", "Day_Name", "Holiday_Name"]], on="Date")

# Expected value = median of the previous 8 same weekdays
df["Expected"] = df.groupby("Day_Name")["Actual"].transform(
    lambda s: s.shift(1).rolling(8).median())
df = df.dropna(subset=["Expected"])
df["Deviation_Pct"] = (df["Actual"] - df["Expected"]) / df["Expected"] * 100

# Robust z-score (median and MAD are not distorted by extreme days)
median = df["Deviation_Pct"].median()
mad = (df["Deviation_Pct"] - median).abs().median()
df["Z_Score"] = (df["Deviation_Pct"] - median) / (1.4826 * mad)
df["Flag"] = "Normal"
df.loc[df["Z_Score"] > 3.5, "Flag"] = "Spike"
df.loc[df["Z_Score"] < -3.5, "Flag"] = "Drop"

out = df[df["Flag"] != "Normal"].copy()
out["Expected"] = out["Expected"].round().astype(int)
out[["Deviation_Pct", "Z_Score"]] = out[["Deviation_Pct", "Z_Score"]].round(2)
out = out[["Date", "Actual", "Expected", "Deviation_Pct", "Z_Score",
           "Flag", "Day_Name", "Holiday_Name"]]
out.to_csv(RESULTS / "anomalies.csv", index=False)

print(f"Days checked: {len(df)}")
print(out["Flag"].value_counts().to_string())
print("\nTen largest anomalies:")
print(out.reindex(out["Z_Score"].abs().sort_values(ascending=False).index)
         .head(10).to_string(index=False))