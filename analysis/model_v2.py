from pathlib import Path
import json, warnings
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.inspection import permutation_importance
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent; O=P/'results'; O.mkdir(exist_ok=True)
old=pd.read_csv(P/'monthly_sales_v1.csv'); extra=pd.read_json(P/'new_sources.json')
assert extra.groupby(['model','month']).sales.nunique().max()==1
extra=extra.drop_duplicates(['model','month'])
raw=pd.concat([old,extra],ignore_index=True).sort_values(['model','month'])
assert not raw.duplicated(['model','month']).any()
raw.to_csv(P/'monthly_sales.csv',index=False)
raw['month']=pd.PeriodIndex(raw.month,freq='M')
wide=raw.pivot(index='month',columns='model',values='sales').sort_index()
names=list(wide.columns)
assert wide.loc['2024-07':].notna().all().all()
# Known first sales zero records are retained in source; unknown months remain NaN.
refs={'海鸥':[479294,529537,341173],'海豚':[198320,239312,274289],'Model Y':[556689,538994,572175],'Model 3':[359971,312738,324443],'秦PLUS DM':[300856,265822,100300],'宋Pro DM':[280755,232548,276451],'元UP':[158293,267179,339045],'宋PLUS DM':[387572,321537,219734],'海豹06 DM-i':[236495,164846,96560],'宏光MINI EV':[225371,440687,175174]}
checks=[]
for n,r in refs.items():
 for yr,v in zip(['2024','2025','2026'],r):
  a=wide.loc[yr,n]; full=a.notna().all() or (n=='海豹06 DM-i' and yr=='2024')
  checks.append([n,yr,int(a.sum()),v,int(a.sum())-v,'complete' if full else 'partial'])
check=pd.DataFrame(checks,columns=['model','year','sum_monthly','reported','diff','coverage']);check.to_csv(O/'reconciliation.csv',index=False);assert (check.loc[check.coverage=='complete','diff']==0).all()
# Peer series: fixed six original models, excluding the model under prediction.
core=list(old.model.unique())
alias={'海鸥':'Seagull','海豚':'Dolphin','秦PLUS DM':'Qin PLUS DM','宋Pro DM':'Song Pro DM','Model Y':'Model Y','Model 3':'Model 3','元UP':'Yuan UP','宋PLUS DM':'Song PLUS DM','海豹06 DM-i':'Seal 06 DM','宏光MINI EV':'MINI EV'}
groups={'Model Y':'SUV','Model 3':'Sedan','海鸥':'BEV compact','海豚':'BEV compact','秦PLUS DM':'PHEV sedan','宋Pro DM':'PHEV SUV','元UP':'SUV','宋PLUS DM':'PHEV SUV','海豹06 DM-i':'PHEV sedan','宏光MINI EV':'BEV compact'}
base_names=['lag1','lag2','lag3','lag6','mean3','mean6','vol6','mom3','season_sin','season_cos','horizon']+['model_'+alias[n] for n in names]
peer_names=['peer_mom3','peer_mean3','relative_share','segment_mom3','segment_count']
def features(hist,n,h,peers=False):
 a=hist[n].dropna().to_numpy()
 if len(a)<6:return None
 l=lambda x:np.log1p(x)
 t=hist.index[-1]+h
 base=[l(a[-1]),l(a[-2]),l(a[-3]),l(a[-6]),l(a[-3:].mean()),l(a[-6:].mean()),np.std(a[-6:])/(a[-6:].mean()+1),np.log((a[-3:].mean()+1)/(a[-6:-3].mean()+1)),np.sin(2*np.pi*t.month/12),np.cos(2*np.pi*t.month/12),h]+[int(k==n) for k in names]
 if not peers:return base
 p=hist[[k for k in core if k!=n]].sum(axis=1).to_numpy(); seg=[k for k in names if k!=n and groups[k]==groups[n] and hist[k].iloc[-6:].notna().all()]
 s=hist[seg].sum(axis=1).to_numpy() if seg else p
 return base+[np.log((p[-3:].mean()+1)/(p[-6:-3].mean()+1)),l(p[-3:].mean()),(a[-3:].mean()+1)/(p[-3:].mean()+1),np.log((s[-3:].mean()+1)/(s[-6:-3].mean()+1)),len(seg)]
def train(hist,peer):
 X=[];y=[]
 for i in range(5,len(hist)-1):
  for n in names:
   for h in (1,2,3):
    if i+h>=len(hist) or pd.isna(hist.iloc[i+h][n]):continue
    x=features(hist.iloc[:i+1],n,h,peer)
    if x is not None:X.append(x);y.append(np.log1p(hist.iloc[i+h][n]))
 return np.array(X),np.array(y)
