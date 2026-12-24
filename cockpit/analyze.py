"""Rebuild coverage, review queue, and a standalone HTML evidence dashboard; stdlib only."""
from pathlib import Path
import sqlite3,csv,html,json
P=Path(__file__).parent;D=P/'data'; R=P/'results';R.mkdir(exist_ok=True)
db=sqlite3.connect(':memory:')
for t in ('models','features','sources','feature_evidence','services','trim_prices'):
 with (D/(t+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  r=csv.reader(f); cols=next(r)
  db.execute('CREATE TABLE '+t+' ('+','.join('"'+x+'" TEXT' for x in cols)+')')
  db.executemany('INSERT INTO '+t+' VALUES ('+','.join('?' for _ in cols)+')',r)
def query(q): return db.execute(q).fetchall()
def save(n,q):
 c=db.execute(q)
 with (R/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow([x[0] for x in c.description]);w.writerows(c)
checks={
 'unique model-feature pairs':"SELECT count(*) FROM (SELECT model_id,feature_id FROM feature_evidence GROUP BY 1,2 HAVING count(*)<>1)",
 'all model-feature combinations present':"SELECT count(*) FROM models CROSS JOIN features LEFT JOIN feature_evidence USING(model_id,feature_id) WHERE status IS NULL",
 'valid evidence states':"SELECT count(*) FROM feature_evidence WHERE status NOT IN ('A','S','O','N','U')",
 'known cells have a value':"SELECT count(*) FROM feature_evidence WHERE status IN ('A','S','O') AND trim(value)=''",
 'unknown cells have no positive value':"SELECT count(*) FROM feature_evidence WHERE status='U' AND trim(value)<>''",
 'feature sources resolve':"SELECT count(*) FROM feature_evidence LEFT JOIN sources USING(source_id) WHERE url IS NULL OR url=''",
 'price sources resolve':"SELECT count(*) FROM trim_prices LEFT JOIN sources USING(source_id) WHERE url IS NULL OR url=''",
 'service sources resolve':"SELECT count(*) FROM services LEFT JOIN sources USING(source_id) WHERE url IS NULL OR url=''",
 'listed trim-price minimum matches model minimum':"SELECT count(*) FROM (SELECT model_id,min(CAST(price_rmb AS INTEGER)) p FROM trim_prices GROUP BY 1) t JOIN models m USING(model_id) WHERE t.p<>CAST(m.price_min_rmb AS INTEGER)",
}
out={k:query(q)[0][0] for k,q in checks.items()}
assert not any(out.values()),out
(R/'qa_checks.json').write_text(json.dumps(out,indent=2))
save('coverage_by_feature',"""SELECT feature_id, count(*) denominator,
 sum(status IN ('A','S','O','N')) documented, sum(status='S') explicitly_standard,
 sum(status='U') unknown FROM feature_evidence GROUP BY feature_id ORDER BY documented DESC,feature_id""")
save('coverage_by_model',"""SELECT model_id, count(*) denominator, sum(status<>'U') documented,
 sum(status='S') explicitly_standard, sum(status='U') unknown FROM feature_evidence GROUP BY model_id""")
save('review_queue',"""SELECT e.model_id,e.feature_id,e.status,
 CASE WHEN status='U' THEN 'Find trim-level configuration or dated local evidence'
 ELSE 'Confirm trim entitlement and software rollout' END next_action,e.source_id,s.url
 FROM feature_evidence e JOIN sources s USING(source_id) WHERE status IN ('U','A')
 ORDER BY CASE WHEN status='U' THEN 0 ELSE 1 END, model_id,feature_id""")
save('price_ladder',"""SELECT model_id,trim,CAST(price_rmb AS INTEGER) price_rmb,source_id FROM trim_prices ORDER BY model_id,price_rmb""")
evidence=query('SELECT e.model_id,e.feature_id,e.status,e.value,e.source_id,s.url,e.evidence_note FROM feature_evidence e JOIN sources s USING(source_id)')
m=query('SELECT model_id,model,snapshot,price_min_rmb,price_basis FROM models')
f=query('SELECT feature_id,definition FROM features')
esc=lambda x:html.escape(str(x or ''))
lookup={(a,b):(c,d,e,u,n) for a,b,c,d,e,u,n in evidence}
known=sum(q[2]!='U' for q in evidence)
rows=''
for mid,name,snap,price,basis in m:
 rows+='<tr><th>'+esc(name)+'<small>'+esc(snap)+' | '+(f'¥{int(price):,}' if price else 'price not verified')+'</small></th>'
 for fid,_ in f:
  st,val,sid,url,note=lookup[mid,fid]
  rows+=f'<td class="{st}" title="{esc(note)}"><a href="{esc(url)}" target="_blank">{st} · {esc(sid)}</a><small>{esc(val) or "Not confirmed"}</small></td>'
 rows+='</tr>'
service=''
for a,b,c,d,e,g,h,i,j in query('SELECT * FROM services'):
 service+=f'<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(d) or "Unverified"}</td><td>{esc(e)}</td><td>{esc(g)}</td><td>{esc(i)} · {esc(j)}</td></tr>'
(R/'dashboard.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>China NEV cockpit intelligence</title><style>
*{{box-sizing:border-box}}body{{font:15px Arial,sans-serif;max-width:1500px;margin:36px auto;padding:0 24px;color:#183746;background:#f7f9fa}}h1{{font-size:34px;letter-spacing:-1px}}h2{{margin-top:36px}}.kpis{{display:flex;gap:18px;flex-wrap:wrap}}.kpis div{{padding:16px;background:#fff;border-left:4px solid #007d81;min-width:170px}}strong{{font-size:26px;display:block}}.wrap{{overflow:auto}}table{{border-collapse:collapse;background:white;width:100%}}th,td{{border:1px solid #d5e2e5;text-align:left;padding:10px;vertical-align:top}}th{{background:#e4edef}}td{{min-width:120px}}small{{display:block;line-height:1.4;margin-top:4px}}a{{color:#00636b;font-weight:bold}}.S{{background:#9dd3c8}}.A{{background:#e0f0ed}}.U{{background:#f1f2f3;color:#777}}p{{max-width:1050px;line-height:1.55}}</style>
<h1>China NEV cockpit &amp; connected services</h1><p>Independent desk research | China | evidence reviewed 24 December 2026. Model snapshots span launch and current documentation, not a representative sales-weighted sample.</p><div class="kpis"><div><strong>{len(m)}</strong>model snapshots</div><div><strong>{len(evidence)}</strong>feature cells</div><div><strong>{known}/{len(evidence)}</strong>documented cells</div><div><strong>{len(out)}</strong>automated checks passed</div></div>
<h2>Feature evidence matrix</h2><p><b>S</b> explicitly standard in stated scope · <b>A</b> documented, trim status unverified · <b>U</b> not confirmed. Click source IDs to inspect the OEM source. No inference of actual fitment or market penetration.</p>
<div class="wrap"><table><thead><tr><th>Model / snapshot</th>{''.join('<th>'+esc(n)+'</th>' for _,n in f)}</tr></thead><tbody>{rows}</tbody></table></div>
<h2>Service entitlement and monetization</h2><p>Do not compare a paid add-on with a basic connectivity allowance as equivalent functionality. Some Tesla terms come from indexed official excerpts.</p><div class="wrap"><table><tr><th>Model</th><th>Service</th><th>RMB</th><th>Term</th><th>Conditions</th><th>Evidence</th></tr>{service}</table></div>
<h2>Review priorities</h2><p>Verify unresolved cells against trim-level configurators; record software region, rollout and service eligibility; retain historical snapshots rather than overwrite.</p></html>''',encoding='utf-8')
print('QA:',out,'; documented',known,'/',len(evidence))
