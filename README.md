<<<<<<< HEAD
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
=======
# 🏠 House Price Prediction System

> An intelligent Machine Learning application that predicts the estimated selling price of a house based on key property attributes such as location, area, number of bedrooms, bathrooms, and floors. The project demonstrates the complete end-to-end Machine Learning workflow, from data preprocessing and model training to deployment through an interactive web application.

---

# 📖 Overview

The **House Price Prediction System** is a Machine Learning-based application developed to estimate residential property prices using historical housing data. By analyzing important property characteristics, the system generates accurate price predictions that can assist homebuyers, real estate agents, property sellers, and investors in making informed decisions.

The project covers the complete Machine Learning lifecycle, including data preprocessing, exploratory data analysis (EDA), feature engineering, model training, performance evaluation, model serialization, and deployment with **Streamlit**.

---

# 🎯 Problem Statement

Property prices depend on multiple factors such as location, area, number of rooms, amenities, and market trends. Estimating house prices manually can be challenging, inconsistent, and highly dependent on individual expertise.

There is a need for an intelligent prediction system capable of learning from historical housing data and providing reliable price estimates based on property features.

---

# 💡 Proposed Solution

The House Price Prediction System utilizes Machine Learning algorithms to analyze historical housing data and predict property prices based on user inputs.

The system performs the following tasks:

- Data preprocessing and cleaning
- Exploratory Data Analysis (EDA)
- Feature engineering
- Model training using regression algorithms
- Model evaluation using regression metrics
- Model serialization with Pickle
- Real-time prediction through an interactive Streamlit web application

This automated approach enables users to estimate property values quickly, accurately, and efficiently.

---

# 🎯 Objectives

- Analyze housing market data to identify factors influencing property prices
- Clean and preprocess the dataset for Machine Learning
- Train and evaluate a predictive regression model
- Minimize prediction errors using appropriate evaluation metrics
- Deploy the trained model as an interactive web application
- Provide users with instant house price predictions

---

# ✨ Key Features

- 🏡 Predict house prices based on property details
- 📍 Location-based price estimation
- 📐 Area (Square Feet) input
- 🛏 Number of Bedrooms
- 🚿 Number of Bathrooms
- 🏢 Floor Information
- ⚡ Real-time predictions
- 🌐 Interactive Streamlit interface
- 💾 Trained model saved using Pickle
- 📊 Easy-to-use and responsive application

---

# 🛠️ Technology Stack

| Category | Technologies |
|----------|--------------|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib |
| Machine Learning | Scikit-learn |
| Model Deployment | Streamlit |
| Model Serialization | Pickle |

---

# ⚙️ Machine Learning Workflow

The project follows a complete Machine Learning pipeline:

1. Data Collection
2. Data Cleaning
3. Exploratory Data Analysis (EDA)
4. Feature Engineering
5. Model Training
6. Model Evaluation
7. Model Serialization using Pickle
8. Streamlit Web Application Deployment

---

# 📂 Project Structure

```text
House-Price-Prediction/
│
├── housing_data.csv          # Dataset
├── train.py                  # Model training script
├── app.py                    # Streamlit application
├── house_model.pkl           # Trained ML model
├── requirements.txt          # Project dependencies
└── README.md                 # Project documentation
```

---

# 🚀 Installation

### Clone the Repository

```bash
git clone https://github.com/Aniketkr09/House-Price-Prediction.git
```

### Navigate to the Project Directory

```bash
cd House-Price-Prediction
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🧠 Train the Model

```bash
python train.py
```

This command trains the Machine Learning model and generates:

- `house_model.pkl`

---

# ▶️ Run the Application

```bash
streamlit run app.py
```

After running the application, open the local URL displayed in the terminal to access the web interface.

---

# 📊 Input Features

The model predicts house prices using the following property attributes:

- 📍 Location
- 📐 Area (Square Feet)
- 🛏 Number of Bedrooms
- 🚿 Number of Bathrooms
- 🏢 Floor Number

---

# 📈 Output

The application returns the **estimated selling price** of the property based on the provided information.

---

# 📦 Model File

## `house_model.pkl`

The **house_model.pkl** file is the trained Machine Learning model serialized using Python's **Pickle** module.

It stores the learned parameters of the trained regression model, allowing the application to make predictions without retraining the model every time.

---

# 🌟 Future Enhancements

- Improve prediction accuracy with larger datasets
- Add additional property features (age, parking, amenities, etc.)
- Integrate real-time real estate market data
- Support multiple regression algorithms for comparison
- Deploy the application on Streamlit Community Cloud
- Build REST APIs using Flask or FastAPI
- Add interactive price trend visualizations
- Implement location maps using Google Maps API
- Add house recommendation functionality

---

# 🎓 Learning Outcomes

This project demonstrates practical knowledge of:

- Machine Learning Regression
- Data Preprocessing
- Feature Engineering
- Exploratory Data Analysis (EDA)
- Model Evaluation
- Scikit-learn
- Python Programming
- Streamlit Application Development
- Model Serialization with Pickle
- End-to-End Machine Learning Pipeline

---

# 🤝 Contributing

Contributions are welcome!

Feel free to fork the repository, improve the project, and submit a pull request.

---

# 📄 License

This project is developed for educational and portfolio purposes.

---

## ⭐ If you found this project useful, consider giving it a Star on GitHub!
>>>>>>> ab114d0d7f127158b361db2a46111c9e7b554ff3
