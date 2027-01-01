# Northstar — India Property Benchmarks

A responsive Flask app for comparing reported average residential sale prices in eight Indian markets and calculating a transparent area-based reference estimate. The interface includes a live estimate, adjustable area slider, Q2-to-Q3 comparison chart, city index cards, and source notes.

## Run locally

Requires Python 3.10 or later.

```powershell
cd "C:\Programing\Projects\House Price Prediction"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python train.py
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Keep the terminal open while the app is running. On macOS or Linux, activate the environment with `source .venv/bin/activate`.

## Data and estimate method

`data/housing.csv` contains Q2 and Q3 2026 average residential sale prices (INR per sq ft) for Ahmedabad, Bengaluru, Chennai, Delhi NCR, Hyderabad, Kolkata, Mumbai MMR, and Pune. Values are transcribed from PropTiger's *Real Insight: Residential, July–September 2026*, page 8. The app calculates:

```text
indicative property value = entered area × reported city average sale price × your optional adjustment
```

The form also captures bedrooms, bathrooms, floor, and selected facilities so the estimate includes your property's profile. Since the published dataset does not include property-level comparisons, those details are shown with the estimate but do not receive invented price premiums. The optional −30% to +30% adjustment is user-controlled and starts at 0%.

The city averages are real reported market benchmarks, not a quote for a specific property or current asking prices. The app intentionally does not claim machine-learning accuracy: the available public data is a set of city-level aggregate benchmarks, not enough verified property-level records to train a responsible house-price model. The result does not adjust for locality, property type, age, floor, amenities, or differences in saleable area. Refer to the original [PropTiger report](https://im.proptiger.com/pt-web/Insight_report_July_Sep_2026.pdf#page=9) for context and limitations.

Run `python train.py` to validate the CSV and write a summary to `data/dataset_summary.json`.

## Project structure

```text
app.py                    Flask routes, market data, calculator, JSON API
train.py                  Dataset validation and summary generation
data/housing.csv          Sourced quarterly city benchmarks
data/dataset_summary.json Generated data summary (after train.py)
templates/index.html      Responsive market dashboard
static/style.css          Visual design and responsive layouts
static/app.js             Live calculator, city comparison chart, interactions
requirements.txt          Python dependencies
```

JSON API: `GET /api/markets` returns the sourced benchmark rows.
