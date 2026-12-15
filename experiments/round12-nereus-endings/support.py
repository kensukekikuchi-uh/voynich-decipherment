"""Mechanistic diagnostic. Source code from external records is never executed."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from hashlib import sha256
import os,sys,ast,json,re
BASE=Path(__file__).resolve().parent
KEY=Path(os.environ.get('NEREUS_CODE',BASE.parent/'round12-nereus-decoder')).resolve()
DATA=Path(os.environ.get('NEREUS_DATA',BASE)).resolve()
sys.path.insert(0,str(KEY))
from decode import RULES,decode,steps
from comparison import align,greek
def verify(path,digest):
 val=path.read_bytes()
 assert sha256(val).hexdigest()==digest,path
 return val
verify(KEY/'decode.py','ee42bed5efca17c013770b893499ddf736c1affaaf314f6ea56963646c888f80')
def criteria():
 b=verify(DATA/'stats-unexecuted.txt','eb311a7487b89314899d693751bb247347adabe0668c13e002f32384353db2e4')
 a={}
 for st in ast.parse(b).body:
  if not isinstance(st,ast.Assign):continue
  key=st.targets[0].id
  if key in ('VOWELS','LEGALENDS'):
   v=st.value; assert isinstance(v,ast.Call) and getattr(v.func,'id','')=='set'
   a[key]=set(ast.literal_eval(v.args[0]))
  elif key=='LEGAL_BI':a[key]=set(ast.literal_eval(st.value))
 w=verify(DATA/'legal_endings.txt','6766045f79cc30bd60200b752edd6a7fdd876a87af7e3db1627042d04a37b342').decode()
 rules={s.split('#')[0].strip() for s in w.splitlines() if s.split('#')[0].strip()}
 mono={t for t in rules if len(t)==1};bi={t for t in rules if len(t)==2}
 assert mono==a['VOWELS']|a['LEGALENDS']
 assert len(rules)==len(mono)+len(bi)
 assert all(t[-1] in a['VOWELS'] for t in bi^a['LEGAL_BI'])
 return a['VOWELS'],mono,a['LEGAL_BI'],bi
VOW,MONO,BI,LIST=criteria()
def score(y):
 return int(y[-1] in MONO),int(y[-1] in VOW or y[-2:] in BI)
def total(ys):
 n=a=b=0
 for y in ys:
  m,u=score(y);n+=1;a+=m;b+=u
 return dict(n=n,mono=a,bi=b)
ALPH=sorted({u for u in RULES if len(u)==1}-set('xv'))
UNITS=sorted(u for u in RULES if set(u)<=set(ALPH))
assert len(ALPH)==20 and len(UNITS)==41
def rows():
 home=Path.cwd()
 try:
  os.chdir(DATA)
  return align()
 finally:os.chdir(home)
def corpora():
 draws=defaultdict(list)
 stats=Counter()
 for loc,tag,body,input_,out in rows():
  positions=(len(input_)==len(out) and [i for i,w in enumerate(input_) if w=='-']==[i for i,w in enumerate(out) if w=='-'])
  for i,x in enumerate(input_):
   if x=='-':continue
   leg=set(x)<=set(ALPH)
   reg=True
   for residual,key in [(False,'strict'),(True,'matched')]:
    g=decode(x,residual)
    ok=positions and g==out[i] and '?' not in g
    if ok:stats[key]+=1
    if leg and ok:draws[key].append((loc.split('.')[0],x))
   if leg:draws['clear'].append((loc.split('.')[0],x))
 assert stats==dict(matched=37620,strict=37476),stats
 return draws
def published():
 raw=[y for _,_,_,s,outs in rows() for y in outs]
 ws=greek(raw);assert len(ws)==37864
 pairs=[(y,w[0]) for y in raw if (w:=greek([y]))]
 assert [p[1] for p in pairs]==ws
 lm=[(y,w) for y,w in pairs if w.endswith('Λ')]
 st=total(ws)
 nonletters=Counter(x for t in raw for x in t if not 'Α'<=x<='Ω')
 return {'tokens':len(ws),'raw_legal':st,'script_bigrams':len(BI),'list_bigrams':len(LIST),
 'vowel_redundant_entries':len(BI^LIST),'lambda_forms':len(lm),
 'lambda_exclusion_mono':st['mono']-len(lm),'raw_before_normalizing':dict(Counter(y for y,w in lm).most_common(6)),
 'raw_non_letters':nonletters,'k_total_deposited':sum(w.count('Κ')for w in ws)}
def save(file,d):
 article=json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
 p=Path(file)
 if p.exists():assert p.read_text()==article,file
 else:p.write_text(article)
 print(p,sha256(article.encode()).hexdigest(),flush=True)

