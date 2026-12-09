"""Export a separate Pune XGBoost model without changing existing city predictions.

Usage: python add_pune.py /path/to/Pune_property_data.csv
Source: https://www.kaggle.com/datasets/tushifire/housing-property-prices-puneindia
Collected mid-2017–February 2018; CC BY-NC-SA 4.0, educational/non-commercial use.
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import mean_absolute_percentage_error, r2_score
from sklearn.model_selection import train_test_split


def main(csv):
    root = Path(__file__).resolve().parent
    enc = json.loads((root / 'model/encodings.json').read_text())
    raw = pd.read_csv(csv).drop_duplicates(subset=['area', 'bhk', 'locality', 'price', 'amenitiesavailable', 'neworold'])
    d = pd.DataFrame({
        'area': pd.to_numeric(raw.area.astype(str).str.replace(',', '').str.extract(r'(\d+(?:\.\d+)?)')[0], errors='coerce'),
        'price': pd.to_numeric(raw.price, errors='coerce'),
        'bedrooms': pd.to_numeric(raw.bhk.astype(str).str.extract(r'(\d+)\s*BHK')[0], errors='coerce'),
        'locality': raw.locality.astype('string').str.strip(),
        'resale': raw.neworold.astype(str).str.lower().eq('resale').astype(int),
    })
    labels = {'24X7Security': '24 X 7 Security', 'CarParking': 'Car Parking', 'LiftAvailable': 'Lift Available',
              'SwimmingPool': 'Swimming Pool', 'LandscapedGardens': 'Landscaped Gardens', 'PowerBackup': 'Power Backup',
              'ClubHouse': 'Club House', "Children'splayarea": "Children's play area", 'VaastuCompliant': 'Vaastu Compliant',
              'MaintenanceStaff': 'Maintenance Staff'}
    for a in enc['amenities']:
        d[a] = raw.amenitiesavailable.fillna('').str.split(',').map(lambda items: int(labels.get(a, a) in [s.strip() for s in items]))
    d = d.dropna(subset=['area', 'price', 'bedrooms', 'locality'])
    d = d[d.area.between(250, 10000) & d.bedrooms.between(1, 6) & (d.price > 500000)]
    d['pps'] = d.price / d.area
    d = d[d.pps.between(1500, 100000)]
    tr, te = train_test_split(d, test_size=.2, random_state=42)
    city_pps = float(tr.pps.median())
    stats = tr.groupby('locality').pps.agg(['median', 'count'])
    loc_pps = ((stats['median'] * stats['count'] + city_pps * 10) / (stats['count'] + 10)).to_dict()

    def features(frame):
        result = pd.DataFrame({'loc_pps': np.log(frame.locality.map(loc_pps).fillna(city_pps)),
                               'log_area': np.log(frame.area), 'bedrooms': frame.bedrooms, 'resale': frame.resale})
        for a in enc['amenities']:
            result[a] = frame[a]
        return result

    model = xgb.XGBRegressor(n_estimators=400, max_depth=5, learning_rate=.05, subsample=.8,
                             colsample_bytree=.8, random_state=42, n_jobs=2)
    model.fit(features(tr), np.log(tr.price))
    pred = model.predict(features(te))
    native = json.loads(model.get_booster().save_raw(raw_format='json'))['learner']
    trees = native['gradient_booster']['model']['trees']
    exported = {'base': float(native['learner_model_param']['base_score'].strip('[]')),
                'features': list(features(tr).columns),
                'trees': [[t['left_children'], t['right_children'], t['split_indices'], t['split_conditions'], t['default_left']] for t in trees],
                'metrics': {'r2': round(float(r2_score(np.log(te.price), pred)), 3),
                            'mape': round(float(mean_absolute_percentage_error(te.price, np.exp(pred))), 3),
                            'residStd': round(float(np.std(np.log(te.price) - pred)), 3)}}
    localities = [{'name': str(n), 'listings': len(g), 'pps': round(float(g.pps.median())),
                   'medianPrice': float(g.price.median()), 'medianArea': float(g.area.median())}
                  for n, g in d.groupby('locality') if len(g) >= 3]
    market = {'city': 'Pune', 'listings': len(d), 'medianPrice': float(d.price.median()),
              'medianPps': round(float(d.pps.median())), 'medianArea': float(d.area.median()),
              'resaleShare': round(float(d.resale.mean()), 3), 'localities': sorted(localities, key=lambda l: -l['pps']),
              'byBhk': [{'bhk': int(n), 'medianPrice': float(g.price.median()), 'count': len(g)} for n, g in d.groupby('bedrooms')]}
    package = {'Pune': {'model': exported, 'cityPps': city_pps, 'localityPps': {str(k): float(v) for k, v in loc_pps.items()},
                        'market': market, 'importance': [{'feature': f, 'importance': float(v)} for f, v in zip(exported['features'], model.feature_importances_)],
                        'source': 'https://www.kaggle.com/datasets/tushifire/housing-property-prices-puneindia',
                        'period': '2017–2018', 'license': 'CC BY-NC-SA 4.0'}}
    output = root / 'model/additional-cities.json'
    output.write_text(json.dumps(package, separators=(',', ':'), allow_nan=False))
    web = root.parent / 'src/lib/model'
    if web.is_dir():
        (web / output.name).write_bytes(output.read_bytes())
    print('Pune:', len(d), 'cleaned listings;', len(loc_pps), 'localities;', exported['metrics'])


if __name__ == '__main__':
    main(sys.argv[1])