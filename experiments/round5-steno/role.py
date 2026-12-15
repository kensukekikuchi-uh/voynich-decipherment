"""Exploratory role sensitivity on already scored passages, no change to original decision."""
import random,json,itertools,os,gzip,sys
from statistics import median
from collections import Counter,defaultdict
from pathlib import Path
import decode as d
D=Path(__file__).resolve().parent
role={k:'N'if not v else 'L'if len(v)==1 else 'W'for k,v in d.KEY.items()}
modes={'all':'','unknownNull':'N','unknownWord':'W','lettersOnly':'NW','unknownLetter':'L','quotient':''}
readers=[sum(r,[])for r in d.ro()]
train=[d.ABC.index(c)+1 if c!='?'else 0 for c in ''.join((D/'PASINI.txt').read_text().split())]
agree=[v if v==w else 0 for v,w in zip(*readers)]
def code(k,v,mode):
 return '?'if not v or role[v]in modes[mode]else k[v]
def series():
 rng=random.Random(14110629)
 counts=Counter(v for v in d.KEY.values()if len(v)==1)
 groups=[sorted(x for x,n in counts.items()if n==j)for j in sorted(set(counts.values()))]
 groups.append(sorted(x for x in set(d.KEY.values())if len(x)>1))
 for _ in range(4095):
  val={'':''}
  for group in groups:
   h=group[:];rng.shuffle(h);val.update(zip(group,h))
  out={i:val[u]for i,u in d.KEY.items()}
  assert sorted(out.values())==sorted(d.KEY.values())
  yield out
def fingerprint(mode):
 def process(a):
  return [None if not v or role[v]in modes[mode] else d.KEY[v]if mode=='quotient' else v for v in a]
 a,b=process(train),process(agree)
 common=Counter(t for t in a if t is not None)&Counter(t for t in b if t is not None)
 mask=lambda y:''.join('1'if v is not None else'0'for v in y)
 return [len(common),sum(v>=2 for v in common.values())],mask(a),mask(b)
def cipher(key,mode):
 k={v:code(key,v,mode)for v in [0,*d.KEY]}
 out=[''.join(map(k.get,rr))for rr in readers]
 if mode=='quotient':
  g={d.KEY[v]:k[v]for v in d.KEY};assert len(g)==len(set(d.KEY.values()))
  assert all(y==''.join(g[d.KEY[v]]if v else '?'for v in rr) for y,rr in zip(out,readers))
  assert all(y==''.join(k[v]for v in rr if not v or d.KEY[v]!='')for y,rr in zip(out,readers))
 return out
def create():
 refs={mode:''.join(lines)for mode,lines in d.plain().items()}
 summary={};cache={};rows=defaultdict(lambda:defaultdict(lambda:[[],[]]))
 for mode in modes:
  if mode=='quotient':
   assert cipher(d.KEY,'all')==cipher(d.KEY,mode)
   continue
  for k in itertools.chain([d.KEY],series()):
   if mode=='all':assert cipher(k,mode)==cipher(k,'quotient')
   q1,q2=cipher(k,mode)
   for r,x in refs.items():
    for i,q in enumerate([q1,q2]):
     if (r,q)not in cache:cache[r,q]=d.semi(q,x)[0]
     rows[mode][r][i].append([cache[r,q],len(q)])
  print('computed',mode,flush=True)
 rows['quotient']=rows['all']
 (D/'role_nulls.json.gz').write_bytes(gzip.compress(json.dumps(rows,separators=(',',':'),sort_keys=True).encode(),mtime=0))
 for mode in modes:
  summary[mode]={}
  for r,ref in refs.items():
   out=[]
   for q in cipher(d.KEY,mode):
    score,end,start=d.dyn(q,ref)
    out.append(dict(d=score,n=len(q),frac=score/len(q),span=[start,end],match=d.match(q,ref)['length'],sha=d.hc(q.encode())))
   summary[mode][r]=out
 (D/'role_readings.json').write_text(json.dumps(summary,sort_keys=True,indent=1)+'\n')
def audit():
 rows=json.loads(gzip.decompress((D/'role_nulls.json.gz').read_bytes()))
 out=json.loads((D/'role_readings.json').read_text())
 primary=json.loads((D/'verification.json').read_text())
 for mode in modes:
  den=[[len(s)for s in cipher(k,mode)]for k in itertools.chain([d.KEY],series())]
  for r in ['visible','expanded']:
   for i,l in enumerate(out[mode][r]):
    trial=rows[mode][r][i]
    assert len(trial)==4096 and [v[i]for v in den]==[k[1]for k in trial]
    assert trial[0]==[l['d'],l['n']]
    if mode in ('all','quotient'):
     ref=primary['arms'][r]['readers'][i]
     assert l['d']==ref['edits'] and l['n']==ref['lenRead'] and l['sha']==ref['decodeSHA']
    arr=[a/b for a,b in trial[1:]]
    hits=sum(a*l['n']<=l['d']*b for a,b in trial[1:])
    l.update(median=median(arr),minimum=min(arr),hits=hits,p=(hits+1)/4096)
  print(mode,fingerprint(mode)[0],[(v['d'],v['n'],v['hits'],v['span'],v['match']) for v in out[mode]['visible']])
  out[mode]['sig']=fingerprint(mode)
 assert out['all']['visible']==out['quotient']['visible']
 return out
def exposure(out):
 import windows as w
 v=w.data if hasattr(w,'data')else json.loads((D/'windows.json').read_text())
 for edition,r in v['vms'].items():
  pieces,_=w.check_vm(*edition.split('_'))
  for mode in modes:
   sig,a,b=fingerprint(mode)
   tag=out[mode].setdefault('ms408',{}).setdefault(edition,{})
   for q,text in pieces.items():
    x=r[q]['sameUnknowns']
    y=x if mode in ('all','quotient')else w.measure(text,a,b)
    def maxs(row):return [row[k]['disjoint']['maximum']for k in ('once','twice')]
    tag[q]=dict(originalMask=maxs(x),roleMask=maxs(y),examples=[y[k]['disjoint']['exampleStarts']for k in ('once','twice')])
  print(edition,'done',flush=True)
 return out
if __name__=='__main__':
 if '--create'in sys.argv:create()
 out=audit()
 if '--windows'in sys.argv:
  summary=exposure(out)
  (D/'role.json').write_text(json.dumps(summary,sort_keys=True,indent=1)+'\n')
 else:
  z=json.loads((D/'role.json').read_text())
  assert all(z[k][mode]==json.loads(json.dumps(r)) for k,x in out.items()for mode,r in x.items())