def fit(hist):
 X,y=train(hist,False);Z,z=train(hist,True)
 def gbdt():return GradientBoostingRegressor(n_estimators=100,max_depth=2,min_samples_leaf=12,learning_rate=.045,loss='huber',random_state=42)
 return {'Ridge':(make_pipeline(StandardScaler(),Ridge(alpha=15)).fit(X,y),False),'GBDT':(gbdt().fit(X,y),False),'GBDT+peer':(gbdt().fit(Z,z),True),'HistGB+peer':(HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=7,min_samples_leaf=15,l2_regularization=2,learning_rate=.06,random_state=42).fit(Z,z),True)}
methods=['Last','MA3','Weighted MA3','Seasonal','Ridge','GBDT','GBDT+peer','HistGB+peer','Blend MA3+GBDT']
def pred(hist,n,h,fits):
 a=hist[n].dropna(); last=a.iloc[-1]; ma=a.iloc[-3:].mean();season=hist[n].get(hist.index[-1]+h-12,np.nan)
 results={'Last':last,'MA3':ma,'Weighted MA3':np.dot(a.iloc[-3:],[.2,.3,.5]),'Seasonal':ma if pd.isna(season) else season}
 for k,(fit_,peer) in fits.items():results[k]=max(0,np.expm1(fit_.predict([features(hist,n,h,peer)])[0]))
 results['Blend MA3+GBDT']=.5*ma+.5*results['GBDT']
 return results
def evaluate(origins,stage):
 rec=[]; importance=[]
 for o in origins:
  hist=wide.loc[:o];f=fit(hist)
  for h in (1,2,3):
   t=hist.index[-1]+h
   for n in names:
    for m,p in pred(hist,n,h,f).items():rec.append([stage,o,str(t),h,n,m,float(wide.loc[t,n]),float(p)])
  if stage=='test':
   # Permutation of one input group across 30 held-out origin/model/horizon points,
   # used only for descriptive diagnosis, never selection. Unscaled WAPE delta.
   rng=np.random.default_rng(42); est=f['GBDT+peer'][0]
   X=np.array([features(hist,n,h,True) for h in (1,2,3) for n in names])
   y=np.array([wide.loc[hist.index[-1]+h,n] for h in (1,2,3) for n in names])
   loss=lambda X:np.abs(np.maximum(0,np.expm1(est.predict(X)))-y).sum()/y.sum()
   baseline=loss(X)
   for label,idx in {'own_sales':list(range(8)),'calendar_horizon':[8,9,10],'model_identity':list(range(11,len(base_names))),'peer_context':list(range(len(base_names),X.shape[1]))}.items():
    deltas=[]
    for _ in range(30):
     xp=X.copy();xp[:,idx]=X[rng.permutation(len(X))][:,idx];deltas.append(loss(xp)-baseline)
    importance.append([o,label,baseline,np.mean(deltas),np.std(deltas)])
 return pd.DataFrame(rec,columns=['stage','origin','month','horizon','model','method','actual','prediction']),importance
val,_=evaluate(['2025-05','2025-08','2025-11'],'validation')
test,imp=evaluate(['2026-02','2026-05','2026-08'],'test')
back=pd.concat([val,test]);back.to_csv(O/'backtest.csv',index=False)
pd.DataFrame(imp,columns=['origin','group','baseline_wape','delta_wape','std']).to_csv(O/'permutation.csv',index=False)
def metrics(g):
 e=g.prediction-g.actual;return pd.Series(dict(n=len(g),WAPE=abs(e).sum()/g.actual.sum(),bias=e.sum()/g.actual.sum(),MAE=abs(e).mean(),RMSE=np.sqrt((e**2).mean())))
def agg(g,cols):return g.groupby(cols).apply(metrics,include_groups=False).reset_index()
m=agg(back,['stage','method']);m.to_csv(O/'metrics.csv',index=False)
v=agg(back,['stage','method','model']);v.to_csv(O/'by_model.csv',index=False)
h=agg(back,['stage','method','horizon']);h.to_csv(O/'by_horizon.csv',index=False)
origin=agg(back,['stage','method','origin']);origin.to_csv(O/'by_origin.csv',index=False)
champ=m[m.stage=='validation'].sort_values('WAPE').iloc[0].method
# Alternative validation-only per-vehicle rule: choose among three stable baselines and champion; avoid picking using test.
candidates=list(dict.fromkeys(['MA3','Weighted MA3','Seasonal',champ]))
best=v[(v.stage=='validation')&v.method.isin(candidates)].sort_values('WAPE').drop_duplicates('model').set_index('model').method
policy=back[back.apply(lambda r:r.method==best[r.model],axis=1)].copy();policy['method']='Model-specific';policy.to_csv(O/'model_policy_backtest.csv',index=False)
pv=agg(policy,['stage','method']);pv.to_csv(O/'policy_metrics.csv',index=False)
# Compare same six models on identical test periods for V1 versus V2; do not claim causal effect.
cmp=agg(back[back.model.isin(core)],['stage','method']);cmp.to_csv(O/'matched_six_metrics.csv',index=False)
# Forecast for rolling 3 months, not arbitrary 13-month point prediction.
fits=fit(wide); nexts=[]
for n in names:
 for h_ in (1,2,3):
  for method,p in pred(wide,n,h_,fits).items():
   nexts.append([n,str(wide.index[-1]+h_),h_,method,p])
