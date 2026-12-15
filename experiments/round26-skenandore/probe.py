"""Skenandore's dated named anchors; roles only, not translation."""
from pathlib import Path
import hashlib,re,json,os,sys,itertools,collections,random
H=Path(__file__).resolve().parent
R=Path(os.environ.get('VM_ROOT',H.parent))
D=Path(os.environ.get('VM_SKEN',H.parent/'skraw'))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
iv.files['RFred']=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')
for row in (H/'LOCK').read_text().splitlines():
 h,f=row.split()
 assert hashlib.sha256((H/f).read_bytes()).hexdigest()==h
descs={}
for n,v in json.loads((H/'source.json').read_text()).items():
 j=json.loads((D/('dc'+n+'.json')).read_text())['data']
 assert j['id']=='10.5281/zenodo.'+n
 descs[n]=a=[w['description']for w in j['attributes']['descriptions']]
 assert hashlib.sha256('\n'.join(a).encode()).hexdigest()==v['abstract_sha256']
assert 'folios 1r–3r'in descs['17031981'][0]
assert 'folio 31r'in ' '.join(descs['17497643'])
L=[s.strip()for s in descs['17034071'][0].splitlines()if s.strip()]
def key(*ids):
 out=set()
 for n in ids:
  if n<43:t=L[n].split(':',1)[1].strip().replace(' / ','/').split()[0].rstrip('/')
  else:t=L[n].split('(')[1].rstrip(')')
  for x in t.split('/'):
   if x=='variants':continue
   assert re.fullmatch('[a-z]+',x),x
   out.add(x)
 return sorted(out)
F=dict(T=key(28),P=key(4,6,7,8,10,11,12,13,14),R=key(28,29,30,31,33),A=key(35,36,37,38,39,40),M=key(*range(43,55),56,57))
assert list(map(len,F.values()))==[1,10,6,5,14] and F['T']==['qokedy']
relaxed={'T':[],'P':['otai'],'R':['ot'],'A':['ot'],'M':['ot','ok']}
G={k:v+relaxed[k]for k,v in F.items()}
paths=('TPRAM','PRAM','TPRA','T')
def compat(w,s):return len(w)==len(s)and all(x==y or x=='?'for x,y in zip(w,s))
def wordmatch(x,g,wide=False):
 return x in F[g]or(wide and any(x.startswith(a)for a in relaxed[g]))
def wm(seq,path,wide=False):
 out=[]
 for j,(k,i,w)in enumerate(seq):
  if wordmatch(w,path[len(out)],wide):
   out.append([j+1,k,i,w])
   if len(out)==len(path):return out
 return out
def joined(s,g,may=False):
 rg=re.compile('(?=('+'|'.join(''.join('['+c+'?]'for c in x)if may else x for x in sorted(g,key=lambda t:(len(t),t)))+'))')
 # At each start shortest viable is sufficient. Pick first ending interval.
 return sorted((m.end(1),m.start(1),m[1])for m in rg.finditer(s))
def interval(hits,path):
 a=[];end=0
 for role in path:
  nxt=next((q for q in hits[role]if q[1]>=end),None)
  if not nxt:break
  end=nxt[0];a.append(nxt)
 return a
def ws(data,wide):
 summary={'slots':len(data),'clear':sum(iv.clear(w)for k,i,w in data)}
 summary['support']={g:sum(wordmatch(x,g,wide)for k,i,x in data)for g in F}
 summary['path_prefix_lengths']={p:len(wm(data,p,wide))for p in paths}
 summary['first_T']=[[k,i]for k,i,w in data if wordmatch(w,'T')]
 summary['first_path']=wm(data,paths[0],wide)
 if summary['path_prefix_lengths']['TPRAM']==5:
  rng=random.Random(141102);A=list(data);count=0
  for _ in range(999):
   rng.shuffle(A);count+=len(wm(A,'TPRAM',wide))==5
  summary['permuted_complete_of_999']=count
 return summary
