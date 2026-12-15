"""Underdocumented Child/Bernholz key: freeze training-alignment and spelling diagnostics."""
from collections import Counter,defaultdict
from pathlib import Path
import re,json,hashlib,os,unicodedata
from itertools import combinations
S=json.loads(Path('sources.json').read_text())
ZL=Path(os.environ.get('ZL','../ZL3b-n.txt'))
IT=Path(os.environ.get('IT','../calendar/IT2a-n.txt'))
train={6:{2:'teiṇ',3:'ŕtar',5:'θah',6:'ŕθã'},7:{5:'ŕoh',6:'teṇ',7:'ŕoteiṇ'}}
t76=['gotar','ŕiðã','ŕiðã','hŕiðã','gohĺiðã','oθiðã','h']
t80=['goteiṇ','oh','oteiṇ']
assert all(unicodedata.normalize('NFC',k)==k for k in [*train[6].values(),*train[7].values(),*t76,*t80])
# Longest bench units only, no ad hoc final letters or vowels.
bench=re.compile('c[tkpf]h|[cs]h|[a-z]')
valid=re.compile('[a-z]+')
line=re.compile(r'^<(f76r|f80v|f106v)\.(\d+),(.P.)>[ \t]*(.*?)\s*$')
def read(p,edition):
 data=p.read_bytes()
 assert hashlib.sha256(data).hexdigest()==S['transcriptions'][edition]['sha256']
 d=defaultdict(list)
 for a in data.decode('latin-1').splitlines():
  m=line.fullmatch(a)
  if m:d[m[1]].append((int(m[2]),m[3],m[4]))
 assert {k:len(v)for k,v in d.items()}=={'f76r':47,'f80v':44,'f106v':47},edition
 for k,v in S['images'].items():
  assert all(d[k][r['physical_line']-1][0]==r['locus']for r in v['rows']),edition
 return d
def cells(txt,comma=False):
 # Ordinary markup (not alternative glyphs) absent from word spelling.
 txt=re.sub(r'<![^>]*>|<%>|<\$>','',txt)
 txt=txt.replace('<->','.#.')
 return re.split(r'[.,]'if comma else r'[.]',txt)
def units(w,g):
 if valid.fullmatch(w) is None:return None
 return bench.findall(w) if g else list(w)
def fit(ds,comma,g):
 evidence={};out={};kv=defaultdict(set)
 for row,slotdata in train.items():
  i,_,line=ds['f106v'][row-1];z=cells(line,comma)
  for n,al in slotdata.items():
   w=z[n-1];u=units(w,g);tag=f'{i}.{n}'
   accepted=u is not None and len(u)==len(al)
   evidence[tag]=dict(raw=w,units=u,expected=al,admitted=accepted)
   if accepted:
    for a,b in zip(u,al):kv[a].add(b)
 only={k:next(iter(v))for k,v in kv.items()if len(v)==1}
 for k,v in evidence.items():
  v['internal_compatible']=v['admitted'] and all(only.get(x)==y for x,y in zip(v['units'],v['expected']))
 return dict(training=evidence,partial=only,conflicts={k:sorted(v)for k,v in kv.items()if len(v)>1})
def read_words(w,known):
 if w is None:return None
 return ''.join(known.get(x,'?') for x in w)
def scan76(a):
 if len(a)!=3 or any(w is None for w in a):return None
 b,c,d=a
 return [b==c,len(d)==len(c)+1 and d[1:]==c]
def scan80(a):
 if len(a)!=3 or any(w is None for w in a):return None
 b,c,d=a
 return len(b)==len(d)+1 and b[1:]==d
def diagnostics(ds,comma,g,known):
 def get(line):return [units(w,g)for w in cells(line,comma)]
 body76=ds['f76r'][13]
 body80=ds['f80v'][19]
 raw76=cells(body76[2],comma)
 b76=get(body76[2]); b80=get(body80[2])
 a76=b76[6:13]
 full76=[read_words(w,known) for w in a76]
 a80=[(i+1,scan80(b80[i:i+3]),[read_words(w,known) for w in b80[i:i+3]]) for i in range(len(b80)-2)]
 cum76=Counter()
 for k,_,tx in ds['f76r']:
  b=get(tx)
  for i in range(len(b)-2):
   if k==body76[0] and i==7:continue
   q=scan76(b[i:i+3])
   if q is None:continue
   cum76['N']+=1;cum76['equal']+=q[0];cum76['prefix']+=q[1];cum76['both']+=all(q)
 cum80=Counter()
 for k,_,tx in ds['f80v']:
  if k==body80[0]:continue
  b=get(tx)
  for i in range(len(b)-2):
   q=scan80(b[i:i+3])
   if q is None:continue
   cum80['N']+=1;cum80['prefix']+=q
 sta80=[]
 for i,q,r in a80:
  if q or r==t80:sta80.append(dict(offset=i,shape=q,partial=r,token_excerpt=cells(body80[2],comma)[i-1:i+2]))
 return dict(f76r=dict(locus=body76[0],row_slots=len(raw76),slots=list(range(7,14)),raw_short=raw76[6:13],
       expected=t76,pattern=scan76(b76[7:10]),partial=full76,exact=full76==t76,
       word_hits=sum(x==y for x,y in zip(full76,t76)),controls=dict(cum76)),
  f80v=dict(locus=body80[0],row_slots=len(b80),total_windows=len(a80),eligible_windows=sum(q is not None for _,q,_ in a80),
       expected=t80,shape_hits=sum(q is True for _,q,_ in a80),exact_hits=sum(r==t80 for _,_,r in a80),excerpt=sta80,controls=dict(cum80)))
def run():
 final={}
 for edition,p in [('ZL',ZL),('IT',IT)]:
  d=read(p,edition)
  for comma in (False,True):
   for g in (False,True):
    key=f'{edition}_{"comma"if comma else"strict"}_{"bench"if g else"unit"}'
    f=fit(d,comma,g)
    final[key]={'fit':f,'held':diagnostics(d,comma,g,f['partial'])}
 return final
def ui(x):
 b=x['held'];p=b['f76r'];q=b['f80v'];f=x['fit']
 return {k:v for k,v in {'training':sum(y['admitted']for y in f['training'].values()), 'rules':len(f['partial']),
 'conflicts':f['conflicts'], 'f76r_shape':p['pattern'],'f76r_exact':p['word_hits'],'f80v_shape':q['shape_hits'],'f80v_exact':q['exact_hits']}.items()}
def check_save(p,x):
 q=Path(p);s=json.dumps(x,indent=1,sort_keys=True,ensure_ascii=False)+'\n'
 if q.exists():assert q.read_text()==s,p
 else:q.write_text(s)
if __name__=='__main__':
 d=run();check_save('audit.json',d)
 for k,x in d.items():print(k,ui(x))

