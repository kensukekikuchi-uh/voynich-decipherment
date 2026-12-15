"""Strict supplementary running-text comparison. Only given endpoint pages, no re-ordering."""
from pathlib import Path
from collections import defaultdict
import json,re,sys,hashlib
src=Path(sys.argv[1]); allpages='--held' in sys.argv
ends=[31,32,39,40,47,48]+([55,56] if allpages else [])
need={f'f{n}v' for n in ends}|{f'f{n+1}r' for n in ends}
main=defaultdict(list);other=defaultdict(list)
def tokens(s):
 s=re.sub('<[^>]*>','',s.replace('<->','.'))
 s=re.sub(r'\[[^\]]*\]','?',s)
 s=re.sub(r'@\d+;','?',s)
 s=s.replace('{','').replace('}','').replace("'",'').replace(',','.')
 return [t if re.fullmatch('[a-z]+',t) else '?' for t in s.split('.') if t]
for raw in src.read_text(encoding='latin1').splitlines():
 m=re.match(r'^<(f\d+[rv])\.(\d+),([^>]+)>\s*(.+)',raw)
 if not m or m[1] not in need:continue
 z=main if m[3].endswith('P0') else other
 z[m[1]].append((int(m[2]),m[3],tokens(m[4])))
def endpoint(v):
 a=main[v]
 s=[(row,t) for row,zone,words in a for t in words]
 end=v.endswith('v')
 segment=s[-5:] if end else s[:5]
 return dict(n=len(s),position=[t[0] for t in segment],words=[t[1] for t in segment],outside_P0=[(r,z) for r,z,w in other[v]],n_loci=len(a))
assert set(main)==need
w={v:endpoint(v) for v in sorted(need)}
assert all(e['n']>=5 for e in w.values())
def match(u,v,k):
 a=w[u]['words'][-k:];b=w[v]['words'][:k]
 return None if '?' in a+b else a==b
rows=[];summary={}
for n in ends:
 for m in ends:
  a=f'f{n}v';b=f'f{m+1}r'
  kind=('actual' if n%8==0 else 'adjacent_control') if n==m else 'nonadjacent_control'
  rows.append(dict(end=a,start=b,kind=kind,equal_lengths_1_to_5=[match(a,b,q) for q in range(1,6)]))
for typ in ['actual','adjacent_control','nonadjacent_control']:
 t=[r['equal_lengths_1_to_5'] for r in rows if r['kind']==typ]
 summary[typ]=[dict(length=i+1,total=len(t),known=sum(x[i]!=None for x in t),equal=sum(x[i]==True for x in t)) for i in range(5)]
print(json.dumps(dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),included_holdout=allpages,summary=summary,edges=w,raw=rows),indent=2))