def flexible(texts,keys,may):
 n=0;maxw=collections.Counter();unknown=0;bests={p:[]for p in paths}
 for t in texts:
  unknown=max(unknown,t.count('?'))
  hits={role:joined(t,v,may)for role,v in keys.items()}
  for g in hits:maxw[g]=max(maxw[g],len(hits[g]))
  for p in paths:
   cand=interval(hits,p)
   if len(cand)>len(bests[p]):bests[p]=cand
  n+=1
 return dict(variants=n,max_unknown=unknown,max_support_by_role=maxw,path_prefix_lengths={p:len(z)for p,z in bests.items()},
             witness=bests['TPRAM'],unrestricted_unknown_TRIVIALLY_admits_any_sequence=unknown>0)
def observe(fragment):
 seq=iv.words(fragment,False);seqj=iv.words(fragment,True)
 joined_sources=sorted(set(v.replace('.','').replace(',','')for v in iv.variants('.'.join(fragment.values()))))
 return dict(per_word=ws(seq,False),per_word_join_comma=ws(seqj,False),per_word_wide=ws(seq,True),
       through_all_breaks=flexible(joined_sources,F,False),any_one_letter=flexible(joined_sources,F,True),any_one_letter_wide=flexible(joined_sources,G,True))
def controls(seq):
 # Distinct representatives selected by source row number, all from 17034071.
 # P is leaf, R taken from the first unambiguous non-T after the measure line.
 ks=[key(n)[0]for n in (28,6,30,36,43)]
 assert len(set(ks))==5
 W=['?'if any(wordmatch(w,g,True)for g in F)else w for k,i,w in seq]
 idx=[len(W)*j//6 for j in range(1,6)]
 assert len(set(idx))==5
 scored=[]
 for walk in itertools.permutations(ks):
  z=W[:]
  for j,v in zip(idx,walk):z[j]=v
  found=wm([(0,j,t)for j,t in enumerate(z)],'TPRAM')
  exact=any(all(z[k]in F[g]for k,g in zip(sub,'TPRAM'))for sub in itertools.combinations([j for j,w in enumerate(z)if any(w in v for v in F.values())],5))
  assert exact==(len(found)==5)
  scored.append(exact)
 assert scored[0]and not scored[-1]and sum(scored)==1
 # Exhaustively check earliest-ending interval logic on short strings and one-sign uncertainty.
 toy={'a':['aa','ab','bba'],'b':['ba','bb']}
 nt=0
 for n in range(7):
  for chars in itertools.product('ab?',repeat=n):
   t=''.join(chars)
   def brute(s,r):return not r or any(brute(s[i+len(u):],r[1:]) for u in toy[r[0]]for i in range(len(s)-len(u)+1)if compat(s[i:i+len(u)],u))
   h={k:joined(t,v,True)for k,v in toy.items()}
   for p in ('aa','ab','ba','aba'):
    assert (len(interval(h,p))==len(p))==brute(t,p)
    nt+=1
 for ko,cond in [(ks,True),(ks[::-1],False)]:
  hd={k:joined(''.join(ko),v)for k,v in F.items()};assert (len(interval(hd,'TPRAM'))==5)==cond
 return dict(positions_1_based=[x+1 for x in idx],positive=scored[0],reverse=scored[-1],all_orders_passing=sum(scored),all_orders=len(scored),exhaustive_toys=nt)
def main(ed):
 d=iv.sample(ed);pages='f31r f1r f1v f2r f2v f3r'.split()
 bundles={k:[k]for k in pages}
 bundles.update({str(i):[f'f{i}r',f'f{i}v']for i in (31,1,2,3)})
 bundles['f1r_to_f3r']=pages[1:]
 return {'input':iv.files[ed],'control':controls(iv.words(d['f31r'])),'bundles':{name:observe({k:v for f in fs for k,v in d[f].items()})for name,fs in bundles.items()}}
if __name__=='__main__':print(json.dumps({ed:main(ed)for ed in iv.files},indent=1))
