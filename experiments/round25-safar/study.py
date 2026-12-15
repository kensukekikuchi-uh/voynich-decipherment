"""Experimental observations. No external/imported repository code is run."""
import os,sys,re,json,collections,hashlib
from pathlib import Path
from decoder import *
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
iv.files['RFred']=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')
panels={'botany':['f50r','f53r','f2v','f3v'],'pharm':['f104v','f103r','f112v'],'bath':['f78v','f80r','f81r','f83v'],'cosmo':['f68r2','f72v3']}
claim={'botany':[406,184,87.00,88.00],'pharm':[568,231,90.45,92.71],'bath':[1401,412,94.12,95.79],'cosmo':[312,115,96.34,97.06]}
hold=[f'f{n}{s}'for n in range(103,117)if n not in (103,104,109,110,112)for s in 'rv'if(n,s)!=(116,'v')]
assert len(hold)==17
def report(w):
 (a,b,c),color,kind,exact=read(w)
 return {'input':w,'fields':[a,b,c],'color':color,'kind':kind,'exact_eligible':exact,'rejoined':a+b+c,'roundtrip':a+b+c==w}
def published():
 exp=examples()
 A=raw('README.md','62b30c0aa1d15c9159f4a63586855c9e927d71495601d527f3ecd3ceb09637f9')
 for (name,ps),row in zip(panels.items(),A.splitlines()[27:31]):
  assert ps==re.findall(r'\x60(f\d+[rv]\d?)\x60',row)
 d={w:{'claimed':[a,b,c],**report(w),'exact_claim':(a,b,c)==read(w)[0]}for w,a,b,c in exp}
 return {'targets':d,'alternative':report('pchdaiin'),'prefixes':prefix,'stems':stem,'locks':locks,'positive':test(),'reported':claim,'pages':panels,'held':hold}
def totals(rows):
 N=len(rows);cs=collections.Counter(read(w)[1]for p,i,w in rows)
 return dict(n=N,types=len({w for p,i,w in rows}),class_counts=dict(cs),rate=round(100*(cs['G']+cs['Y'])/N,4)if N else None)
def detail(rows):
 out=totals(rows)
 kinds=collections.Counter();order=collections.Counter();first={}
 forms=collections.defaultdict(set)
 for k,i,w in rows:
  (p,t,s),c,a,ex=read(w);forms[p,t,s].add(w)
  if c!='G':continue
  kinds[a]+=1
  if a not in first:first[a]=(k,i,report(w))
  if ex:order['some_possible']+=1
  if p and t and p+t+s==w:
   order['reported_fields_ordered']+=1
   if s:order['reported_ordered_nonempty_residue']+=1
  if p and t and p+t+s!=w:order['misplaced_fields']+=1
  if not t:order['no_reported_stem']+=1
  if p and t and not s:order['no_residue']+=1
 assert sum(kinds.values())==out['class_counts'].get('G',0)
 collisions=[(sig,sorted(group))for sig,group in sorted(forms.items())if len(group)>1]
 return {**out,'green_kinds':dict(kinds),'green_detail':dict(order),'first':first,'field_collisions':collisions}
def selected(data,subset):
 return [row for p in subset for row in data[p]]
def series(ed):
 docs=iv.sample(ed);rawlines={};body=set();starts=set()
 for s in (R/iv.files[ed][0]).read_text('latin1').splitlines():
  m=re.match(r'^<(f[^,.>]+[.]\d+),.(\w+)[^>]*>',s)
  if not m:continue
  k=m[1];rawlines[k]=s
  if m[2]=='P0':
   body.add(k)
   if '<%>'in s:starts.add(k)
 assert len(rawlines)==sum(map(len,docs.values()))
 assert all(p in docs for p in hold)
 out={'input':iv.files[ed],'header_raw':docs['f104v']['f104v.1'],'start_count':len(starts)}
 targets=[w for w,*_ in examples()]
 for mode in ('as_code','clean_split','clean_join'):
  if mode=='as_code':
   data={p:[(k,j,w)for k in D for j,w in enumerate(sanitize(rawlines[k]),1)]for p,D in docs.items()}
  else:
   data={p:[(k,j,w)for k,j,w in iv.words(D,mode=='clean_join')if iv.clear(w)]for p,D in docs.items()}
  S=out[mode]={}
  for name,subset in panels.items():
   b=selected(data,subset);obs=totals(b);N,V,lo,hi=claim[name]
   Rsub=[totals(data[p])for p in subset]
   S[name]={**obs,'N_V_match':obs['n']==N and obs['types']==V,'in_reported_range':lo<=obs['rate']<=hi,'by_face':dict(zip(subset,Rsub))}
  S['positions']={}
  for w in targets:
   hits=[(k,j)for d in data.values()for k,j,v in d if w==v]
   S['positions'][w]=dict(count=len(hits),first=hits[:3],held_count=sum(k.split('.')[0]in hold for k,j in hits),
       in_panel={group:[(k,j)for k,j in hits if k.split('.')[0]in subset]for group,subset in panels.items()})
  L=[r for r in selected(data,hold)if r[0]in body]
  S['all']=detail(L)
  S['pch']=detail([r for r in L if r[2].startswith('pch')])
  if starts:
   J=[r for r in L if r[0]in starts and r[1]==1]
   S['initial_possible']=sum(k.split('.')[0]in hold for k in starts)
   S['initial']=detail(J)
   S['initial_pch']=detail([r for r in J if r[2].startswith('pch')])
  S['per_face']={p:{name:totals([r for r in data[p]if r[0]in body and flag(r)]) for name,flag in [('body',lambda r:True),('pch',lambda r:r[2].startswith('pch'))]}for p in hold}
 return out
if __name__=='__main__':print(json.dumps({'public':published(),'results':{ed:series(ed)for ed in iv.files}},indent=1,ensure_ascii=False))
