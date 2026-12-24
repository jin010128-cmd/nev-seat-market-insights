from pathlib import Path
import pandas as pd
import numpy as np
import json
P=Path(__file__).parent;O=P/'results'
q=pd.read_csv(O/'opportunity.csv')
features=['heat','vent','massage','rear_heat']
# S=all inspected current versions standard, T=low trim absent/high trim standard, E=existence/historical only, U=unknown.
# E/U intentionally not assigned a point estimate; N is not assigned without current full family evidence.
codes={'海鸥':['T','T','T','U'],'海豚':['E','E','U','U'],'元UP':['T','T','U','U'],'宋PLUS DM':['E','E','U','U'],'宋Pro DM':['E','E','E','U'],'秦PLUS DM':['E','E','U','U'],'海豹06 DM-i':['E','E','U','U'],'Model 3':['E','E','U','E'],'Model Y':['S','S','N','S'],'宏光MINI EV':['U','U','U','U']}
rates={'S':[1,1,1],'T':[.25,.45,.65],'N':[0,0,0]}
rows=[]
for _,r in q.iterrows():
 for ft,code in zip(features,codes[r.model]):
  row={'model':r.model,'feature':ft,'code':code,'next3':r.next3,'ma3':r.ma3_ref,'yoy':r.yoy}
  for j,sc in enumerate(['low','base','high']):
   row[sc]=r.next3*rates[code][j] if code in rates else np.nan
  row['unknown']=r.next3 if code not in rates else 0
  row['ten_pp']=r.next3*.1 if code=='T' else 0
  rows.append(row)
d=pd.DataFrame(rows);d.to_csv(O/'demand.csv',index=False)
s=d.groupby('feature')[['next3','low','base','high','unknown','ten_pp']].sum(min_count=1);s['coverage']=1-s.unknown/s.next3;s.to_csv(O/'demand_summary.csv')
# Independent stress dimensions and bounds; only known estimates, not national demand.
stress=[]
for f,g in d.groupby('feature'):
 for mult in [.8,1,1.2]:
  for rate in [.25,.45,.65]:
   value=(g[g.code=='S'].next3.sum()+g[g.code=='T'].next3.sum()*rate)*mult
   stress.append([f,mult,rate,value,g.unknown.sum()*mult])
pd.DataFrame(stress,columns=['feature','volume_multiplier','trim_rate','covered_demand','unknown_exposure']).to_csv(O/'sensitivity.csv',index=False)
# Objective escalation queue: model vs MA3 divergence and observed test WAPE, no claimed sourcing relationship.
v=pd.read_csv(O/'by_model.csv');champ=json.loads((O/'summary.json').read_text())['champion']
v=v[(v.stage=='test')&(v.method==champ)][['model','WAPE','bias']]
a=q.merge(v,on='model');a['forecast_gap']=a.next3/a.ma3_ref-1
a['unknown_feature_count']=a.model.map(lambda n:sum(x in ['E','U'] for x in codes[n]))
a['data_review']=((a.forecast_gap.abs()>.2)|(a.WAPE>.3))
a['source_review']=(a.unknown_feature_count>=2)
a.sort_values('next3',ascending=False).to_csv(O/'review_queue.csv',index=False)
print(s);print(a[['model','next3','ma3_ref','yoy','WAPE','forecast_gap','unknown_feature_count']].round(3))
