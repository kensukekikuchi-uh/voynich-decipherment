"""Rebuild reduced data: locations and common-run lengths, never actual recipes."""
from collections import Counter
from pathlib import Path
import os,sys,re,json,hashlib,itertools
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'round3-starheads'))
from freeze_labels import source,parse,PANEL,glyphs,meta
C=Path(os.environ.get('GLASGOW_CACHE','/tmp/voy_ing'))
def read(j):return json.loads((B/j).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lcs(a,b):
 z=[0]*(len(b)+1);best=0
 for i,x in enumerate(a):
  prev=z;z=[0]
  for j,y in enumerate(b):
   size=prev[j]+1 if x is not None and x==y else 0
   z.append(size);best=max(best,size)
 return best
def read_labels(s):
 data={};last=None
 for x in source(s):
  a=parse(x)
  if not a:continue
  k,n,sep,t,v=a
  if k not in PANEL or t=='P0':continue
  if sep=='+':
   if last is not None:
    assert last[0]==k and last[2]==t
    data[last]=()
   continue
  v=re.sub(r'<![0-9]+[a-z]?>','',v.strip())
  last=(k,n,t)
  assert last not in data
  data[last]=glyphs(v) if re.fullmatch('[a-z]+',v) else ()
 return data
def groups(data):
 out={}
 for k,rows in read('positions.json').items():
  g=[]
  for n,fs in rows:
   jar=data.get((k,n,'Lc'))
   plants=[(m,data.get((k,m,'Lf')))for m in fs if data.get((k,m,'Lf'))]
   if not jar or not plants:continue
   g.append((n,jar,plants))
  if g:out[k]=g
 return out
def masks(a,buckets,i):
 if len(a)<4:return []
 sets=[{f[x:x+4]for n,f in plants for x in range(len(f)-3)}for plants in buckets]
 def cover(x):
  pieces={x[k:k+4]for k in range(len(x)-3)}
  return sum(int(not bits.isdisjoint(pieces))<<j for j,bits in enumerate(sets))
 result=[]
 for _,donor in buckets[i]:
  if len(donor)<4:continue
  vals=[cover(a[:y]+donor[x:x+4]+a[y+4:])for x in range(len(donor)-3)for y in range(len(a)-3)]
  assert all(v & (1<<i) for v in vals)
  result.append(vals)
 return result
def reduce(rows,sim=True):
 buckets=[z[2]for z in rows]
 return [{'id':n,'len':len(a),'plants':[[k,len(b)]for k,b in fs],
   'match':[[[lcs(a,b),int(a==b and None not in a)]for _,b in bs] for bs in buckets],
   'injections':masks(a,buckets,i) if sim else []} for i,(n,a,fs)in enumerate(rows)]
def map_expansions(raw,path):
 """Line below baseline = editorial expansion. Strike through baseline body = excluded."""
 import fitz
 doc=fitz.open(path)
 cut=lambda s:re.sub('[^a-zþʒ]','',s.lower())
 bypos={}
 for page in range(47,58):
  p=doc[page];boxes=[g['rect'] for g in p.get_drawings() if g['rect'].height<1.5 and g['rect'].width>=1]
  chars=[z for b in p.get_text("rawdict")['blocks'] for l in b.get('lines',[]) for s in l['spans'] for z in s['chars'] if cut(z['c'])]
  tx=raw.split('\f')[page]
  assert cut(tx)==''.join(cut(z['c'])for z in chars)
  first=len(cut('\f'.join(raw.split('\f')[:page])))
  for x,z in enumerate(chars):
   mid=(z['bbox'][0]+z['bbox'][2])/2;y=z['origin'][1]
   relevant=[r.y0-y for r in boxes if r.x0<=mid<=r.x1]
   if any(-5<d<-1 for d in relevant):bypos[first+x]='strike'
   elif any(.1<d<2.6 for d in relevant):bypos[first+x]='expand'
 return bypos
def english():
 m=read('source_meta.json')
 path=C/'glasgow.pdf';p=C/'glasgow.txt'
 assert digest(p)==m['text_sha256'] and digest(path)==m['file_sha256']
 raw=p.read_text()
 masks=map_expansions(raw,path)
 tokens={};index=0
 title_ids=[]
 for n,line in enumerate(raw.split('\n'),1):
  if 1851<n<2385 and re.match(r'^\s*DIa',line):title_ids.append(n)
  for j,w in enumerate(re.findall('[a-zþʒ]+',line.lower())):
   tags=[masks.get(index+k) for k in range(len(w))];index+=len(w)
   tokens[str(n)+'.'+str(j)]=w,tags
 annotation=[l.split() for l in (B/'source_positions.txt').read_text().splitlines() if l and not l.startswith('#')]
 assert [int(x[0]) for x in annotation]==title_ids and len(title_ids)==21
 flags={}
 def get(loc,block=False):
  ret=[]
  for q in loc.lstrip('+').split(':'):
   w,t= tokens[q]
   flags[q]=[i for i,x in enumerate(t)if x is not None]
   assert 'strike' not in t
   ret.extend(None if block and t[i] else c for i,c in enumerate(w))
  return tuple(ret)
 def compile_case(block=False,gloss=False,allow_extra=True,cat=None):
  result={}
  for i,(a,tag,ex,*material) in enumerate(annotation):
   if cat and tag not in cat:continue
   if gloss and ex=='-':continue
   labels=[(q,get(q,block)) for q in material if allow_extra or not q.startswith('+')]
   jar=get(a+'.0',block)
   assert labels and len(labels)in [5,6]
   if gloss:
    # keep explanatory words separate: no join across spaces
    jar=tuple(t for j,q in enumerate(ex.split(','))for t in ((None,)if j else ())+get(q,block))
   result.setdefault('block'+str(min(4,i//4)+1),[]).append((a,jar,labels))
  return {k:reduce(v,False)for k,v in result.items()}
 return {'tag':{x[0]:x[1]for x in annotation},'all':compile_case(),'only5':compile_case(allow_extra=False),
     'unexpanded':compile_case(block=True),'explicit':compile_case(cat='E'),'other':compile_case(cat='IUM'),
     'explicit_gloss':compile_case(gloss=True,cat='E'),'explicit_noexp':compile_case(block=True,cat='E'),
     'gloss_noexp':compile_case(block=True,gloss=True,cat='E'),
     'expansion_offsets':{q:p for q,p in flags.items() if p}}
def main():
 assert read('transcription_sources.json')==meta
 d={s:read_labels(s)for s in meta}
 def eligible(key):return all(z.get(key) for z in d.values())
 x={s:{k:reduce(rows,s in ['ZL','RF']) for k,rows in groups(z).items()}for s,z in d.items()}
 x.update({s+'-joint':{k:reduce(rows,False)for k,rows in groups({key:w for key,w in z.items()if eligible(key)}).items()}for s,z in d.items()})
 (B/'panel_data.json').write_text(json.dumps(x,separators=(',',':'))+'\n')
 q=english();(B/'reference_data.json').write_text(json.dumps(q,separators=(',',':'))+'\n')
 print('annotated 21, of which explicit:',sum(x=='E' for x in q['tag'].values()),'expanded title/term tokens:',len(q['expansion_offsets']))
 print('all eligible / in 2+ row panels:',{s:[sum(len(r)for r in z.values()),sum(len(r)for r in z.values() if len(r)>1)]for s,z in x.items()})
if __name__=='__main__':main()
