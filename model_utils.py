"""Loads the exported XGBoost trees and runs predictions in pure Python."""
import json, math
from pathlib import Path

M = Path(__file__).parent / "model"
MODEL = json.loads((M / "model.json").read_text())
ENC = json.loads((M / "encodings.json").read_text())
MARKET = json.loads((M / "market.json").read_text())
CITIES = list(ENC["cityPps"].keys())
ADDITIONS = json.loads((M / 'additional-cities.json').read_text())
for city, data in ADDITIONS.items():
    ENC['cityPps'][city] = data['cityPps']
    ENC['localityPps'][city] = data['localityPps']
    MARKET['cities'].append(data['market'])
CITIES = list(ENC['cityPps'])
AMENITIES = ENC["amenities"]
LABELS = {"Gymnasium": "Gym", "SwimmingPool": "Swimming pool", "LandscapedGardens": "Landscaped gardens",
          "24X7Security": "24x7 security", "PowerBackup": "Power backup", "CarParking": "Car parking",
          "LiftAvailable": "Lift", "ClubHouse": "Clubhouse", "Children'splayarea": "Kids' play area",
          "VaastuCompliant": "Vaastu compliant", "MaintenanceStaff": "Maintenance staff", "Intercom": "Intercom"}


def localities(city):
    return sorted(ENC["localityPps"].get(city, {}).keys())


def _tree(t, x):
    left, right, feat, cond, dl = t
    n = 0
    while left[n] != -1:
        v = x[feat[n]]
        go_left = (dl[n] == 1) if v is None else v < cond[n]
        n = left[n] if go_left else right[n]
    return cond[n]


def _features(city, locality, area, bedrooms, resale, amenities, model):
    cpps = ENC["cityPps"][city]
    lpps = ENC["localityPps"].get(city, {}).get(locality, cpps)
    vals = {"loc_pps": math.log(lpps), "log_area": math.log(area), "bedrooms": bedrooms, "resale": int(resale)}
    for c in CITIES:
        vals[f"city_{c}"] = int(c == city)
    for a in AMENITIES:
        vals[a] = int(a in amenities)
    return [vals.get(f) for f in model["features"]]


def estimate(city, locality, area, bedrooms, resale, amenities):
    model = ADDITIONS.get(city, {}).get('model', MODEL)
    x = _features(city, locality, area, bedrooms, resale, amenities, model)
    s = model["base"] + sum(_tree(t, x) for t in model["trees"])
    sp = model["metrics"]["residStd"] * 0.6
    p = math.exp(s)
    return {"price": p, "low": math.exp(s - sp), "high": math.exp(s + sp), "pps": p / area}


def verdict(asking, est):
    d = (asking - est) / est * 100
    return ("Great deal" if d < -10 else "Overpriced" if d > 15 else "Fair price"), d


def emi(principal, rate, years):
    n, r = years * 12, rate / 1200
    if n <= 0:
        return 0
    return principal / n if r == 0 else principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def inr(v):
    if v >= 1e7:
        return f"₹{v/1e7:.2f} Cr"
    if v >= 1e5:
        return f"₹{v/1e5:.1f} L"
    return f"₹{round(v):,}"
