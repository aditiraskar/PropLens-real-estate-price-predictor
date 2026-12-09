"""Retrain the model from the Kaggle dataset
'Housing Prices in Metropolitan Areas of India' (ruchi798/housing-prices-in-metropolitan-areas-of-india).
Put the six city CSVs (Mumbai.csv, Delhi.csv, ...) in ./data, then run: python train.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd, xgboost as xgb
from sklearn.metrics import mean_absolute_percentage_error, r2_score
from sklearn.model_selection import train_test_split

AM = ["Gymnasium", "SwimmingPool", "LandscapedGardens", "24X7Security", "PowerBackup", "CarParking", "LiftAvailable",
      "ClubHouse", "Children'splayarea", "VaastuCompliant", "MaintenanceStaff", "Intercom"]
dfs = []
for f in Path("data").glob("*.csv"):
    d = pd.read_csv(f); d["City"] = f.stem; dfs.append(d)
df = pd.concat(dfs)
df = df[(df.Area.between(250, 10000)) & (df.Price > 5e5)]
for a in AM:
    df[a] = (df[a] == 1).astype(int)  # 9 means unknown in the source data
df["pps"] = df.Price / df.Area
df = df[df.pps.between(1500, 100000)]
tr, te = train_test_split(df, test_size=0.2, random_state=42)
city_pps = tr.groupby("City").pps.median()
loc_pps = tr.groupby(["City", "Location"]).pps.median()
cities = sorted(df.City.unique())

def feats(d):
    lp = [loc_pps.get((c, l), city_pps[c]) for c, l in zip(d.City, d.Location)]
    X = pd.DataFrame({"loc_pps": np.log(lp), "log_area": np.log(d.Area.values), "bedrooms": d["No. of Bedrooms"].values,
                      "resale": d.Resale.values})
    for c in cities: X[f"city_{c}"] = (d.City.values == c).astype(int)
    for a in AM: X[a] = d[a].values
    return X

m = xgb.XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8)
m.fit(feats(tr), np.log(tr.Price))
pred = m.predict(feats(te))
print("R2", r2_score(np.log(te.Price), pred), "MAPE", mean_absolute_percentage_error(te.Price, np.exp(pred)))
m.save_model("model/xgb_model.json")
print("Saved native model to model/xgb_model.json (re-export trees for the web/Streamlit app).")
