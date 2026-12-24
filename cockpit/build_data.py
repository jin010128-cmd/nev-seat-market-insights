import csv
from pathlib import Path
P=Path(__file__).parent
D=P/'data'; D.mkdir(exist_ok=True)
def save(name,cols,rows):
 with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(cols);w.writerows(rows)
sources=[
('S01','XPeng','2026 MONA M03 configuration','Configuration table','zh','https://www.xiaopeng.com/m03_2026/configuration.html','Trim/price rows, cockpit section; symbol formatting lost in text extraction'),
('S02','XPeng','2026 G7 configuration','Configuration table','zh','https://www.xiaopeng.com/G7_2026/configuration.html','Trim/price rows, cockpit section; symbol formatting lost in text extraction'),
('S03','BYD','Seagull Smart Driving Edition','Product page','zh','https://prod2.byd.com/cn/ocean-home/models/haiou/haiou-zhijia','Smart cabin and smart access; historic named edition, not current lineup claim'),
('S04','Li Auto','L6 launch, 18 Apr 2024','Dated launch release','en','https://ir.lixiang.com/news-releases/news-release-details/li-auto-inc-launches-li-l6-five-seat-premium-family-suv','Explicit both-trim cockpit hardware; launch prices'),
('S05','NIO','New ET5 and ET5T launch, 26 May 2025','Dated launch release','en','https://www.nio.com/news/20250525001','China launch pricing and features; first-owner connectivity benefit'),
('S06','Tesla','Model 3 touchscreen','Owner manual','zh','https://www.tesla.cn/ownersmanual/model3/zh_cn/GUID-518C51C1-E9AC-4A68-AE12-07F4FF8C881E.html','Front touchscreen and rear display controls; manual applicability varies'),
('S07','Tesla','Model 3 voice commands','Owner manual','zh','https://www.tesla.cn/ownersmanual/model3/zh_cn/GUID-EA1715B0-A3A6-454E-995A-8AA2C3A32D44.html','Voice operations and navigation'),
('S08','Tesla','Model 3 keys','Owner manual','zh','https://www.tesla.cn/ownersmanual/model3/zh_cn/GUID-E004FAB7-1C71-448F-9492-CACF301304D2.html','Phone key pairing'),
('S09','Tesla','Model 3 mobile app','Owner manual','zh','https://www.tesla.cn/ownersmanual/model3/zh_cn/GUID-F6E2CD5E-F226-4167-AC48-BD021D1FFDAB.html','Remote app communication'),
('S10','Tesla','Model 3 software updates','Owner manual','zh','https://www.tesla.cn/ownersmanual/model3/zh_cn/GUID-A5A60CB3-7659-4B08-B2FD-AFD12C2D6EE1.html','Wireless software update service'),
('S11','Tesla','China connectivity','Service terms (indexed excerpt)','zh','https://www.tesla.cn/support/connectivity','Official search excerpt: price and term; full page not retrievable, recheck before client delivery'),
('S12','Tesla','Premium connectivity annual package','Service terms','zh','https://www.tesla.cn/support/1-year-premium-connectivity','Delivery-before purchase eligibility from 2025-10-01; monthly renewal price in indexed excerpt'),
('S13','XPeng','MONA M03 product page','Product page','zh','https://www.xiaopeng.com/m03.html','MT8676, 15.6 inch, Tianji AIOS, AI voice; model family'),
]
save('sources.csv',['source_id','publisher','title','source_type','language','url','locator_and_limit'],sources)
models=[
('M03','XPeng MONA M03','2026 configuration','China','2026-12-24','119800','151800','Current listed suggested retail; 6 listed trims','S01'),
('G7','XPeng G7','2026 configuration','China','2026-12-24','195800','205800','Current listed suggested retail; 4 listed trims, BEV and EREV','S02'),
('SEA','BYD Seagull','Smart Driving Edition','China','2026-12-24','','','Named edition; price not verified','S03'),
('L6','Li Auto L6','2024 launch','China','2024-04-18','249800','279800','Launch retail, Pro and Max','S04'),
('ET5','NIO ET5','2025 launch','China','2025-05-26','298000','','Launch starting price with battery; BaaS excluded','S05'),
('M3','Tesla Model 3','China online manuals','China','2026-12-24','','','Manual evidence; no verified price or trim','S06'),
]
save('models.csv',['model_id','model','snapshot','market','effective_or_access_date','price_min_rmb','price_max_rmb','price_basis','source_id'],models)
features=[('soc','Cockpit processor'),('screen','Center display'),('voice','Voice control / assistant'),('rear','Rear passenger display'),('hud','HUD'),('nav','Navigation'),('key','Phone / digital key'),('remote','Remote app control'),('ota','Wireless vehicle software updates'),('net','5G network')]
save('features.csv',['feature_id','definition'],features)
# A = documented availability; S = explicitly standard; U = unverified. Other states reserved.
E={}
def put(m,f,v,s,st='A',note=''):
 E[m,f]=(st,v,s,note)
