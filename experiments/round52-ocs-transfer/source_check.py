"""Post-result, not a second significance test. Check the single shared pair at its exact positions."""
import re,html,json,os,hashlib,ast
from pathlib import Path
D=Path(os.environ['VOY_MARG_DATA'])
for f,row in json.load(open('sources.json')).items():assert hashlib.sha256((D/f).read_bytes()).hexdigest()==row['sha256']
res=json.load(open('result.json'))
site=[['f23v.9',1,2,'dal'],'dar','ДАЛЪ','ДАРЪ',['251641',16]]
for v in ('ZL','IT','RF','VT'):
 assert res[v]['anchor_plus_any']['items']==[site]
 assert res[v]['general_3up']['items']==[site]
out={'placement':site}
hits=res['ZL']['length3']['hits']
sub={w:n for w,n in hits.items() if w.startswith('da')}
out['concentration']=dict(hits=sub,total=sum(sub.values()),n=sum(hits.values()))
for f in ('m52supr.htm','m52supr213v.html'):
 s=' '.join(html.unescape(re.sub('<[^>]*>','',(D/f).read_text())).split())
 assert s.count('ти бѣ далъ даръ')==1
 if f.endswith('html'):assert 'ἣν ἔδωκέ σοι χάριν' in s
 out[f]='contains unique sequence'
q=(D/'m51ocs0.conllu').read_text()
line=q[:q.index('# sent_id = 251641\n')].count('\n')+1
part=q.split('# sent_id = 251641\n')[1].split('\n\n')[0].splitlines()
out['proiel']=[(n+line,t[0],t[1],t[3],t[6],t[7]) for n,s in enumerate(part,1) if 13<=n<=18 for t in [s.split('\t')]]
assert tuple(part[i-1].split('\t')[1] for i in (16,17))==('далъ','даръ')
letters={a.targets[0].id:ast.literal_eval(a.value) for a in ast.parse((D/'m51pa1.py').read_text()).body if isinstance(a,ast.Assign)}
lookup=letters['PER_ANKH_DATABASE']
V='АОУЕИЫ'
def decode(w):
 raw=''.join(lookup[k] for k in w)
 r=''
 for i,c in enumerate(raw):
  r+=c
  if c in V: continue
  if i==len(raw)-1:r+='ъ'
  elif raw[i+1] not in V and raw[i:i+2].lower() not in letters['ALLOWED_ONSETS']:
   r+='ь' if c in 'ЗМДЦ' else 'ъ'
 return r
out['adjacent']=[(w,decode(w)) for w in ('otshy','dal','dar','oldar')]
assert all(out['adjacent'][i+1][1].upper()==site[i+2] for i in range(2))
print(json.dumps(out,ensure_ascii=False,indent=2))

