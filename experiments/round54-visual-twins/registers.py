"""Recover 115's row windows. Keep 169 vocabulary, NOT Attack 115 lexicon/stemming."""
from common import *
from primary import diagnostic
from assignment import ifloor,fmt
def masks():
 out={}
 for r in B['registers']:
  ph=r['folio']
  name=r['register_id']
  assert name==ph+'.Reg'+str(r['reg_num']) and meta[ph]['I']=='P'
  lo,hi=map(int,re.fullmatch(r'L(\d+)-L(\d+)',r['line_span']).groups())
  t=set(range(lo,hi+1))
  assert all('P'in rows[ph][i][0] for i in t)
  for key in ('paired_lf_plant_labels','paired_lc_jar_labels'):
   for u in r[key]:
    f,i,kind=re.fullmatch(r'(f[0-9rv]+)\.(\d+),([@+]L[fc])',u['loc']).groups()
    assert f==ph and kind==rows[ph][int(i)][0]
    t.add(int(i))
  out[name]=(ph,tuple(sorted(t)))
 assert len(out)==44
 assert sum(len(ix)for f,ix in out.values())==len({(pf,i)for pf,ix in out.values()for i in ix})==sum(len(v)for f,v in rows.items()if meta.get(f,{}).get('I')=='P')
 # Build from ZL: begin at each marked paragraph. Any remaining Lc/Lf go to last paragraph.
 link=defaultdict(dict);counter=Counter()
 for s in Z.read_text().splitlines():
  m=re.match(r'<([^.]+)\.(\d+),([^>]+)>\s+(.*)$',s)
  if not m:continue
  f,i,kind,text=m.groups()
  if meta.get(f,{}).get('I')!='P' or int(i)not in rows[f]:continue
  if 'P' in kind and ('<%>'in text or not counter[f]):counter[f]+=1
  link[f][int(i)]=counter[f]+('L'in kind)
 msk=defaultdict(list)
 for f,v in link.items():
  for i,n in v.items():msk[(f,min(n,counter[f]))].append(i)
 assert out=={f+'.Reg'+str(k):(f,tuple(t)) for (f,k),t in msk.items()}
 return out
groups=masks()
def row(h,p,t):
 x=gather(p,t);hits,st=shared(h,x);d=rare(hits)
 return dict(exact=len(hits),stem=len(st),P=len(shared(h,gather(p,t,'P'))[0]),Lf=len(shared(h,gather(p,t,'Lf'))[0]),Lc=len(shared(h,gather(p,t,'Lc'))[0]),idf=fmt(sum(map(ifloor,d))),df=d)
def ranked(h,expected,candidates):
 d={c:row(h,*v)for c,v in candidates.items()}
 rr={}
 for metric in ('exact','stem','P','Lf','Lc','idf'):
  v={k:(sum(map(ifloor,r['df']))if metric=='idf' else r[metric])for k,r in d.items()}
  x=sorted(v,key=v.get,reverse=True)
  if metric=='idf':
   # Disjoint certified ln^2 intervals unless exact identical df list.
   for i,j in zip(x,x[1:]):assert v[i]>v[j]+len(d[j]['df']) or d[i]['df']==d[j]['df']
  a,b=v[expected],max(v.values())
  rr[metric]=dict(first=1+sum(i>a for i in v.values()),last=sum(i>=a for i in v.values()),leaders=[k for k,i in v.items()if i==b],score=d[expected][metric])
 return dict(source=h,prediction=expected,n=len(candidates),rank=rr,scores=d)
def aligned():
 n={};out=[]
 for j,(s,(h,p,t))in enumerate(zip(sources,twins),1):
  item={'n':j,'source':h,'target':s['pharma_locus'],'same':None}
  a=re.search(r'\[(\d+),',item['target'])
  if not a:out.append(item);continue
  tag=p+'.Reg'+a[1]
  item['name']=tag
  if tag not in groups:out.append(item);continue
  pf,ts=groups[tag];assert p==pf
  expected,actual=diagnostic(h,p,t),diagnostic(h,p,ts)
  item.update(same=t==ts,only169=sorted(set(t)-set(ts)),only115=sorted(set(ts)-set(t)),score169=row(h,p,t),score115=row(h,p,ts),lost=sorted(set(expected['form'])-set(actual['form'])),added=sorted(set(actual['form'])-set(expected['form'])),diagnostic115=actual)
  out.append(item)
 return out
def compact(x):
 def score(tag):
  d=x['rank'][tag];return str(d['score'])+'@'+str(d['first'])+'-'+str(d['last'])
 return x['source']+' '+x['prediction']+' E '+score('exact')+' R '+score('idf')+' Lf '+score('Lf')
def main():
 unique={str(i+1):x for i,x in enumerate(fixed)if i==alias[i]}
 ponly={k:x for k,x in unique.items()if meta[x[0]]['I']=='P'}
 assert len(unique)==9 and len(ponly)==8
 m1=[ranked(h,str(alias[i]+1),unique)for i,h in enumerate(herbs)]
 m2=[ranked(h,str(alias[i]+1),ponly)for i,h in enumerate(herbs)if i!=6]
 for x in m1:print(compact(x))
 versions=aligned();prospect=[]
 for x in versions:
  if x['same']==False:
   print('changed',x['n'],x['only169'],x['only115'],x['lost'],x['added'],x['score115'])
 assert {i[1]for i in notes}-set(herbs)=={'f3v','f90v1'}
 for h,t in [('f90v1','f100r.Reg1'),('f3v','f100v.Reg1'),('f90v2','f100r.Reg1')]:
  x=ranked(h,t,groups)
  x['diagnostic']=diagnostic(h,*groups[t]);x['note']=next(k for k in notes if k[1]==h)
  prospect.append(x)
  print(compact(x),x['diagnostic']['form'],x['rank']['idf']['leaders'])
 # Labeled sensitivity: apply the same rankings to all selected P rows with 115 masks
 newchoices={kk:groups[x['name']]for kk in ponly for x in [versions[int(kk)-1]]}
 m3=[ranked(h,str(alias[i]+1),newchoices)for i,h in enumerate(herbs)if i!=6]
 m4=[ranked(h,versions[i]['name'],groups)for i,h in enumerate(herbs)if i!=6]
 save('rows115.json',dict(sensitivity_eight_115=m3,sensitivity_all_115=m4,masks=groups,align=versions,notes=notes,all_nine=m1,eight_P=m2,holdout=prospect[:2],same_leaf_exposed=prospect[2]))
if __name__=='__main__':main()