for m,source,entries in [
('M03','S01',{'soc':'MediaTek MT8676','screen':'15.6 in','voice':'Four-zone recognition; offline dialogue','nav':'Offline / phone-integrated navigation','key':'Bluetooth phone key','remote':'App monitoring and control','ota':'Full-vehicle OTA service','net':'5G'}),
('G7','S02',{'soc':'Snapdragon SA8295P; Turing cockpit chip also listed','screen':'15.6 in','voice':'Four-zone recognition; offline dialogue','rear':'8 in','hud':'87 in projected display','nav':'Lane-level and offline navigation','key':'Digital key / NFC','remote':'App monitoring and control','ota':'Full-vehicle OTA service','net':'5G'}),
('SEA','S03',{'voice':'DiLink100 voice interaction','key':'Bluetooth / NFC phone key','remote':'Ocean app cloud remote service'}),
('L6','S04',{'voice':'Mind GPT assistant'}),
('ET5','S05',{'screen':'15.6 in AMOLED horizontal','voice':'NOMI intelligence assistant','key':'iPhone digital key / NFC / UWB'}),
]:
 for f,v in entries.items():put(m,f,v,source,note='Model-level documentation; exact trim availability not independently verified.')
put('L6','soc','Snapdragon 8295P','S04','S','Explicitly standard on both launch trims; ADAS processors excluded.')
put('ET5','hud','18.8 in W-HUD','S05','S','Explicitly standard on both new ET5 and ET5T at launch.')
put('G7','net','5G','S02','S','Four repeated 5G values align with the four listed trims.')
for f,v,s in [('screen','Front touchscreen (size unverified)','S06'),('rear','Rear display (configuration-dependent)','S06'),('voice','Voice commands','S07'),('nav','Navigation by voice','S07'),('key','Paired phone key','S08'),('remote','Mobile app remote communication','S09'),('ota','Wireless software updates','S10')]:
 put('M3',f,v,s,note='China owner manual documents capability; no specific trim entitlement verified.')
rows=[]
for m in models:
 for f,_ in features:
  status,value,source,note=E.get((m[0],f),('U','',m[-1],'Not confirmed in reviewed source set; not absence.'))
  rows.append((m[0],f,status,value,source,'2026-12-24',note))
save('feature_evidence.csv',['model_id','feature_id','status','value','source_id','access_date','evidence_note'],rows)
save('services.csv',['model_id','service','commercial_type','price_rmb','term','condition','effective_or_access_date','source_id','confidence'],[
('M3','Standard connectivity','Included time-limited',0,'8 years','New vehicles; from first delivery; specific entertainment needs Wi-Fi or hotspot','2026-12-24','S11','Official indexed excerpt; recheck'),
('M3','Premium connectivity monthly','Paid subscription',9.99,'1 month','Premium functions via vehicle cellular connection; some content charged separately','2026-12-24','S11','Official indexed excerpt; S12 corroborates monthly price'),
('M3','Premium connectivity annual/2-year','Pre-delivery paid option','','1 or 2 years','Eligible Model 3/Y new orders from 2025-10-01; exact package price unverified','2025-10-01','S12','Official terms'),
('ET5','Car connectivity','First-owner included benefit',0,'6 years','Up to 8 GB/month; 2025 launch offer, first owners only','2025-05-26','S05','Dated OEM launch terms'),
])
save('trim_prices.csv',['model_id','trim','price_rmb','source_id'],[('M03',t,p,'S01') for t,p in zip(['540 Plus','640 Plus','510 Max','610 Max','510 Ultra SE','610 Ultra SE'],[119800,129800,129800,139800,141800,151800])]+[('G7',t,p,'S02') for t,p in zip(['1704 Max Tech','1704 Max Flagship','602 Max Flagship','702 Max Flagship'],[195800,205800,195800,205800])]+[('L6','Pro',249800,'S04'),('L6','Max',279800,'S04')])
