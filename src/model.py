from pathlib import Path
import os
import json
import hashlib
import pandas as pd
import matplotlib.pyplot as plt

os.chdir(Path(__file__).resolve().parents[1])
daily_path = Path('data/daily.csv')
digest = hashlib.sha256(daily_path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
daily = pd.read_csv(daily_path)
assert daily.groupby('area').day.nunique().to_dict() == {'A':699, 'C':699, 'H':699}
assert not daily.duplicated(['day','area']).any() and daily.slots.eq(28).all()
daily['gain'] = daily.gap_p - 0.5 * daily.noon_gap_p
areas = daily.groupby('area')[['evening_p','best_p','gap_p','gain']].mean()
areas.to_csv('data/regions.csv')
london = daily.loc[daily.area == 'C']
time_bands = pd.cut(london.best_hour, [7,10.5,14,20],
                    labels=['08:00–10:30','11:00–14:00','14:30–20:00'])
timing = london.groupby(time_bands,observed=True).gap_p.agg(['size','mean'])
timing['share_pct'] = timing['size'] / len(london) * 100
timing.to_csv('data/timing.csv',index_label='start',encoding='utf-8-sig')
monthly = london.groupby(london.day.str[:7])[['gain','gap_p','noon_gap_p']].mean()
assert monthly.index.tolist() == pd.period_range('2025-01','2026-11',freq='M').astype(str).tolist()
target = '2026-12'
gains = monthly.gain.reindex([*monthly.index, target])
previous = gains.shift()
forecasts = pd.DataFrame({'previous':previous, 'rolling3':previous.rolling(3).mean()})
forecasts['blend'] = (forecasts.previous + forecasts.rolling3) / 2
names = {'previous':'上月值法', 'rolling3':'前三月均值法', 'blend':'等权组合'}

def score(start, end):
    error = forecasts.loc[start:end].sub(gains.loc[start:end], axis=0)
    assert error.notna().all().all()
    return pd.DataFrame({'mae':error.abs().mean(), 'rmse':(error**2).mean()**0.5})

validation = score('2025-04','2025-12')
choice = validation.mae.idxmin()
test = score('2026-01','2026-11')
metrics = validation.add_prefix('validation_').join(test.add_prefix('test_'))
metrics.to_csv('data/errors.csv', index_label='method')
forecast = float(forecasts.loc[target,choice])
monthly = monthly.join(forecasts,how='outer')
monthly['period'] = ['warmup']*3 + ['validation']*9 + ['test']*11 + ['forecast']
monthly['selected'] = monthly[choice]
monthly['abs_error'] = (monthly.gain - monthly.selected).abs()

inputs = pd.read_csv('raw/market.csv').set_index('key').value
households = int(pd.read_csv('raw/households.csv').set_index('geography').loc['London','Tenure of household: Total: All households'])
pool = round(households * inputs.dynamic * inputs.washer * inputs.flexible_peak)
reach = 10000

def estimate(gain, price, rate, weekly):
    annual = gain * weekly * 52 / 100
    units = int(reach * rate / 100 * min(1,annual/price) + 0.5)
    return dict(price=price,rate=rate,weekly=weekly,annual=round(annual,2),
                years=round(price/annual,2),units=units,penetration=round(100*units/pool,3))

monthly['conditional_units'] = [estimate(g,15,2,2)['units'] if pd.notna(g) else None for g in monthly.selected]
monthly.to_csv('data/monthly.csv',index_label='month')
scenarios = [dict(name=n,**estimate(forecast,p,r,w)) for n,p,r,w in
             [('保守',19,1,1),('基准',15,2,2),('积极',12,3,3)]]
pd.DataFrame(scenarios).to_csv('data/scenarios.csv',index=False,encoding='utf-8-sig')
sensitivity = []
for variable, values in [('price',[12,15,19]),('weekly',[1,2,3]),('rate',[1,2,3])]:
    for value in values:
        params = dict(price=15,rate=2,weekly=2)
        params[variable] = value
        sensitivity.append(dict(variable=variable,**estimate(forecast,**params)))
pd.DataFrame(sensitivity).to_csv('data/sensitivity.csv',index=False)
targets = [[pct, int(pool*pct/100 + 0.5)] for pct in [0.1,0.25,0.5]]
pd.DataFrame(targets,columns=['penetration_pct','units']).to_csv('data/targets.csv',index=False)
plt.rcParams['font.sans-serif'] = ['SimHei','Microsoft YaHei','DejaVu Sans']
fig,ax = plt.subplots(figsize=(8.4,2.85))
x = list(range(len(monthly)))
ax.plot(x, monthly.gain, color='#13496e', marker='o', ms=3, label='按历史报价计算')
ax.plot(x, monthly.selected, color='#ac5224', ls='--', label=names[choice]+'预测')
ax.scatter(x[-1],forecast,color='#ac5224',marker='D',s=22)
ax.axvline(11.5,color='#888',lw=1)
ticks=x[::4]+[x[-1]]
ax.set_xticks(ticks, monthly.index[ticks])
ax.set_ylabel('便士 / 次')
ax.grid(axis='y',alpha=.2)
ax.legend(frameon=False,ncol=2,loc='upper left')
fig.tight_layout()
fig.savefig('figures/history.png',dpi=200)
plt.close(fig)
result = dict(f=forecast,choice=choice,method=names[choice],methods=names,
              errors=metrics.to_dict('index'),sc=scenarios,areas=areas.to_dict('index'),
              months=monthly.index.tolist(),history=list(gains.iloc[:-1])+[None],
              fitted=[None if pd.isna(v) else v for v in monthly.selected],
              evening=london.gap_p.mean(),noon=(london.gap_p-london.noon_gap_p).mean(),
              midday_days=int(london.best_hour.between(11,14).sum()),
              timing=timing.to_dict('index'),pool=pool,households=households,reach=reach,targets=targets,
              sensitivity=sensitivity,daily_sha256=digest)
Path('data/model.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
