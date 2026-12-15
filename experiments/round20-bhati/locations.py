"""IVTFF and real representative corpora, independent counts and generous window controls."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from functools import lru_cache
import os,json,re,hashlib,zipfile,math
import table as B
root=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
files={
 'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')}
def rawlines(which):
 rel,expected=files[which];raw=(root/rel).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==expected
 d={}
 for row in raw.decode('latin1').splitlines():
  if not (m:=re.match(r'^<(f[^.>]+[.]\d+)(?:[,;][^>]*)?>\s*(.+)$',row)):continue
  locus,body=m.groups(); assert locus not in d
  d[locus]=re.sub(r'<[^>]*>','',body.lower().replace('<->','.').replace('<~>','.'))
 assert len(d)==sum(bool(re.match(r'^<f[^.>]+\.',s))for s in raw.decode('latin1').splitlines())
 return d

def variants(s):
 # Every IVTFF alternative *within one locus*; not guessing lost paragraphs.
 s=re.sub(r'@\d+;','?',s)
 s=re.sub(r"[{}']",'',s)
 fields=re.split(r'\[([^\[\]]*)\]',s)
 sets=[t.split(':')if j%2==1 else [t]for j,t in enumerate(fields)]
 for seq in product(*sets):
  joined=''.join(seq)
  assert re.fullmatch('[a-z?,.]*',joined),joined
  yield joined

def terms(s,join):
 s=s.replace(',',''if join else '.')
 return [w for w in s.split('.')if w]


def clear(w):return w.isalpha()and w.isascii()and w.islower()
def sample(which):
 d=rawlines(which)
 pages=defaultdict(dict)
 for k,v in d.items():pages[k.split('.')[0]][k]=v
 return pages
def words(D,join=False):
 return [(k,i,w)for k,v in D.items()for i,w in enumerate(terms(v,join),1)]
def window_index(query):
 index=defaultdict(list)
 for j,w in enumerate(query):index[w].append(j)
 return index
def ranges(query,docs,join):
 index=window_index(query)
 hits=Counter();first={};bgs=Counter();seen=Counter()
 for p,D in docs.items():
  T=words(D,join);W=[x[2] for x in T]
  for j,w in enumerate(W):
   if w in index:seen[w]+=1
   if w not in index:continue
   for i in index[w]:
    n=1
    while j+n<len(T)and i+n<len(query)and W[j+n]==query[i+n]:n+=1
    if n>=2:bgs[i+1]+=1
    hits[n]+=1
    first.setdefault(n,dict(source=[*T[j]],query_index=i+1,words=W[j:j+n]))
 longest=max(hits,default=0)
 return dict(full=hits[len(query)],longest=longest,first_hit=first.get(longest),overlapping_reference_bigrams_sorted_by_slot=dict(sorted(bgs.items())),n_bigrams=len(bgs),overlapping_reference_tokens=sum(seen[w]>0 for w in query),n_types_present=len(seen))
def masks(query):
 # Shift-And across a lattice of bracket alternatives: k-th bit iff length k+1 is active.
 W=''.join(query);M=defaultdict(int)
 for i,c in enumerate(W):M[c]|=1<<i
 M['?']=(1<<len(W))-1
 return M,1<<(len(W)-1)
def permissive(query,docs):
 M,stop=masks(query);matches=[]
 for face,D in docs.items():
  live=0
  for k,v in D.items():
   union=0;yes=False
   for r in variants(v):
    state=live
    for c in r:
     if c in '.,':continue
     state=((state<<1)|1)&M[c]
     if state&stop:yes=True
    union|=state
   live=union
   if yes:matches.append(k)
 return matches
def check():
 assert not permissive(['abcd'],{'one':{1:'a[b:x].c'},'two':{2:'d'}})
 assert permissive(['abcd'],{'one':{1:'a[x:b].c',2:'?'}})==[2]
 assert not permissive(['abcd'],{'one':{1:'a[b:c].d'}})
 # Brute comparison across all test strings with wildcards and alternate path.
 for n in range(1,6):
  for toks in product('ab',repeat=n):
   q=''.join(toks)
   for d1 in ['[a:b]b','a?','b?a','aba']:
    for d2 in ['[aa:b]','bb','b?','a[aa:b]']:
     pat=''.join('['+x+'?]'for x in q)
     ok=any(re.search(pat,u+v)for u,v in product(variants(d1),variants(d2)))
     assert ok==bool(permissive([q],{'test':{1:d1,2:d2}}))

def multimask(queries,docs):
 # Disjoint Shift-And masks separated by dead bits between patterns;
 # "plain" requires known signs even when a bracket reading suffices.
 M=defaultdict(int);start=end=0;offset=0;stops={}
 for q in sorted(set(queries)):
  start|=1<<offset;assert q
  for c in q:M[c]|=1<<offset;offset+=1
  flag=1<<(offset-1);stops[flag]=q;end|=flag;offset+=1
 anysign=0
 for v in M.values():anysign|=v
 result=defaultdict(lambda:defaultdict(set))
 for face,D in docs.items():
  live=plain=0
  for k,v in D.items():
   union=unit=0
   for r in variants(v):
    state,concrete=live,plain
    for c in r:
     if c in '.,':continue
     state=((state<<1)|start)&(anysign if c=='?'else M[c])
     concrete=((concrete<<1)|start)&M[c]
     hits=state&end
     while hits:
      bit=hits&-hits;hits^=bit;q=stops[bit]
      result[q]['all'].add(k)
      if concrete&bit:result[q]['named'].add(k)
    union|=state;unit|=concrete
   live,plain=union,unit
 return result
def multcheck():
 for x in ['[a:b]b','a?','b?a','aba']:
  for y in ['[aa:b]','bb','b?','a[aa:b]']:
   q=[''.join(p)for n in range(1,6)for p in product('ab',repeat=n)]
   docs={'f':{1:x,2:y},'g':{3:x}}
   R=multimask(q,docs)
   for key in q:
    assert set(permissive([key],docs))==R[key]['all']
    blocked={f:{k:w.replace('?','c')for k,w in r.items()}for f,r in docs.items()}
    assert set(permissive([key],blocked))==R[key]['named']
def probe(queries,docs,which=''):
 R=multimask([x for z in queries.values()for x in z],docs)
 def info(S):return dict(n=len(S),witnesses=sorted(S)[:8])
 out={}
 for tag,s in queries.items():
  face=tag.partition(':')[0]
  D=docs.get(face,{})
  def brief(K):
   hits={(q,k) for q in s if q in R for k in R[q][K]}
   return dict(all=info(hits),same=info({(q,k)for q,k in hits if k.split('.')[0]==face}))
  def exact(join):
   s0=set(s)
   hits={(q,k,i)for d in docs.values() for k,i,q in words(d,join)if q in s0}
   return dict(all=info(hits),same=info({(q,k,i)for q,k,i in hits if k in D}))
  out[tag]=dict(forms=len(s),hard_comma_split=exact(False),hard_comma_fused=exact(True),unspaced_known=brief('named'),unspaced_possible=brief('all'),not_transcribed=not bool(D))
 return out
def phrases():
 return {'f42r:line1':'koiin cho kchy okchol daiin',
 'f49r:upper':'pchoiin shol kchy daiin cthy otedy',
 'f49r:lower':'qokcho ol chey cthol daiin qoky',
 'f99v:1':'qokedy otar ol chedy qokeey dal',
 'f99v:2':'qokain shedy qokedy ol kedy saiin',
 'f99v:3':'qokeedy olar cheedy qokar oteedy',
 'f116v:anchor':'oror sheey'}
def show_phrases(docs):
 out={}
 for tag,phrase in phrases().items():
  q=phrase.split();leaf=tag.partition(':')[0]
  page={leaf:docs.get(leaf,{})}
  scopes={'face':page,'all':docs}
  if leaf=='f42r':scopes['line']={leaf:{leaf+'.1':docs[leaf][leaf+'.1']}}
  z=out[tag]=dict(printed=phrase,not_transcribed=not bool(page[leaf]))
  for scope,D in scopes.items():
   z[scope]=dict(comma_split=ranges(q,D,False),comma_fused=ranges(q,D,True),unspaced_possible=permissive(q,D))
 return out
def main():
 check();multcheck()
 queries={f+':printed':s for f,s in B.native().items()}
 for s in B.scopes:
  for f,ts in B.targets.items():
   for t in ts:queries[f+':'+s+':'+t]=B.inverse(t,s)
 out={}
 for which,(path,h)in files.items():
  docs=sample(which)
  out[which]=dict(path=path,sha256=h,faces=len(docs),loci=sum(len(d)for d in docs.values()),first42=docs['f42r']['f42r.1'],locations=probe(queries,docs),phrases=show_phrases(docs))
 print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
