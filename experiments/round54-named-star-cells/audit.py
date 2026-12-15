"""Conditional independent catalogue. Python 3.12 stdlib. No external script executed."""
import hashlib, json, os, re, subprocess, sys, math, random, itertools
from pathlib import Path
from collections import Counter, defaultdict
def main():
 d=Path(os.environ['VOY_MARG_DATA'])
 files=json.loads(Path('sources.json').read_text())
 analyze_only='--numeric' in sys.argv
 required={'m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt','m54mm'}
 for f,p in files.items():
  if analyze_only and f not in required:continue
  name=d/f
  if '--get' in sys.argv and not name.exists():
   for url in [p['url']]+([p['mirror']] if 'mirror' in p else []):
    try:data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',url])
    except subprocess.CalledProcessError:continue
    if hashlib.sha256(data).hexdigest()!=p['sha256']:continue
    with name.open('xb') as out:out.write(data)
    break
  assert hashlib.sha256(name.read_bytes()).hexdigest()==p['sha256'],f
 assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='b1c9a8a90d5edb2132dbf75cfbd0265aa892c15dff2dce289b08e7b36703787e'
 assert hashlib.sha256(Path('POSITIONS.json').read_bytes()).hexdigest()=='f9f7b900ec5872089b644b7cc2d9362df98015bb13fdd980a272138fb7c451b0'
 pos=json.loads(Path('POSITIONS.json').read_text())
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

 def cell(word):
  w=re.sub('[^A-Z]','',word.upper())
  assert w
  return sum(ord(ch)-64 for ch in w)%257
 editions={'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','VT':'VT0e-n.txt','RF':'RF1b-e.txt'}
 pages=['f68r1','f68r2','f68r3']
 labels={}
 for code,src in editions.items():
  labels[code]={}
  for loc,kind,s,ln in ivtff(src):
   if kind!='Ls' or loc.split('.')[0] not in pages:continue
   parts=re.split(r'[.\s]+',s.replace(',',''))
   good=all(re.fullmatch('[a-z]+',w) for w in parts)
   c=cell(''.join(parts)) if good else None
   assert loc not in labels[code]
   labels[code][loc]=[ln,parts,c]
 assert [sum(k.startswith(p+'.') for k in labels['ZL']) for p in pages]==[29,24,11]
 named={z['word']:z['star'] for z in pos['selected']}
 locs={z['word']:z['loc'] for z in pos['selected']}
 assert all(labels['ZL'][locs[s]][1]==[s] and cell(s)==cell(n) for s,n in named.items())
 assert all([loc for loc,(_,w,_) in labels['ZL'].items() if loc.startswith('f68r1.') and w==[s]]==[locs[s]] for s in named)
 stars={}
 rows=(d/'m54mm').read_text().splitlines()[13:464]
 for i,row in enumerate(rows,14):
  word=row[:18].strip()
  tail=re.split(r'\d{4}-\d\d-\d\d',row)[0].split()
  mag,band,ra,dec=tail[-6],tail[-5],float(tail[-2]),float(tail[-1])
  assert word not in stars and 0<=ra<360 and -90<=dec<=90
  stars[word]=[i,float(mag) if mag!='_' else None,band,ra,dec,cell(word)]
 assert len(stars)==451
 def pools(limit):
  out=[[] for _ in range(257)]
  for word,(line,mag,band,ra,dec,c) in stars.items():
   if band=='V' and mag is not None and mag<=limit and dec>-39.9125:
    out[c].append(word)
  assert all(n in out[cell(s)] for s,n in named.items())
  return out
 rosters={m:pools(m) for m in (6,3)}
 metadata={m:dict(stars=sum(map(len,roster)), occupied=sum(bool(r) for r in roster),unique=sum(len(r)==1 for r in roster),multiplicity=sorted(Counter(map(len,roster)).items())) for m,roster in rosters.items()}
 def eligible(code,page):
  return [(loc,w,c) for loc,(_,w,c) in labels[code].items() if loc.startswith(page+'.') and c is not None]
 def counts(cells,roster):
  multiplicity=[len(roster[c]) for c in cells]
  return [sum(n>0 for n in multiplicity),sum(n==1 for n in multiplicity)]
 summaries={}
 for code,data in labels.items():
  for page in pages:
   row=eligible(code,page)
   flag=[k for k,(_,w,c) in data.items() if k.startswith(page+'.') and c is None]
   single=[c for l,w,c in row if len(w)==1]
   summaries[code+' '+page]={'total':len(row)+len(flag),'reject':flag,'eligible':len(row),'one_word_n':len(single),'same_eligible_letters_as_ZL_IT':sum(labels['ZL'].get(l,[0,None])[1]==labels['IT'].get(l,[0,None])[1]==w for l,w,c in row)}
   for m,roster in rosters.items():
    summaries[code+' '+page][m]={'hit_and_singular':counts([c for l,w,c in row],roster),'one_word_hit_and_singular':counts(single,roster)}
 examples={}
 for word,name in named.items():
  c=cell(word);loc=locs[word]
  examples[name]=dict(cell=c,IAU=stars[name],loc=loc,plates={code:ed.get(loc) for code,ed in labels.items()},other_loci={code:[l for l,(_,w,v) in ed.items() if l!=loc and v==c] for code,ed in labels.items()},collisions={m:[(n,stars[n][0]) for n in roster[c]] for m,roster in rosters.items()})
 Z=eligible('ZL','f68r1')
 raw=[[ord(x)-97 for x in ''.join(w)] for l,w,c in Z]
 def values(keys):
  return [sum(keys[j] for j in a)%257 for a in raw]
 keys=list(range(1,27));assert values(keys)==[c for l,w,c in Z]
 rng=random.Random(541215)
 sims={m:[Counter(),Counter()] for m in rosters}
 mult={m:[len(a) for a in roster] for m,roster in rosters.items()}
 for _ in range(99999):
  order=keys.copy();rng.shuffle(order)
  cv=values(order)
  for m,L in mult.items():
   ns=[L[c] for c in cv]
   sims[m][0][len(ns)-ns.count(0)]+=1
   sims[m][1][ns.count(1)]+=1
 simout={}
 for m in sims:
  obs=counts(values(keys),rosters[m])
  simout[m]=[]
  for n,F in zip(obs,sims[m]):
   ties=sum(k for i,k in F.items() if i>=n)
   assert sum(F.values())==99999
   simout[m].append(dict(observed=n,mean=round(sum(i*k for i,k in F.items())/99999,5),tail_at_least=ties,p_plus_one=(1+ties)/1e5,histogram=sorted(F.items())))
 unused=sorted(set('abcdefghijklmnopqrstuvwxyz')-set(''.join(named)))
 swaps=[]
 for a,b in itertools.combinations(unused,2):
  i,j=ord(a)-97,ord(b)-97
  alt=keys.copy();alt[i],alt[j]=alt[j],alt[i]
  changed=[(l,c,new) for (l,w,c),new in zip(Z,values(alt)) if c!=new]
  assert not set(k for k,_,_ in changed)&set(locs.values())
  if changed:swaps.append([a+b,changed,counts(values(alt),rosters[6])])
 ancient=[[x,n,cell(x),cell(n),cell(x)==cell(n)] for x,n in pos['old']]
 def sep(a,b):
  ra,dec=map(math.radians,stars[a][3:5]); rb,db=map(math.radians,stars[b][3:5])
  return math.degrees(math.acos(math.sin(dec)*math.sin(db)+math.cos(dec)*math.cos(db)*math.cos(ra-rb)))
 links=list(itertools.combinations(range(3),2))
 names=list(named.values())
 sky=[sep(names[i],names[j]) for i,j in links]
 diagram={}
 for reader in ['P','Q']:
  points=[r[reader] for r in pos['selected']]
  lengths=[math.dist(points[i],points[j]) for i,j in links]
  ratios=[s/max(sky) for s in sky]; image=[k/max(lengths) for k in lengths]
  dif=[abs(u-v) for u,v in zip(ratios,image)]
  diagram[reader]=dict(pixel=[round(v,4) for v in lengths],scaled=[round(v,5) for v in image],error=[round(v,5) for v in dif],passed=max(dif)<=.10)
 geom={'pairs':[(names[i],names[j]) for i,j in links],'spherical_deg':[round(v,4) for v in sky],'scaled':[round(v,5) for v in ratios],'diagram':diagram}
 by_locus={code:{k:[ln,c,len(w) if c is not None else None,len(rosters[6][c]) if c is not None else None,len(rosters[3][c]) if c is not None else None] for k,(ln,w,c) in ed.items()} for code,ed in labels.items()}
 output=dict(IAU=metadata,examples=examples,summary=summaries,null=simout,swaps=swaps,ancient=ancient,geometry=geom,by_locus=by_locus)
 print(json.dumps(output,ensure_ascii=False,indent=1))
if __name__=='__main__':main()

