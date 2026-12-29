"""Fetch public tariff intervals and reduce them to daily scheduling outcomes."""
from pathlib import Path
import os,requests,pandas as pd,numpy as np,json
from concurrent.futures import ThreadPoolExecutor
from datetime import date
root=Path(__file__).resolve().parents[1]
os.chdir(root)
product='AGILE-24-10-01'
areas={'C':'London','A':'Eastern','H':'Southern'}
def collect(code):
    url=f'https://api.octopus.energy/v1/products/{product}/electricity-tariffs/E-1R-{product}-{code}/standard-unit-rates/'
    params=dict(period_from='2025-01-01T00:00Z',period_to='2026-12-01T00:00Z',page_size=1500)
    rows=[]
    while url:
        r=requests.get(url,params=params,timeout=60)
        r.raise_for_status()
        page=r.json()
        rows.extend(page['results'])
        url,params=page['next'],None
    frame=pd.DataFrame(rows)
    t=pd.to_datetime(frame.valid_from,utc=True).dt.tz_convert('Europe/London')
    assert not t.duplicated().any()
    assert ((pd.to_datetime(frame.valid_to,utc=True)-pd.to_datetime(frame.valid_from,utc=True)).dt.total_seconds()==1800).all()
    frame['day']=t.dt.strftime('%Y-%m-%d')
    frame['slot']=t.dt.hour*2+t.dt.minute//30
    records=[]
    for day,g in frame[frame.slot.between(16,43)].groupby('day'):
        g=g.set_index('slot').sort_index()
        if list(g.index)!=list(range(16,44)):continue
        prices=g.value_inc_vat
        cost=prices.rolling(4).mean().dropna()*.6
        best=cost.idxmin()-3
        records.append([day,code,len(g),best/2,cost[39],cost.min(),cost[39]-cost.min(),cost[39]-cost[27]])
    return records,len(rows)
def main():
    with ThreadPoolExecutor(3) as pool: batches=list(pool.map(collect,areas))
    df=pd.DataFrame(sum([x[0] for x in batches],[]),columns=['day','area','slots','best_hour','evening_p','best_p','gap_p','noon_gap_p'])
    df.to_csv('data/daily.csv',index=False)
    print([(len(a),b) for a,b in batches])
    assert df.groupby('area').size().eq(699).all()
if __name__=='__main__': main()
