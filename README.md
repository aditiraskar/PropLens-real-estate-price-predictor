@'
# 🏢 PropLens — Real Estate Predictive Analytics & Valuation Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0%2B-red?logo=xgboost&logoColor=white)](https://xgboost.readthedocs.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3%2B-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Plotly](https://img.shields.io/badge/Plotly-5.18%2B-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

An end-to-end real estate market intelligence and valuation platform covering **7 major Indian metropolitan markets** (Mumbai, Delhi-NCR, Bangalore, Chennai, Hyderabad, Kolkata, and Pune) built with Python, XGBoost, and Streamlit.

---

## 📌 Executive Summary & Key Highlights

Unlike traditional property portals that only display asking prices without valuation context, **PropLens** uses tree-based gradient boosting models trained on **59,000+ cleaned property listings** to:
1. **Estimate Fair Market Value** with statistical confidence bounds (±1σ).
2. **Classify Deals** as *Undervalued / Great Deal*, *Fair Market Value*, or *Overpriced*.
3. **Quantify Amenity Premiums** (e.g., assessing the marginal monetary value of security, power backup, or a clubhouse).
4. **Reverse-Calculate Housing Affordability** based on personal income, savings, and loan parameters.

---

## 🏗️ System Architecture & Data Pipeline

```text
┌────────────────────────┐      ┌───────────────────────────┐      ┌─────────────────────────┐
│   Raw Housing Data     │      │   Data Cleaning & EDA     │      │   Feature Engineering   │
│  59,000+ Listings      │ ───► │  • Outlier filtering      │ ───► │  • Target encoding (PPS)│
│  (6 Metros + Pune)     │      │  • Log transformation     │      │  • 12 Amenity flags     │
└────────────────────────┘      │  • Deduplication          │      │  • Empirical Bayes      │
                                └───────────────────────────┘      └─────────────────────────┘
                                                                                │
                                                                                ▼
┌────────────────────────┐      ┌───────────────────────────┐      ┌─────────────────────────┐
│ Streamlit UI Dashboard │      │    Decision Engine        │      │   XGBoost Regressors    │
│ • Valuation & Verdict  │ ◄─── │ • Spread-based deal check │ ◄─── │ • 400 trees per model   │
│ • Market Explorer      │      │ • Dynamic EMI calculation │      │ • Sub-millisecond infer │
│ • Affordability Engine │      │ • Marginal amenity values │      │ • Native JSON weights   │
└────────────────────────┘      └───────────────────────────┘      └─────────────────────────┘


🎯 Key Capabilities
1. 🔍 Price Prediction & Deal Classification
Gradient Boosted Inference: Computes property valuation based on built-up area, bedroom count, property age category, and amenities.
Fair Value Confidence Interval: Provides high- and low-estimate bands derived from model residual variance.
Deal Anomaly Detection: Compares asking price with the confidence spread:
Great Deal: Asking price >10% below lower bound.
Overpriced: Asking price >15% above upper bound.
Fair Value: Within standard market variance.
2. 📊 Amenity Attribution
Deconstructs valuation to quantify the monetary contribution of individual amenities (e.g., Gymnasium, Power Backup, 24x7 Security, Clubhouse, Lift).
3. 🗺️ Locality Market Explorer
Interactive breakdown of price-per-square-foot benchmarks, median ticket sizes, and BHK distributions across hundreds of micro-markets.
4. 💰 Reverse Affordability Calculator
Computes maximum comfortable purchase budget and loan eligibility using the 40% debt-to-income (DTI) benchmark, matching buyers with affordable micro-markets.

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Programming Language** | Python 3.10+ | Core language for data processing, model inference, and application logic |
| **Machine Learning** | XGBoost (`reg:squarederror`) | 400 trees, depth 5–6, learning rate 0.05, log-transformed target |
| **Data Processing & Analytics** | Pandas, NumPy | Log transforms, outlier clipping (1st–99th pps), data hygiene |
| **Feature Engineering** | Empirical Bayes Target Encoding | Locality price-per-sqft smoothed with city-level prior |
| **Data Extraction & Aggregation** | SQL (PostgreSQL syntax) | Window functions, deduplication (`ROW_NUMBER()`), and percentile aggregations |
| **User Interface** | Streamlit, HTML/CSS | Polished emerald-and-graphite multi-page layout |
| **Data Visualization** | Plotly Express & Graph Objects | Interactive price distributions, amenity premium charts, and market ranges |
| **Testing & Quality Assurance** | `unittest`, Streamlit `AppTest` | Automated regression testing and UI flow validation |


🚀 Getting Started

Prerequisites
Python 3.10 or higher
Git
Installation
Clone the repository:

git clone https://github.com/aditiraskar/PropLens-real-estate-price-predictor.git
cd PropLens-real-estate-price-predictor

Create and activate a virtual environment:
Windows (PowerShell):

python -m venv .venv
.\.venv\Scripts\Activate.ps1

macOS / Linux:

python3 -m venv .venv
source .venv/bin/activate

Install dependencies:
pip install -r requirements.txt

Launch the Streamlit app:
python -m streamlit run app.py

The application will open in your browser at http://localhost:8501.


🧪 Testing
Run the automated regression test suite to ensure the decision logic, EMI calculations, and model estimators match benchmark tolerances:
python -m unittest discover -s tests

📂 Project Structure
├── .streamlit/
│   └── config.toml          # Custom theme configuration
├── model/
│   ├── additional-cities.json # Pune model weights and market aggregates
│   ├── encodings.json       # Locality & city target encodings
│   ├── market.json          # 6-metro market stats & BHK distributions
│   └── model.json           # 6-metro 400-tree XGBoost model weights
├── tests/
│   └── test_regression.py   # Automated regression tests
├── add_pune.py              # Pipeline to train and export Pune model
├── app.py                   # Main Streamlit application entry point
├── model_utils.py           # Pure-Python model evaluator & financial formulas
├── requirements.txt         # Project package dependencies
├── styles.css               # Custom CSS design system
├── train.py                 # Multi-city training script
└── ui.py                    # Reusable UI components & chart styling


📜 Dataset & Licensing
6 Metros: Kaggle Housing Prices in Metropolitan Areas of India (Mumbai, Delhi, Bangalore, Chennai, Hyderabad, Kolkata).
Pune Extension: Kaggle Housing Property Prices Pune India by Tushar Tiwari (CC BY-NC-SA 4.0; collected mid-2017 to Feb 2018).
Predictions are educational benchmarks and predictive estimates, not real-time appraisal guarantees.
