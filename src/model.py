from pathlib import Path
import os,json
import pandas as pd
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parents[1])
d=pd.read_csv('data/daily.csv')
# Half of trial recruits already wash at noon. The remaining half wash at 18:00.
d['gain']=d.gap_p-.5*d.noon_gap_p
areas=d.groupby('area')[['evening_p','best_p','gap_p','gain']].mean()
areas.to_csv('data/regions.csv')
m=d[d.area=='C'].groupby(d.day.str[:7])[['gain','gap_p','noon_gap_p']].mean()
m['previous']=m.gain.shift()
m['rolling3']=m.gain.shift().rolling(3).mean()
def errors(part):
    return part[['previous','rolling3']].sub(part.gain,axis=0).abs().mean()
train=errors(m.loc['2025-04':'2025-12'])
choice=train.idxmin()
test=errors(m.loc['2026-01':])
forecast=m.gain.iloc[-3:].mean() if choice=='rolling3' else m.gain.iloc[-1]
def sales(gain,price,reach,rate,cycles):
    saving=gain*cycles*52/100
    units=round(reach*rate/100*min(1,max(0,saving/price)))
    return round(saving,2),units
m['conditional_units']=[sales(g,15,10000,2,2)[1] if pd.notna(g) else None for g in m[choice]]
m.to_csv('data/monthly.csv')
sc=[]
for name,p,r,k in [('保守',19,1,1),('基准',15,2,2),('积极',12,3,3)]:
    sc.append([name,p,r,k,*sales(forecast,p,10000,r,k)])
pd.DataFrame(sc,columns=['情景','价格英镑','意向上限%','每周可移次数','年节省英镑','每月套数']).to_csv('data/scenarios.csv',index=False,encoding='utf-8-sig')
plt.rcParams['font.sans-serif']=['SimHei','Microsoft YaHei','DejaVu Sans']
fig,ax=plt.subplots(figsize=(8.1,2.8))
x=list(range(len(m)))
ax.plot(x,m.gain,color='#00736d',marker='o',ms=3,label='实现的平均节省')
ax.plot(x,m[choice],color='#bc6b23',ls='--',label='事前预测')
ax.axvline(11.5,color='#aaa',lw=1)
ax.set_xticks(x[::4],m.index[::4])
ax.set_ylabel('便士 / 次')
ax.grid(axis='y',alpha=.22)
ax.legend(frameon=False,ncol=2)
fig.tight_layout()
fig.savefig('figures/history.png',dpi=170)
result=dict(f=forecast,choice=choice,train=train.to_dict(),test=test.to_dict(),sc=sc,areas=areas.round(3).to_dict('index'),months=list(m.index),history=m.gain.tolist(),fitted=[None if pd.isna(v) else v for v in m[choice]],evening=d[d.area=='C'].gap_p.mean(),noon=(d[d.area=='C'].gap_p-d[d.area=='C'].noon_gap_p).mean())
Path('data/model.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(sc,areas,train,test,forecast)
