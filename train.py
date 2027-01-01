<<<<<<< HEAD
"""Validate and summarize the sourced city benchmark dataset.

This project intentionally uses transparent city benchmarks instead of fitting a
machine-learning model to a handful of synthetic property listings.
"""

import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "housing.csv"
OUTPUT_PATH = BASE_DIR / "data" / "dataset_summary.json"
REQUIRED_COLUMNS = {
    "location", "quarter", "price_per_sqft_inr", "previous_quarter",
    "previous_price_per_sqft_inr", "qoq_change_percent", "source",
}


def main():
    data = pd.read_csv(DATA_PATH)
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if data["location"].duplicated().any():
        raise ValueError("Each market should have one row per reporting quarter.")
    for column in ("price_per_sqft_inr", "previous_price_per_sqft_inr", "qoq_change_percent"):
        data[column] = pd.to_numeric(data[column], errors="raise")
    if data.empty or data[list(REQUIRED_COLUMNS - {"location", "quarter", "previous_quarter", "source"})].isna().any().any():
        raise ValueError("Dataset is empty or contains missing benchmark values.")
    if (data["price_per_sqft_inr"] <= 0).any() or (data["previous_price_per_sqft_inr"] <= 0).any():
        raise ValueError("Reported prices must be greater than zero.")

    summary = {
        "reporting_period": sorted(data["quarter"].unique().tolist()),
        "markets": int(data["location"].nunique()),
        "average_city_price_inr_per_sqft": round(float(data["price_per_sqft_inr"].mean()), 2),
        "source": "PropTiger Real Insight: Residential, Q3 2026",
        "source_url": "https://im.proptiger.com/pt-web/Insight_report_July_Sep_2026.pdf#page=9",
        "rows": data.sort_values("location").to_dict(orient="records"),
        "methodology": "Published city average sale price per sq ft; not property-level listings.",
    }
    OUTPUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Validated {summary['markets']} city benchmarks ({summary['reporting_period'][0]}).")
    print(f"Unweighted mean of city benchmarks: INR {summary['average_city_price_inr_per_sqft']:,.0f} per sq ft.")
    print(f"Wrote {OUTPUT_PATH.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
=======
import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor

# ------------------------
# Load Dataset
# ------------------------

df = pd.read_csv("data/housing.csv")

# Features
X = df[[
    "area_sqft",
    "bedrooms",
    "bathrooms",
    "floor",
    "location"
]]

# Target
y = df["price"]

# ------------------------
# Preprocessing
# ------------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "location",
            OneHotEncoder(handle_unknown="ignore"),
            ["location"]
        )
    ],
    remainder="passthrough"
)

# ------------------------
# Model
# ------------------------

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", RandomForestRegressor(
        n_estimators=200,
        random_state=42
    ))
])

# ------------------------
# Train Model
# ------------------------

pipeline.fit(X, y)

# ------------------------
# Save Model
# ------------------------

os.makedirs("model", exist_ok=True)

joblib.dump(
    pipeline,
    "model/house_price_model.pkl"
)

print("✅ Model Trained Successfully!")
>>>>>>> ab114d0d7f127158b361db2a46111c9e7b554ff3
