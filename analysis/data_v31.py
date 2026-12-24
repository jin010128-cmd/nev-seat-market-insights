from pathlib import Path
import csv,json, pandas as pd
P=Path(__file__).resolve().parent; R=P/'results'
cfg=pd.read_csv(P/'config_evidence.csv',keep_default_na=False)
i=cfg.index[(cfg.model=='宋Pro DM')&(cfg['trim'].str.contains('卓越'))][0]
cfg.loc[i,['trim','evidence','source_url']]=['飞驰版301KM卓越型','车型名称及指导价经汽车之家核对，301KM参数有加热通风按摩；具体席位待核','https://www.yilu.cn/params/118014/']
cfg.loc[(cfg.model=='宋Pro DM')&(cfg['trim'].str.contains('超越')),'trim']='飞驰版301KM超越型'
if not (cfg['trim']=='DM-i 133KM进取型').any():
 cfg.loc[len(cfg)]={'model':'宋Pro DM','year':2026,'trim':'DM-i 133KM进取型','price_wan':10.28,'entry':'yes','heat':'U','vent':'U','massage':'U','rear_heat':'U','evidence':'报价清单中最低官方指导价；非成交价、未完成配置核验及全量在售确认','source_url':'https://www.autohome.com.cn/x/hq-32789582.html'}
cfg.to_csv(P/'config_evidence.csv',index=False)
names=['吉利星愿','宏光MINI EV','秦PLUS DM','海鸥','秦L DM-i','海豹06 DM-i','元UP','宋Pro DM','吉利熊猫','海豚','长安Lumin','宋PLUS DM','小鹏MONA M03','Model Y','小米SU7','Model 3','理想L6','小米YU7','问界M8']
sales=[46.6,43.6,38.7,31.1,26.4,22,18.9,18.1,16.2,16.1,15.9,20,17.5,42.5,25.8,20,16.7,15.4,15]
# Candidate sales are only inherited screening leads, not reverified rankings. Latest evidenced year, not asserted current on sale.
rows=[]
for name,sale in zip(names,sales):
 sub=cfg[cfg.model==name].copy()
 if len(sub):
  y=int(sub.year.astype(int).max()); sub=sub[sub.year.astype(int)==y]
  pr=sub[sub.price_wan!=''].copy(); pr['price_wan']=pr.price_wan.astype(float)
  entry=pr[pr.entry=='yes'].sort_values('price_wan')
  ent=entry.iloc[0] if len(entry) else None
  status=[]
  for k in ['heat','vent','massage','rear_heat']:
   f=pr[pr[k].isin(['S','O'])].sort_values('price_wan')
   status.append( (f'{f.iloc[0].price_wan:.2f}'+('起选装' if f.iloc[0][k]=='O' else '标配')+('（主驾）' if name=='海鸥' and k=='massage' else '')) if len(f) else '待核')
  rows.append(dict(model=name,candidate_sales_wan=sale,year=y,entry_price_wan=f'{ent.price_wan:.2f}' if ent is not None else '待核',entry_features='/'.join(ent[k] for k in ['heat','vent','massage','rear_heat']) if ent is not None else '待核',heat=status[0],vent=status[1],massage=status[2],rear=status[3],source_urls=' | '.join(dict.fromkeys(sub.source_url))))
 else: rows.append(dict(model=name,candidate_sales_wan=sale,year='待核',entry_price_wan='待核',entry_features='待核',heat='待核',vent='待核',massage='待核',rear='待核',source_urls=''))
# Known no in a specific trim is only shown in entry features. No presence conclusion can be asserted for whole model from selected versions.
df=pd.DataFrame(rows);df.to_csv(P/'candidate_evidence_v31.csv',index=False)
bands=['<10万','10–15万','15–20万','≥20万']; vol=[302.7,354.9,339.2,303.7]
features=['前排加热','前排通风','前排按摩','后排加热'];prices=[200,500,700,150]
base=[[.3,.55,.75,.95],[.15,.35,.55,.85],[.02,.08,.2,.5],[0,.03,.15,.7]]
up=[[.55,.8,.9,.98],[.35,.6,.75,.92],[.08,.2,.4,.65],[0,.08,.3,.8]]
rec=[]
for i,f in enumerate(features):
 for j,b in enumerate(bands):
  rec.append(dict(feature=f,band=b,volume_wan=vol[j],base_rate=base[i][j],upgrade_rate=up[i][j],assumed_value_yuan=prices[i],base_yi=vol[j]*base[i][j]*prices[i]/1e4,upgrade_yi=vol[j]*up[i][j]*prices[i]/1e4))
sc=pd.DataFrame(rec);sc.to_csv(P/'scenario_inputs_v31.csv',index=False)
B=sc.base_yi.sum();U=sc.upgrade_yi.sum()
stress=[]
for realize in [0,.25,.5,.75,1]:
 for discount in [0,.1,.2,.3,.4]:
  value=(B+realize*(U-B))*(1-discount)
  stress.append(dict(realization=realize,discount=discount,value_yi=value,change_vs_base=value/B-1))
pd.DataFrame(stress).to_csv(P/'results/stress_v31.csv',index=False)
market={'period':'2026年1–11月','wholesale':1512.5,'export':502.1,'retail':1012.0,'wholesale_yoy':.097,'export_yoy':1.336,'retail_yoy':-.12}
market['prior_wholesale']=market['wholesale']/(1+market['wholesale_yoy']);market['prior_export']=market['export']/(1+market['export_yoy']);market['domestic']=market['wholesale']-market['export'];market['prior_domestic']=market['prior_wholesale']-market['prior_export']
data={'market':market,'band':bands,'volume':vol,'features':features,'prices':prices,'base_rate':base,'upgrade_rate':up,'base':B,'upgrade':U,'break_even':1-B/U,'by_feature':sc.groupby('feature',sort=False)[['base_yi','upgrade_yi']].sum().reset_index().to_dict('records'),'by_band':sc.groupby('band',sort=False)[['base_yi','upgrade_yi']].sum().reset_index().to_dict('records'),'stress':stress,'candidates':rows}
(P/'v31_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('base',B,'upgrade',U,'break even',data['break_even'],'candidates',len(rows),'evidenced',sum(r['year']!='待核' for r in rows),'rows',len(cfg))
