"""IVTFF and real representative corpora, independent counts and generous window controls."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from functools import lru_cache
import os,json,re,hashlib,zipfile,math
import engine as E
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
def dossier(pages,scope):
 if scope=='p1':return {'f103r':{k:pages['f103r'][k]for k in ('f103r.1','f103r.2','f103r.3','f103r.4')}}
 if scope=='f103r':return {'f103r':pages['f103r']}
 assert scope=='any'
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
 for which in ('IT','ZL'):
  text=(root/files[which][0]).read_text(encoding='latin1')
  lines=[x for x in text.splitlines()if x.startswith('<f103r.')]
  assert '<%>'in lines[0]and all('<$>'not in t for t in lines[:3])and '<$>'in lines[3] and '<%>'in lines[4]
 return True

def main():
 assert check()
 controls=[w for _,_,w in words(dossier(sample('IT'),'p1')['f103r']) if clear(w)][:23]
 assert len(controls)==23
 result={'control':E.summary(controls),'control_repair':E.summary(controls,repair=True),'sources':{}}
 for edition in files:
  pages=sample(edition);first=dossier(pages,'p1')['f103r'];it=words(first)
  r=dict(primary_text=first,raw_length=len(it),n_clear=sum(clear(w)for _,_,w in it),
     first23=[w for _,_,w in it[:23]],edition_alphabet=''.join(sorted(set(''.join(w for D in pages.values()for _,_,w in words(D)if clear(w))))))
  for kind,query in [('paper',E.quoted),('positive',controls)]:
   out={}
   for scope in ['p1','f103r','any']:
    docs=dossier(pages,scope)
    out[scope]=dict(split=ranges(query,docs,False),join=ranges(query,docs,True),unspaced_wild=permissive(query,docs))
   r[kind]=out
  # Retrospective diagnostic after first seeing no matches, not a tuned acceptance test.
  r['opening_token_f103r_merged']=permissive(E.quoted[:1],dossier(pages,'f103r'))
  result['sources'][edition]=r
 assert result['sources']['IT']['positive']['p1']['split']['full']==1
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()

