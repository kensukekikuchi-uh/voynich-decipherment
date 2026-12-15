"""Literal training excerpts and stated prediction tested independently of meanings."""
import collections,itertools,sys,os,re,json
from pathlib import Path
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
from forward import source
w='qotedy'
verify=['f89v1','f89v2','f89r1','f89r2']
pairs={'f16v':[['chedy','okain','shedy','olor']],
       'f99r':[['chedy','ol','shey'],['okar','am'],['daiin','shedy','olor']]}
markers=['daiin','chedy','qokedy','shedy']
def distance(a,b):
 v=list(range(len(b)+1))
 for i,c in enumerate(a):
  t=[i+1]
  for j,x in enumerate(b):
   t.append(min(v[j]+int(c!=x and x!='?'),v[j+1]+1,t[-1]+1))
  v=t
 return v[-1]
def grid(globs,steps):
 # Does some choice of locus transcription have complete runs in order?
 # A token or glyph can be used at most once. Empty spans allowed around runs.
 assert all(globs)
 active={(0,0)}
 for coord,opts in steps:
  future=set()
  for option in opts:
   states=set(active)
   for c in option:
    nxt=set()
    for j,i in states:
     a=globs[j]
     if i==0:nxt.add((j,0))
     if c==a[i] or c=='?':
      if i+1<len(a):nxt.add((j,i+1))
      elif j+1<len(globs):nxt.add((j+1,0))
      else:return coord
    states=nxt
   future.update(states)
  active=future
 return None
def exact(q,D,join):
 # Unknown marks are never wildcards for exact tokens.
 return grid(q,[(k,[[u if u!='?' else '_' for u in iv.terms(v,join)]])for k,v in D.items()])
def loose(q,D):
 runs=[''.join(p)for p in q]
 return grid(runs,[(k,[r.replace(',','').replace('.','')for r in iv.variants(v)])for k,v in D.items()])
def compare(q,D):
 return dict(split=exact(q,D,False),fused=exact(q,D,True),loose=loose(q,D))
def case(q,D):
 singles=[[u]for s in q for u in s]
 return {'as_written':compare(q,D),'permit_gaps_between_all':compare(singles,D),
   'runs':{' '.join(s):compare([s],D)for s in q},
   'first_occurrence':{u[0]:compare([u],D)for u in singles}}
def test():
 assert grid(['ab','cd'],[(1,['xaby']),(2,['cd'])])==2
 assert not grid(['ab','cd'],[(1,['a','ab','abc']),(2,['b','cmd'])])
 assert not grid(['ab','bc'],[(1,['xabc'])])
 assert loose(pairs['f99r'],{'x':'chedyol.shey.aaaa.okar.am','y':'ed.daiin.shedy.ol?r'})=='y'
 for width in range(1,4):
  for p in itertools.product('ab',repeat=width):
   for q in itertools.product('ab',repeat=width):
    for s in [{'r':'?b[a:ab]','t':'[b:a]a'},{'r':'b[a:b]','t':'[aa:bb]'}]:
     reg='.*'.join(''.join('['+k+'?]'for k in a)for a in (p,q))
     brute=any(re.search(reg,''.join(x))for x in itertools.product(*[iv.variants(v)for v in s.values()]))
     assert brute==bool(loose([p,q],s))
def series(ed):
 docs=iv.sample(ed);M,pp,U,T=source()
 loc={}
 for line in (R/iv.files[ed][0]).read_text('latin1').splitlines():
  if r:=re.match(r'^<(f[^>.,]+\.\d+),.(\w+)',line):loc[r[1]]=r[2]
 assert len(loc)==sum(map(len,docs.values()))
 out={'file':iv.files[ed],'extended_marker':{f:dict(collections.Counter(loc[k]for k in docs[f]))for f in verify+['f16v','f99r','f80v','f69v']}}
 out['evidence']={f:case(q,docs[f])for f,q in pairs.items()}
 out['index']={u:compare([[u]],docs['f80v'])for u in markers}
 out['positive_label']={k:docs['f89v1'][k]for k in docs['f89v1']if loc[k].startswith('L')}
 out['prediction']={}
 for f in verify:
  d=docs[f];t=out['prediction'][f]={'qotedy':compare([[w]],d)}
  alternatives=set()
  for k,v in d.items():
   for b in iv.variants(v):
    for j in (True,False):
     for word in iv.terms(b,j):alternatives.add((distance(w,word),k,loc[k],word))
  for title,c in [('all',list(alternatives)),('labels',[q for q in alternatives if q[2].startswith('L')])]:
   if c:t[title]=sorted(q for q in c if q[0]==min(a[0]for a in c))
  for j in (True,False):
   z=iv.words(d,j)
   t['fused'if j else'split']={'num_raw':len(z),'num_named':sum(iv.clear(v) for _,_,v in z),
       'labels':sum(loc[k].startswith('L')for k,i,v in z),'exact_positions':[(k,i)for k,i,v in z if v==w]}
  t['sheet_alias_lax']=iv.permissive([w],{f:d})
  assert bool(t['sheet_alias_lax'])==bool(t['qotedy']['loose'])
 out['all']={}
 for j in (True,False):
  terms=[(k,i,v)for D in docs.values()for k,i,v in iv.words(D,j)if iv.clear(v)]
  freq=collections.Counter(p for k,i,v in terms for p in pp if v.startswith(p))
  pos=[(k,i)for k,i,v in terms if v==w]
  lbl=[(k,i)for k,i in pos if loc[k].startswith('L')]
  out['all']['fused'if j else'split']=dict(masks=freq,clean=len(terms),prefix_count=sum(freq.values()),
      all_count=len(pos),label_count=len(lbl),labels=lbl,first=pos[0]if pos else None)
 out['controls']={'f89v1_target_first_label':compare([['okoraldy']],docs['f89v1']),
                   'f89v1_first_body_word':compare([['koldal']],docs['f89v1'])}
 out['independent_facet']=sorted(k for k in iv.permissive([w],{f:d for f,d in docs.items()if f.startswith('f89')}))
 return out
if __name__=='__main__':
 test()
 print(json.dumps({ed:series(ed) for ed in iv.files},indent=1,ensure_ascii=False))
