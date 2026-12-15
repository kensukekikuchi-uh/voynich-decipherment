"""Exact predeclared spelling proxy, no ad hoc completion."""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import hypergeom, fisher_exact
import json,hashlib,re,os,math,csv
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
meta=json.loads((H/'transcription_sources.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'PLAN.md')=='3cc009f15f1a1ed82a5f9e48da44f91666b9f068f09b3d75b1315293d7b6dbec'
def findfile(b):
 for root in (D,H.parent,H.parent/'structure'):
  f=root/b['source']
  if f.is_file():
   assert sha(f)==b['sha256']
   return f
 raise FileNotFoundError(b['source'])
cases={'F':{'shor','shory'},'L':{'chol','cholsy','ckholsy'},'F_control':{'chor','chory'},'L_control':{'shol'},'radice':{'raksty'}}
cases['F_aux']={p+t for p in ('','o','qo') for t in cases['F']|{'sheor'}}
cases['L_aux']={p+t for p in ('','o','qo') for t in cases['L']}
cases.update({w:{w} for w in ('shor','shory','chol','cholsy','ckholsy','sheor')})
def parse(source,commas=False):
 pages={};training={}
 for row in findfile(meta[source]).read_text(encoding='latin1').splitlines():
  h=re.match(r'^<(f[^.>]+)>\s+<!\s+(.*?)>',row)
  if h:
   tag,raw=h.groups()
   info={x:y for x,y in re.findall(r'\$([A-Z])=([^ ]+)',raw)}
   pages[tag]={'type':info.get('I','?'),'language':info.get('L','?'),'hand':info.get('H','?'),'P0':Counter(),'L':Counter(),'other':Counter()}
   continue
  m=re.fullmatch(r'<(f[^.>]+)\.([^,>]+),(.)([A-Z][a-z0-9])>\s*(.*)',row.strip())
  if not m:continue
  k,n,sep,t,v=m.groups()
  if k not in pages:continue
  clean=re.sub(r'<(?:![^>]*|%|\$)>','',v).translate(str.maketrans('','','{} '))
  if commas:clean=clean.replace(',','.')
  words=[w for w in re.split(r'\.|<->',clean) if re.fullmatch(r'[a-z]+',w)]
  if k=='f2r' and n in ['1','2']:training[n]=words
  pages[k]['P0' if t=='P0' else 'L' if t.startswith('L') else 'other'].update(words)
 assert 'ckholsy' in training['1'] and {'dorchory','shor'}<=set(training['2'])
 return pages
def match(counts):
 return {k:sum(counts[t] for t in ts) for k,ts in cases.items()}
def strata_counts(rows,colx,coly,strata):
 d=defaultdict(Counter)
 for r in rows:
  if r['n']==0 or r[coly] not in ('Y','N'):continue
  s=tuple(str(r[k]) for k in strata)
  d[s][int(r[colx]>0),int(r[coly]=='Y')]+=1
 return d
def stats(rows,key,y,ss=('language','tercile')):
 d=strata_counts(rows,key,y,ss)
 obs=0;q=np.ones(1);x1y1=x1y0=x0y1=x0y0=0
 for pair,t in d.items():
  a,b,c,e=t[1,1],t[1,0],t[0,1],t[0,0]
  x1y1+=a;x1y0+=b;x0y1+=c;x0y0+=e;obs+=a
  pm=hypergeom.pmf(np.arange(min(a+b,a+c)+1),a+b+c+e,a+c,a+b)
  q=np.convolve(q,pm)
 assert np.isclose(q.sum(),1)
 a,b,c,e=x1y1,x1y0,x0y1,x0y0
 den1=a+b;den0=c+e
 return dict(eligible=sum((a,b,c,e)),joint=[a,b,c,e],positive_n=den1,negative_n=den0,
             truth_n=a+c,rate1=a/den1 if den1 else None,rate0=c/den0 if den0 else None,
             diff=a/den1-c/den0 if den1*den0 else None,
             stratified_exact_gt_eq=float(np.clip(q[obs:].sum(),0,1)),
             stratified_expected=float(np.dot(q,np.arange(len(q)))),
             unstratified_fisher_greater=float(fisher_exact([[a,b],[c,e]],alternative='greater').pvalue))
def annotations(fname):
 answers=(H/fname).read_text().split()
 assert len(answers)==102 and all(re.fullmatch('[YN?]{2}',a) for a in answers)
 return answers
def agree(a,b):
 ab=Counter(zip(a,b))
 n=sum(ab.values());obs=sum(x==y for x,y in zip(a,b))/n
 chance=sum(a.count(i)*b.count(i) for i in 'YN?')/(n*n)
 return dict(confusion={i+j:ab[i,j] for i in 'YN?' for j in 'YN?'},n=n,agreement=obs,kappa=(obs-chance)/(1-chance) if chance!=1 else None)
def analyse(source,imgs,A,B,commas=False):
 pages=parse(source,commas)
 ref=parse('ZL')
 rows=[]
 for k in imgs:
  j=imgs[k]['index'];r=pages[k];a,b=A[j-1],B[j-1]
  col={}
  for side,x,y in zip('fl',a,b):
   col.update({side:x,side+'2':y,side+'agree':x if x==y else '?',side+'no':x if x!='?' else 'N',side+'yes':x if x!='?' else 'Y'})
  w=r['P0']
  rows.append(dict(page=k,index=j,half=('early' if int(k[1:-1])<=32 else 'late'),
           language=ref[k]['language'],hand=ref[k]['hand'],n=w.total(),**col,**match(w)))
 rows.sort(key=lambda x:x['index'])
 cuts=np.quantile([r['n'] for r in rows],[1/3,2/3])
 for r in rows:r['tercile']=int(np.searchsorted(cuts,r['n'],side='left'))
 sums={}
 for split in ('all','early','late'):
  sub=[r for r in rows if split=='all' or r['half']==split]
  ans={}
  for x in ('F','L','F_control','L_control','F_aux','L_aux','radice','shor','shory','chol','cholsy','ckholsy','sheor'):
   cols=['f','l']
   if x in ('F','L'):cols+=['f2','l2','fagree','lagree','fno','fyes','lno','lyes']
   ans[x]={y:stats(sub,x,y) for y in cols}
  sums[split]=dict(n=len(sub),tests=ans,counts={name:sum(r[name] for r in sub) for name in cases},
                   native_tokens=sum(r['n'] for r in sub),
                   ratings={col:Counter(r[col] for r in sub) for col in ['f','l','f2','l2']},
                   language=Counter(r['language'] for r in sub),
                   cooccurrence=stats([{**r,'L_y':'Y' if r['L'] else 'N'} for r in sub],'F','L_y'))
 # Compare within genre: same manuscript, same lexical class, author example folios excluded.
 extra={}
 for field in ['P0','L','other']:
  section=defaultdict(Counter)
  for page,d in pages.items():
   no=None if page=='fRos' else int(re.match('f([0-9]+)',page).group(1))
   if no in (2,24,43,66,88,102,106):continue
   info=ref.get(page,{})
   typ,lang=info.get('type','?'),info.get('language','?')
   for key in {'type='+typ+':'+lang,('H' if typ=='H' else '!H')+':'+lang,('H' if typ=='H' else '!H')}:
    section[key].update(d[field])
  extra[field]={k:dict(n=v.total(),**match(v)) for k,v in sorted(section.items())}
 independent_readable=[(p,k,d[k]['raksty']) for p,d in pages.items() for k in ('P0','L','other') if d[k]['raksty'] and (p=='fRos' or int(re.match('f([0-9]+)',p).group(1)) not in (2,24,43,66,88,102,106))]
 return dict(splits=sums,tercile_cuts=list(map(float,cuts)),rows=rows,sections=extra,independent_readable=independent_readable)
def evaluate(allresults):
 checks={}
 for split in ['early','late']:
  primary=allresults['ZL']['splits'][split]['tests'];f=primary['F']['f']
  checks[split]=dict(positive_negative_min5=min(f['positive_n'],f['negative_n'],f['truth_n'],f['eligible']-f['truth_n'])>=5,
       significant=f['stratified_exact_gt_eq']<.05,
       stronger_than_controls=all((f['diff'] is not None and primary[x]['f']['diff'] is not None and f['diff']>primary[x]['f']['diff']) for x in ('L','F_control','L_control')),
       other2positive=sum((allresults[s]['splits'][split]['tests']['F']['f']['diff'] or 0)>0 for s in ('IT','VT','RF'))>=2,
       secondreader_positive=(primary['F']['f2']['diff'] or 0)>0)
 return dict(criteria=checks,success=all(all(row.values()) for row in checks.values()))
def main():
 imgs=json.loads((H/'images.json').read_text());assert len(imgs)==102
 A,B=annotations('view1.txt'),annotations('view2.txt')
 agreement={item:agree([x[i] for x in A],[x[i] for x in B]) for i,item in enumerate(['flower','leaf'])}
 scores={k:analyse(k,imgs,A,B) for k in meta}
 results=dict(reader_agreement=agreement,measure=evaluate(scores),sources=scores)
 print(agreement,results['measure'])
 for src,v in scores.items():
  print(src,v['independent_readable'])
  for split,b in v['splits'].items():
   if src=='ZL':print(split,b['ratings'],b['language'],b['counts'],b['native_tokens'])
   for x,y in ([('F','f'),('F','f2'),('F','fagree'),('L','l'),('L','f'),('F_control','f'),('L_control','f'),('F_aux','f')] if src=='ZL' else [('F','f')]):
    a=b['tests'][x][y];print(split,x,y,a['joint'],'diff=',a['diff'],'p=',a['stratified_exact_gt_eq'])
 dest=H/'tests.json'
 dest.write_text(json.dumps(results,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n');print(sha(dest))
if __name__=='__main__':main()

