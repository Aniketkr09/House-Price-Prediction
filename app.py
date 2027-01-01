<<<<<<< HEAD
"""Northstar: a transparent Indian city housing benchmark calculator."""

from pathlib import Path
import math

import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "housing.csv"
REQUIRED_COLUMNS = {
    "location", "quarter", "price_per_sqft_inr", "previous_quarter",
    "previous_price_per_sqft_inr", "qoq_change_percent", "source",
}
FACILITIES = [
    "Covered parking", "Lift", "24/7 security", "Power backup",
    "Gym", "Swimming pool", "Garden / clubhouse", "Furnished",
]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


def load_markets():
    """Load and validate the published city benchmark data."""
    data = pd.read_csv(DATA_PATH)
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Market data is missing: {', '.join(sorted(missing))}")
    data = data.dropna(subset=["location", "price_per_sqft_inr"])
    data["price_per_sqft_inr"] = pd.to_numeric(data["price_per_sqft_inr"], errors="raise")
    data["previous_price_per_sqft_inr"] = pd.to_numeric(
        data["previous_price_per_sqft_inr"], errors="raise"
    )
    data["qoq_change_percent"] = pd.to_numeric(data["qoq_change_percent"], errors="raise")
    if data.empty or (data["price_per_sqft_inr"] <= 0).any():
        raise ValueError("Market data must contain positive city price benchmarks.")
    return data.sort_values("location").to_dict(orient="records")


def format_inr(value):
    """Format rupees using Indian lakh/crore grouping."""
    value = int(round(value))
    sign = "−" if value < 0 else ""
    digits = str(abs(value))
    if len(digits) <= 3:
        return f"{sign}₹{digits}"
    groups = [digits[-3:]]
    digits = digits[:-3]
    while digits:
        groups.insert(0, digits[-2:])
        digits = digits[:-2]
    return f"{sign}₹{','.join(groups)}"


@app.get("/api/markets")
def markets_api():
    return jsonify(load_markets())


@app.route("/", methods=["GET", "POST"])
def home():
    try:
        markets = load_markets()
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        return render_template("index.html", markets=[], error=f"Market data could not be loaded: {exc}"), 500

    selected_location = request.values.get("location", "Bengaluru")
    selected_location = next(
        (market["location"] for market in markets if market["location"] == selected_location),
        "Bengaluru" if any(m["location"] == "Bengaluru" for m in markets) else markets[0]["location"],
    )
    area_text = request.values.get("area_sqft", "1200")
    bedrooms_text = request.values.get("bedrooms", "2")
    bathrooms_text = request.values.get("bathrooms", "2")
    floor_text = request.values.get("floor", "3")
    adjustment_text = request.values.get("adjustment", "0")
    selected_facilities = request.values.getlist("facilities")
    area = 1200.0
    error = None
    result = None

    if request.method == "POST":
        try:
            area = float(area_text)
            if not math.isfinite(area) or not 200 <= area <= 20000:
                raise ValueError("Enter a property area between 200 and 20,000 sq ft.")
            bedrooms = int(bedrooms_text)
            bathrooms = int(bathrooms_text)
            floor = int(floor_text)
            adjustment = float(adjustment_text)
            if not 1 <= bedrooms <= 10 or not 1 <= bathrooms <= 10:
                raise ValueError("Bedrooms and bathrooms must be between 1 and 10.")
            if not 0 <= floor <= 100:
                raise ValueError("Floor must be between 0 and 100.")
            if not math.isfinite(adjustment) or not -30 <= adjustment <= 30:
                raise ValueError("Your adjustment must be between −30% and +30%.")
            selected_facilities = [item for item in selected_facilities if item in FACILITIES]
        except (TypeError, ValueError) as exc:
            error = str(exc) or "Enter a valid property area."

    market = next(m for m in markets if m["location"] == selected_location)
    try:
        bedrooms = int(bedrooms_text)
    except (TypeError, ValueError):
        bedrooms = 2
    try:
        bathrooms = int(bathrooms_text)
    except (TypeError, ValueError):
        bathrooms = 2
    try:
        floor = int(floor_text)
    except (TypeError, ValueError):
        floor = 3
    try:
        adjustment = float(adjustment_text)
        if not math.isfinite(adjustment):
            adjustment = 0
    except (TypeError, ValueError):
        adjustment = 0
    if request.method == "POST" and not error:
        area = min(20000, max(200, area))
        adjustment = min(30, max(-30, adjustment))
        adjusted_rate = float(market["price_per_sqft_inr"]) * (1 + adjustment / 100)
        value = area * adjusted_rate
        result = {
            "location": selected_location,
            "area_sqft": area,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "floor": floor,
            "facilities": selected_facilities,
            "adjustment": adjustment,
            "price_per_sqft": adjusted_rate,
            "estimated_value": value,
            "formatted_value": format_inr(value),
            "formatted_rate": format_inr(adjusted_rate),
            "quarter": market["quarter"],
            "qoq_change_percent": float(market["qoq_change_percent"]),
        }

    return render_template(
        "index.html",
        markets=markets,
        selected_location=selected_location,
        area=area_text,
        error=error,
        result=result,
        selected_market=market,
        facilities=FACILITIES,
        bedrooms=bedrooms,
        bathrooms=bathrooms,
        floor=floor,
        adjustment=adjustment,
        selected_facilities=selected_facilities,
        format_inr=format_inr,
    )


if __name__ == "__main__":
    app.run(debug=False)
=======
from flask import Flask, render_template, request
import pandas as pd
import joblib

app = Flask(__name__)

# ------------------------
# Load Model
# ------------------------

model = joblib.load("model/house_price_model.pkl")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    area = float(request.form["area_sqft"])
    bedrooms = int(request.form["bedrooms"])
    bathrooms = int(request.form["bathrooms"])
    floor = int(request.form["floor"])
    location = request.form["location"]

    input_data = pd.DataFrame({
        "area_sqft": [area],
        "bedrooms": [bedrooms],
        "bathrooms": [bathrooms],
        "floor": [floor],
        "location": [location]
    })

    prediction = model.predict(input_data)[0]

    prediction = f"₹ {prediction:,.0f}"

    return render_template(
        "index.html",
        prediction=prediction
    )


if __name__ == "__main__":
    app.run(debug=True)
>>>>>>> ab114d0d7f127158b361db2a46111c9e7b554ff3
