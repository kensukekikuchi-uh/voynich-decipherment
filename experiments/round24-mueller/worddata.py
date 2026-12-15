"""Pinned data for a deliberately conditional Italian-letter test."""
import re, json, os, sys, hashlib, collections
from pathlib import Path
from core import *
ROOT=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(ROOT/'round20-bhati'))
import locations as iv
T=('DICEBA','ACETO','LATO','ALITO','GAMBE','EBOLI')
Q=[f'f{i}{s}' for i in range(75,85)for s in 'rv']
def sha(x):return hashlib.sha256(x).hexdigest()
def source():
 p=Path(os.environ.get('VM_MULLER','../mraw/20184155.json'))
 k=json.loads(p.read_bytes())['data']['attributes']
 assert k['doi']=='10.5281/zenodo.20184155' and k['version']=='1.0' and k['dates'][0]['date']=='2026-05-14'
 d=k['descriptions'][0]['description']
 assert sha(d.encode())=='d0fd13b21dd36a699ba826e7c74bd9cb07a910e63e17efb925380a44b4f7dda1'
 assert 'qokedy' in d and '104r' in d and '78r' in d and all(t in d for t in T)
 return {'doi':k['doi'],'description_hash':sha(d.encode()),'date':k['dates'][0]['date'],'version':k['version']}
def units(s,coalesce):
 return s.replace('ch','C').replace('sh','S') if coalesce else s
def all_words(ed,mode,coalesce):
 pages=iv.sample(ed);assert all(f in pages for f in Q)
 groups={'f104r':[],'f78r':[],'bath':[],'all':[]}
 for p,D in pages.items():
  for k,v in D.items():
   if mode=='envelope':
    vv=sorted(set(iv.variants(v)));masks=(True,False)
   else:
    vv=[v];masks=(mode=='join',)
   for x in vv:
    for j in masks:
     for i,w in enumerate(iv.terms(x,j),1):
      if mode!='envelope'and not iv.clear(w):continue
      z=units(w,coalesce)
      rec=(k,i,z)
      groups['all'].append(rec)
      if p in ('f104r','f78r'):groups[p].append(rec)
      if p in Q:groups['bath'].append(rec)
 return groups
def bags(group,n,word=None,loose=False):
 m=defaultdict(set)
 for k,i,z in group:
  if word is not None and word!=z:continue
  if len(z)!=n or not unique(z.replace('?','')):continue
  m[sig(z)].add((k,i,z))
 return {s:sorted(L)for s,L in sorted(m.items())}
def criteria(groups,f):
 where=('all','f104r',f,f,f,'all')
 return [(t,bags(groups[z],len(t),'qokedy'if j==0 else None))for j,(t,z)in enumerate(zip(T,where))]
def repeat(L):
 return L[:-1]+[(L[-1][0],{s:y for s,y in L[-1][1].items()if len(y)>=2})]
def rank(x):
 hist=Counter(v for k,j,v in x)
 q=hist['qokedy']
 return {'top':hist.most_common(5),'q_count':q,'q_rank':1+sum(n>q for n in hist.values()),'N':len(x)}
def metadata(groups):
 return {f:{'runs':len(d),'unresolved':sum('?'in w for k,i,w in d),
    'lengths':{n:dict(rows=sum(len(w)==n for k,i,w in d),bags=len(bags(d,n)),distinct_rows=sum(map(len,bags(d,n).values())))for n in [4,5]}}for f,d in groups.items()}
def chain(L,full=True):
 X=repeat(L)
 R={}
 for stop in ([2,3,4,5,6]if full else [5,6]):
  Y=X[:stop];R['+'.join(t for t,_ in Y)]=counts(Y)
 return R
def go():
 print(source(),flush=True)
 for ed in iv.files:
  for coalesce in (False,True):
   G=all_words(ed,'split',coalesce)
   for f in ('f78r','bath'):
    L=criteria(G,f)
    print(ed,coalesce,f,[v['tuples']for v in chain(L).values()],flush=True)
if __name__=='__main__':go()
