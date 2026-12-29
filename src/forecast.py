
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "outputs" / "results"
CHARTS = ROOT / "outputs" / "charts"
RESULTS.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)
TEST_DAYS = 90
FUTURE_DAYS = 30

# One row per day
hourly = pd.read_csv(DATA / "fact_hourly.csv", parse_dates=["Date"])
date = pd.read_csv(DATA / "dim_date.csv", parse_dates=["Date"])
total = hourly.groupby("Date")["Passengers"].sum()


def calendar(index):
    return pd.DataFrame({"dow": index.dayofweek, "month": index.month}, index=index)


def new_model():
    return RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=42)


def scores(actual, predicted):
    return (round(mean_absolute_error(actual, predicted)),
            round(float(np.sqrt(mean_squared_error(actual, predicted)))))


# ---------- Model 1: predict the next day ----------
X = calendar(total.index)
flags = date.set_index("Date")
X["holiday"] = (flags["Holiday_Name"] != "No Holiday").astype(int)
X["festival_eve"] = (flags["Is_Festival_Eve"] == "Yes").astype(int)
for lag in (1, 7, 14):
    X[f"lag_{lag}"] = total.shift(lag)
X["mean_7"] = total.shift(1).rolling(7).mean()
X = X.dropna()
y = total.loc[X.index]

# Time order split: train on the past, test on the last 90 days
X_train, X_test = X.iloc[:-TEST_DAYS], X.iloc[-TEST_DAYS:]
y_train, y_test = y.iloc[:-TEST_DAYS], y.iloc[-TEST_DAYS:]
predicted = new_model().fit(X_train, y_train).predict(X_test)
baseline = X_test["lag_7"]  # same day last week

pd.DataFrame({"Date": y_test.index, "Actual": y_test.values,
              "Baseline": baseline.values.astype(int),
              "Predicted": predicted.astype(int)}).to_csv(
    RESULTS / "forecast_test.csv", index=False)


# ---------- Model 2: predict 30 days ahead ----------
# Uses only values that are at least 30 days old (35 keeps the same weekday)
def long_features(series):
    F = calendar(series.index)
    for lag in (35, 42, 49):
        F[f"lag_{lag}"] = series.shift(lag)
    F["mean_28"] = series.shift(30).rolling(28).mean()
    return F


F = long_features(total).dropna()
t = total.loc[F.index]
long_pred = new_model().fit(F.iloc[:-TEST_DAYS], t.iloc[:-TEST_DAYS]).predict(F.iloc[-TEST_DAYS:])

future_index = pd.date_range(total.index.max() + pd.Timedelta(days=1), periods=FUTURE_DAYS)
extended = pd.concat([total, pd.Series(np.nan, index=future_index)])
future_X = long_features(extended).loc[future_index]
future = new_model().fit(F, t).predict(future_X)
pd.DataFrame({"Date": future_index, "Predicted": future.astype(int)}).to_csv(
    RESULTS / "forecast_future.csv", index=False)

# ---------- Errors ----------
actual_long = t.iloc[-TEST_DAYS:]
rows = [("Baseline (last week)", 1, *scores(y_test, baseline)),
        ("Random Forest", 1, *scores(y_test, predicted)),
        ("Baseline (5 weeks back)", 30, *scores(actual_long, F["lag_35"].iloc[-TEST_DAYS:])),
        ("Random Forest", 30, *scores(actual_long, long_pred))]
metrics = pd.DataFrame(rows, columns=["Model", "Horizon_Days", "MAE", "RMSE"])
metrics.to_csv(RESULTS / "model_metrics.csv", index=False)

plt.figure(figsize=(13, 5))
plt.plot(y_test.index, y_test.values, label="Actual")
plt.plot(y_test.index, predicted, label="Predicted (next day)")
plt.plot(future_index, future, label="30-day forecast")
plt.legend()
plt.title("Daily passengers: actual and forecast")
plt.tight_layout()
plt.savefig(CHARTS / "08_forecast.png", dpi=150)

print(f"Test period: {y_test.index.min().date()} to {y_test.index.max().date()}")
print(metrics.to_string(index=False))
print("Forecast files saved in outputs/results")