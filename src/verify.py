from pathlib import Path
from collections import defaultdict
from datetime import date, timedelta
from math import isclose, sqrt
from statistics import mean
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(value, expected, label):
    if not isclose(float(value), expected, abs_tol=1e-9):
        raise ValueError(f'{label}: {value} != {expected}')


def verify_files():
    manifest = read('data/checksums.csv')
    for row in manifest:
        name = row['文件']
        content = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(content).hexdigest() != row['SHA-256']:
            raise ValueError(f'{name}: SHA-256 mismatch')
        if name.endswith('.csv'):
            check(row['记录数'], len(read(name)), name)
    print(f'{len(manifest)} files verified')


def monthly_values():
    days = read('data/daily.csv')
    keys = {(r['day'], r['area']) for r in days}
    expected = {((date(2025, 1, 1)+timedelta(days=i)).isoformat(), area)
                for i in range(699) for area in 'ACH'}
    if len(days) != len(expected) or keys != expected:
        raise ValueError('Incomplete dates or duplicate rows')
    values = defaultdict(list)
    for r in days:
        check(r['slots'], 28, r['day'])
        evening = float(r['evening_p']) - float(r['best_p'])
        check(r['gap_p'], evening, r['day'])
        if r['area'] == 'C':
            noon = evening - float(r['noon_gap_p'])
            values[r['day'][:7]].append((evening + noon) / 2)
    print(f'{len(days)} area-days, {len(values)} London months')
    return {month: mean(group) for month, group in values.items()}


def forecast(values):
    months = read('data/monthly.csv')
    if [m['month'] for m in months] != sorted(values) + ['2026-12'] or months[-1]['gain']:
        raise ValueError('Unexpected forecast window')
    history, errors = [], defaultdict(list)
    metrics = {r['method']: r for r in read('data/errors.csv')}
    for row in months:
        month = row['month']
        if len(history) >= 3:
            last, average = history[-1], mean(history[-3:])
            estimates = dict(previous=last, rolling3=average, blend=(last+average)/2)
            for name, estimate in estimates.items():
                check(row[name], estimate, month)
                if month in values:
                    period = 'validation' if month < '2026-01' else 'test'
                    errors[name, period].append(estimate - values[month])
        if month in values:
            check(row['gain'], values[month], month)
            history.append(values[month])
    for (method, period), e in errors.items():
        check(metrics[method][period+'_mae'], mean(map(abs, e)), method)
        check(metrics[method][period+'_rmse'], sqrt(mean(x*x for x in e)), method)
    winner = min(metrics, key=lambda name: mean(map(abs, errors[name, 'validation'])))
    for row in months[3:]:
        check(row['selected'], float(row[winner]), row['month'])
    result = estimates[winner]
    check(json.loads((ROOT/'data/model.json').read_text('utf-8'))['f'], result, 'forecast')
    print(f'{winner}, 2026-12: {result:.6f} p/cycle')
    return result


def sales(gain):
    london = next(r for r in read('raw/households.csv') if r['geography']=='London')
    rates = {r['key']: float(r['value']) for r in read('raw/market.csv')}
    pool = round(int(london['Tenure of household: Total: All households']) *
                 rates['dynamic'] * rates['washer'] * rates['flexible_peak'])
    for row in read('data/scenarios.csv') + read('data/sensitivity.csv'):
        annual = gain * float(row['weekly']) * 52 / 100
        years = float(row['price']) / annual
        units = int(10000 * float(row['rate']) / 100 / max(1, years) + 0.5)
        check(row['annual'], round(annual, 2), 'annual')
        check(row['years'], round(years, 2), 'payback')
        check(row['units'], units, 'units')
        check(row['penetration'], round(100*units/pool, 3), 'penetration')
    print(f'{pool} households, sales scenarios verified')


if __name__ == '__main__':
    verify_files()
    sales(forecast(monthly_values()))
