from alignment_input import *
from functools import lru_cache
from itertools import product
AA=list(alphabets())
@lru_cache(None)
def readings(w,mode):
 if mode!=16:
  u=scan(w,AA[mode])
  return frozenset([]if u is None else [u])
 if not re.fullmatch('[a-z]+',w):return frozenset()
 # Independent local choice allowed; envelope includes all 16 fixed conventions.
 out=[set()for j in range(len(w)+1)];out[0].add(())
 for j in range(len(w)):
  for s,i in set((v,i+1)for a in AA for i,v in enumerate(a)):
   if w.startswith(s,j):out[j+len(s)].update(wq+(i,)for wq in out[j])
 return frozenset(out[-1])
def cuts(a):
 v=[()]
 for z in a:
  if not z:v.append(())
  else:v[-1]+=(z,)
 return tuple(v)
def getq(f,rev):
 if f=='pilot':return [cuts(x[::-1]if rev else x)for x in K['demo']]
 return [cuts(ids(normalize(s)[::-1]if rev else normalize(s),'R49'))for s in field(side[f][0])]
def frames(Q,k):
 return [(row+1,j+1,tuple(v[j:j+k]))for row,v in enumerate(Q)for j in range(len(v)+1-k)]
def matches(A,B):return len(A)==len(B)and all(x in v for x,v in zip(A,B))
def summary(f,ed,split,rev,mode,p0=False):
 pilot=f=='pilot'
 Q=getq(f,rev);rows={n:tuple(readings(w,mode)for w in native_groups(t,split))for n,k,t in page('f56v'if pilot else 'f58'+f,ed)if not p0 or k=='P0'}
 if pilot:L={1:7,2:8}
 else:
  G=locs[f][ed+('split'if split else 'join')]['P0'if p0 else 'reverse']['ranked'][0]['exemplar_omitted']
  L=dict(enumerate([n for n in rows if n not in G],1))
  assert len(L)==len(Q)
 found=[[i,n]for i,z in enumerate(Q,1)for n,t in rows.items() if matches(z,t)]
 out=dict(same_physical=[k for i,k in found if k==(i+6 if pilot else i)],aligned=[k for i,k in found if k==L[i]],anywhere=found,eligible_native=sum(all(row)for row in rows.values()),n_native=len(rows),n_printed=len(Q))
 tallies={}
 for k in (1,2):
  hit=frames(Q,k)
  # Index actual reported sequences; native segments may have multiple encodings.
  candidates=defaultdict(set)
  for h,row in rows.items():
   for j in range(len(row)+1-k):
    for seq in product(*row[j:j+k]):candidates[seq].add((h,j+1))
  tt={'total':len(hit),'same_ordinal_and_line':0,'elsewhere_same_line':0,'same_inferred_ordinal':0,'inferred_line':0,'anywhere':0}
  for r,j,w in hit:
   a=candidates.get(w,());n=r+6 if pilot else r
   tt['same_ordinal_and_line']+=int((n,j)in a)
   tt['elsewhere_same_line']+=int(any(t==n for t,y in a))
   tt['same_inferred_ordinal']+=int((L[r],j) in a)
   tt['inferred_line']+=int(any(t==L[r] for t,y in a))
   tt['anywhere']+=int(bool(a))
  tallies[str(k)]=tt
 out['windows']=tallies
 return out
def pilot():
 d={'editions':{},'rendered_lengths':list(map(len,K['demo']))}
 for ed in editions:
  q={}
  for n,t in [(n,s)for n,k,s in page('f56v',ed)if n in (7,8)]:
   obs=native_groups(t);seq=[scan(w,K['EVA'])for w in obs];target=getq('pilot',False)[n-7]
   q[n]={'printed':target,'input':obs,'ids':seq,'at_same_position':[i+1 for i,(a,b)in enumerate(zip(target,seq))if a==b]}
   if n==8:
    assert seq[3]+seq[4]!=target[-1]
    ua=list(seq[3]+seq[4]);ix=[i for i,(x,y)in enumerate(zip(ua,target[-1]))if x!=y];assert ix==[5]
    ua[5]=11;assert tuple(ua)==target[-1]
    assert seq[3][0]==11 and seq[4][0]==7 and target[-1][0]==target[-1][5]==11
    q[n]['no_injective_relabelling_under_merged_kol']=True
  d['editions'][ed]=q
 return d
def missing():
 # Application only, no omitted position is considered a verified reading.
 out={}
 for f in 'rv':
  for ed in editions:
   G=locs[f][ed+'split']['reverse']['ranked'][0]['exemplar_omitted']
   for n,k,s in page('f58'+f,ed):
    if n not in G:continue
    w=native_groups(s);Q=[scan(v,K['EVA'])for v in w]
    marker={'n':len(w),'unavailable':[i+1 for i,q in enumerate(Q) if q is None],'source_hash':sha(s.encode())}
    for v in V:
     predicted=' '.join(render(x,v)if x else '?'for x in Q)
     marker[v]={'manuscript_order':sha(predicted.encode()),'logical_order':sha(predicted[::-1].encode())}
    out[ed+'-f58'+f+'.'+str(n)]=marker
 return out
def main():
 global locs
 locs=json.loads(Path('locations.json').read_text())
 out={}
 for f,ed,split,rev in product(('pilot','r','v'),editions,(True,False),(False,True)):
  name='-'.join([f,ed,'S'if split else 'J','rev' if rev else 'raw'])
  scopes=[summary(f,ed,split,rev,m) for m in range(17)]
  base,should=scopes[0],scopes[-1]
  assert all(set(z['aligned'])<=set(should['aligned']) and z['windows']['1']['anywhere']<=should['windows']['1']['anywhere'] for z in scopes)
  out[name]={'main':base,'flexible':should,'P0':summary(f,ed,split,rev,0,True),'fixed_variants':[{'index':i,'lines':s['aligned'],'any_rows':s['anywhere'],'single':s['windows']['1']['anywhere'],'pairs':s['windows']['2']['anywhere']}for i,s in enumerate(scopes[:-1])]}
  if split and (rev if f!='pilot'else not rev):
   print(name,base['aligned'],should['aligned'],base['windows']['2'],flush=True)
 save('native.json',out);save('pilot.json',pilot());save('application.json',missing())
if __name__=='__main__':main()