f=pd.DataFrame(nexts,columns=['model','month','horizon','method','prediction']);f.to_csv(O/'forecast.csv',index=False)
# Q1 planning using Dec-Feb validated horizon. Use validation champion as main.
q=f[f.method==champ].groupby('model').prediction.sum().to_frame('next3');q['ma3_ref']=f[f.method=='MA3'].groupby('model').prediction.sum();q['last3_actual']=wide.iloc[-3:].sum()
q['ytd_2025']=wide.loc['2025-01':'2025-11'].sum();q['ytd_2026']=wide.loc['2026'].sum();q['yoy']=q.ytd_2026/q.ytd_2025-1
q['selection']=best;q.to_csv(O/'opportunity.csv')
# Backtest error stress, 10th/90th residual quantiles from validation only pooled, scenario not coverage-guaranteed.
err=val[val.method==champ].copy();err['relative']=err.actual/np.maximum(err.prediction,1)
qr=err.relative.quantile([.1,.9]);q['vol_low']=q.next3*qr.iloc[0];q['vol_high']=q.next3*qr.iloc[1];q.to_csv(O/'opportunity.csv')
# Plots
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
blue='#12647c';gray='#96aab3';orange='#b96c31';dark='#173c58'
def save(fig,name):fig.tight_layout();fig.savefig(O/name,dpi=155,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,4)); r=m.pivot(index='method',columns='stage',values='WAPE').reindex(methods)*100;x=np.arange(len(r));ax.bar(x-.18,r.validation,.36,color=gray,label='Validation');ax.bar(x+.18,r.test,.36,color=blue,label='Holdout');ax.set_xticks(x,r.index,rotation=25,ha='right');ax.set_ylabel('WAPE (%)');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);save(fig,'comparison.png')
fig,axs=plt.subplots(5,2,figsize=(9,10),sharex=True)
for n,ax in zip(names,axs.flat):
 a=wide[n];ax.plot(a.index.to_timestamp(),a/1000,color=dark,lw=1.5);g=test[(test.model==n)&(test.method==champ)];ax.plot(pd.PeriodIndex(g.month,freq='M').to_timestamp(),g.prediction/1000,'o--',ms=2,color=orange);a=f[(f.model==n)&(f.method==champ)];ax.plot(pd.PeriodIndex(a.month,freq='M').to_timestamp(),a.prediction/1000,'o--',ms=2,color='#13968b');ax.set_title(alias[n],loc='left');ax.grid(alpha=.15);ax.set_ylabel('k units')
save(fig,'series.png')
fig,ax=plt.subplots(figsize=(8.5,4.2));a=q.sort_values('yoy');ax.barh([alias[n] for n in a.index],a.yoy*100,color=[blue if z>=0 else orange for z in a.yoy]);ax.axvline(0,color=gray);ax.set_xlabel('Jan-Nov 2026 wholesale YoY (%)');save(fig,'yoy.png')
fig,ax=plt.subplots(figsize=(8.5,4.3));a=v[(v.method==champ)&(v.stage=='test')].sort_values('WAPE');ax.barh([alias[n] for n in a.model],100*a.WAPE,color=blue);ax.set_xlabel('Holdout WAPE (%)');save(fig,'error.png')
fig,ax=plt.subplots(figsize=(8,3.5));a=pd.DataFrame(imp,columns=['origin','group','baseline_wape','delta_wape','std']).groupby('group').delta_wape.mean().sort_values();ax.barh(a.index,a*100,color=blue);ax.axvline(0,color=gray);ax.set_xlabel('Mean WAPE change (percentage points)');save(fig,'importance.png')
summary={'n':len(raw),'n_positive':int((raw.sales>0).sum()),'champion':champ,'quantiles':qr.tolist(),'metrics':m.to_dict('records'),'policy':pv.to_dict('records'),'checks':check.to_dict('records'),'opportunity':q.reset_index().to_dict('records')}
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(m.to_string(index=False));print(pv);print(q.round(2));print('raw',len(raw),'checks',check.coverage.value_counts().to_dict())
