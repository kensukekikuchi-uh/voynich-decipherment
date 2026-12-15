"""Literal Parker Key v50.5 register and conditional comparison to one medieval table."""
import gzip, hashlib, json, os, re, subprocess, sys
from pathlib import Path
def main():
 d=Path(os.environ['VOY_MARG_DATA'])
 files=json.loads(Path('sources.json').read_text())
 for f,p in files.items():
  name=d/f
  if '--get' in sys.argv and not name.exists():
   data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',p['url']])
   assert hashlib.sha256(data).hexdigest()==p['sha256'], f
   with name.open('xb') as out: out.write(data)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==p['sha256'],f
 from collections import Counter,defaultdict
 import itertools,math
 assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='529051e09fed91d8c72140aa52693a3eb2b3f8782405b2c130ee21b266811ffe'
 assert hashlib.sha256(Path('POSITIONS.json').read_bytes()).hexdigest()=='e8cb99c3175a23982aecc5062b9460aba94cf9a6c78936f494dcba1b69802d01'
 pos=json.loads(Path('POSITIONS.json').read_text())
 panels=pos['panels']
 words=[r[1] for r in pos['stars']]
 expected=[r[2] if r[-1] else None for r in pos['stars']]
 assert len(words)==len(set(words))==9
 assert len(set(expected)-{None})>=2 and sum(bool(s) for s in expected)>=3
 assert all((row[2] in panels.values())==row[-1] for row in pos['stars'])
 def ivtff(suffix):
  for ln,t in enumerate((d/suffix).read_text(encoding='latin1').splitlines(),1):
   m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
   if not m:continue
   loc,kind,s=m.groups()
   s=s.replace('<->','|').replace('<~>','|')
   s=re.sub(r'<[^>]*>','',s).strip()
   s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
   s=s.translate(str.maketrans('','','{}!\'')) # unknowns retained
   yield loc,kind,s,ln
 def keys(f):
  txt=(d/f).read_text()
  try:obj=json.loads(txt);err=None
  except json.JSONDecodeError as e:err=str(e)
  rows=[json.loads(m[1]) for line in txt.splitlines() if (m:=re.fullmatch(r'\s*(\{.*\})\s*,?\s*',line))]
  assert len(rows)==txt.count('"eva"')+txt.count('"suffix"')
  if not err:
   assert rows==obj['morphemes'] and obj['recursion_cap']==12
  assert all(rows[18+i]['eva']==w and rows[18+i]['latin'].split()[0]==name for i,(name,w,*_) in enumerate(pos['stars']))
  assert rows[27]['eva']=='oteoteedy'
  ev={r['eva'] for r in rows if 'eva' in r}
  su={r['suffix'] for r in rows if 'suffix' in r}
  assert all(re.fullmatch('[a-z]+',s) for s in ev|su)
  return ev,su,dict(n_rows=len(rows),eva_distinct=len(ev),suffix=sorted(su),json_error=err,n_variants=len(rows)-41)
 def count(fs,ev,su):
  # suffix recursion over the registered strings. DP enumerates ALL segmentations for liberal bound.
  lens=set(map(len,ev|su))
  def parse(w):
   bounds={0}
   for end in range(1,len(w)+1):
    if any(end-L in bounds and w[end-L:end] in ev|su for L in lens):bounds.add(end)
   cur={w}
   for n in range(13):
    if cur & ev:
     assert len(w) in bounds
     return [True,n==0,True,True]
    cur={t[:-len(a)] for t in cur for a in su if t.endswith(a)}
    if not cur:break
   return [True,False,False,len(w) in bounds]
  result={}
  for i,col in enumerate(['all','exact','plus_suffix','unlimited']):
   result[col]={'types':0,'tokens':0}
  no=Counter()
  for w,n in fs.items():
   mask=parse(w)
   if not mask[-1]:no[w]=n
   for c,m in zip(result.values(),mask):
    if m:c['types']+=1;c['tokens']+=n
  result['common_unreachable']=sorted(no.items(),key=lambda p:-p[1])[:8]
  result['listed_roots_or_compounds_attested']=len(set(fs)&ev)
  return result
 eng={f:keys(f) for f in ['m53p50.txt','m53p0.txt']}
 out={'stock':{k:v[-1] for k,v in eng.items()},'editions':{}}
 a,b=eng.values()
 out['stock'].update(shared=len(a[0]&b[0]),union=len(a[0]|b[0]))
 eng['union_sensitivity']=(a[0]|b[0],a[1]|b[1],{})
 def match(labels):
  return {w:sorted(loc for loc,t in labels.items() if t==[w]) for w in words}
 def score(hits):
  unique=[set(panels[x.split('.')[0]] for x in hits[w]) for w in words]
  result={}
  for key,signs in [('main',expected),('strict5',[x if i not in (4,6) else None for i,x in enumerate(expected)])]:
   ok=[[int(u=={sg}) for sg in signs] for u in unique]
   obs=sum(r[i] for i,r in enumerate(ok))
   anycount=sum(s in u for s,u in zip(signs,unique))
   bins=Counter(sum(r[i] for r,i in zip(ok,perm)) for perm in itertools.permutations(range(9)))
   assert sum(bins.values())==math.factorial(9)
   result[key]=dict(n=sum(bool(x) for x in signs),unique=obs,any=anycount,histogram=dict(sorted(bins.items())),
      p_ge=sum(v for k,v in bins.items() if k>=obs)/math.factorial(9))
  return result
 labels={}
 for typ,f in [('ZL','m47fixzl.txt'),('IT','IT2a-n.txt'),('RF','RF1b-e.txt'),('VT','VT0e-n.txt')]:
  kinds=Counter();fs=Counter();lbls={};in_l={w:[] for w in words};in_c={w:[] for w in words}
  other=0;excluded=0;unknown=Counter()
  for loc,kind,s,ln in ivtff(f):
   if loc=='f89v2.26':excluded+=1;continue
   ts=[w for w in re.split(r'[.|]',s.replace(',','')) if w]
   for w in ts:
    if re.fullmatch('[a-z]+',w):fs[w]+=1
    else:other+=1
   if loc.split('.')[0] not in panels:continue
   kinds[kind]+=1
   if kind=='Lz':
    assert loc not in lbls
    lbls[loc]=ts
   for w in ts:
    if w not in words:continue
    if kind=='Lz':in_l[w].append(loc)
    elif kind.startswith('C'):in_c[w].append(loc)
  compound=[json.loads(line.strip().rstrip(','))['eva'] for line in (d/'m53p0.txt').read_text().splitlines()[53:59]]
  compounds={x:{'exact':fs[x],'substrings_in_complete_tokens':sum(n*w.count(x) for w,n in fs.items())} for x in compound}
  labels[typ]=lbls
  hits=match(lbls)
  out['editions'][typ]=dict(secondary_six=compounds,non_ascii_lower_or_unclear=other,excluded=excluded,counts={k:count(fs,ev,su) for k,(ev,su,_) in eng.items()},
   panel_kinds=kinds,single_locus=hits,single_word_inside_Lz=in_l,rings=in_c,whole={w:fs[w] for w in words},score=score(hits))
 samekeys=labels['ZL'].keys() & labels['IT'].keys()
 agree={loc:labels['ZL'][loc] for loc in samekeys if labels['ZL'][loc]==labels['IT'][loc]}
 hits=match(agree)
 out['consensus']=dict(shared=len(samekeys),agreed=len(agree),agreed_one=sum(len(x)==1 for x in agree.values()),single_locus=hits,score=score(hits))
 string=json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
 if '--check' in sys.argv:assert string==Path('result.json').read_text()
 else:Path('result.json').write_text(string)
 print(json.dumps(out['consensus'],ensure_ascii=False))
if __name__=='__main__':main()

