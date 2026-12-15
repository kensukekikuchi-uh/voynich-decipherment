"""Extension: same manuscript transcription sensitivity; unseen circular prose role;
an exact-repeat check, testing daylight domains independently of within-sign k."""
from study import *
from within import scan
from individual import model
from collections import Counter,defaultdict
from itertools import combinations
CAL=Path(os.environ.get('NEREUS_TRANS','../calendar'))
sources={'ZL':ZL,'IT':CAL/'IT2a-n.txt','RF':CAL/'RF1b-er.txt'}
def get_records(path):
 a=path.read_bytes().decode('latin1')
 items={};ring=defaultdict(list)
 for v in re.finditer(r'^<(\w+)\.(\d+),.(Lz|Cc)>[ \t]*(.+)$',a,re.M):
  pg,i,tag,w=v.groups()
  if pg not in panels:continue
  i=int(i);p=panels.index(pg);w=re.sub(r'<![^>]*>','',w).strip()
  if tag=='Lz':
   if pg=='f70v2' and i==33:continue
   assert (p,i)not in items
   items[p,i]=w
  else:ring[p].append(w)
 assert len(items)==298 and len(ring)==12
 return items,ring
def get_alt(raw,keys,it):
 rows0=[];mat=np.zeros((10,26),int)
 for (p,s,k,r,*_),lab in zip(raw['rows'],keys):
  if lab is None:continue
  text=spelling(it[lab],False)
  if not text:continue
  for a in text:mat[s,ALPHA.index(a)]+=1
  rows0.append([p,s,k,r,len(text),sum(ALPHA.index(a)+1 for a in text),1])
 d=dict(rows=rows0,ring_id=raw['ring_id'],letter_histograms={'primary':mat})
 z=rows(d,False);summary=section(z)
 summaries={f:dict(season=summary[f]['season'],fold_centered=summary[f]['fold_centered_r'],regress_individual={kind:model(z,f,kind)for kind in ['sheet','season']})for f in ['ordinal','length']}
 within={k:{f:{h:float(y)for h,y in v.items()if h in ['within_r','one_side']}for f,v in scan(z,k).items()if f in ['ordinal','length']}for k in ['sign','ring']}
 return dict(n=len(rows0),n_sign=np.bincount(z['sign']),outcome=summaries,within=within)
def circles(ring,fit):
 # No panel ID or k enters predictions. Test one whole sign average for those
 # labels lying on each held-out sheet; if split, that sheet's available section
 # is scored against the FULL sign midpoint, no invented k within Cc.
 panel_n=[];panel_y=[];total=[];npieces=[]
 for p in range(12):
  v=[w for seg in ring[p]for w in re.split(r'[.,]',seg)if re.fullmatch('[a-z]+',w)]
  x=''.join(v);assert len(x)>0
  panel_n.append(len(x));panel_y.append(-sum(ALPHA.index(a)+1 for a in x)/len(x))
  total.append(len(v));npieces.append(len(ring[p]))
 val=np.array(panel_y);weight=np.array(panel_n);s=np.array(ssid);q=np.array(sheets)-10
 signs=means(s,val*weight)/means(s,weight)
 scores=association(signs)
 yhat=[];actual=[];ref=[];labels=[]
 for sq in range(3):
  exposure=fit['regress']['sheet']['by_fold'][str(sq)]
  for sg in sorted(set(s[q==sq])):
   use=(q==sq)&(s==sg);assert sg not in exposure['train']
   x=np.average(val[use],weights=weight[use])
   yhat.append(exposure['intercept']+exposure['scale']*x)
   ref.append(np.mean(DIS[exposure['train']]));actual.append(DIS[sg]);labels.append((sq,sg))
 return dict(lines_per_panel=npieces,words_per_panel=total,letters_per_panel=panel_n,values=signs,season=scores['season'],order=scores['r_binding_order'],fold_residual_r=r(residual(q,val),residual(q,DIS[s])),panels=val,
  transfer=dict(test_sheet_sign=labels,predicted=yhat,actual=actual,mae=np.mean(np.abs(np.array(actual)-yhat)),constant_mae=np.mean(np.abs(np.array(actual)-ref))))
def ranges(si):
 # Each complete nominal sign interval is monotone, with extrema on a boundary.
 a,b=sorted(hours(np.array([si-1,si])*30))
 return a,b
def ext():
 raw=json.loads(Path('quantities.json').read_text())
 fit=json.loads(Path('audit.json').read_text())['primary']['ordinal']
 d=json.loads((DIR/'all_299_figures.json').read_text())
 assert sha(DIR/'all_299_figures.json')==raw['sources']['all_299_figures.json']
 v={n:get_records(p)for n,p in sources.items()};zl=v['ZL'][0]
 assert all(set(x[0])==set(zl)for x in v.values())
 loc=[sorted(i for (pp,i)in zl if pp==p)for p in range(12)]
 keys=[]
 for row in d:
  pi=panels.index(row['page'])
  key=None if row['n']is None else (pi,loc[pi][row['n']-1])
  if key is None:assert not row['label']
  keys.append(key)
 assert len(set(keys))==299
 concordance={k:sum(q['label']==ed[pos]for q,pos in zip(d,keys)if pos is not None)for k,(ed,_)in v.items()}
 # Structural alignment guard: do not use missed positional matches to search
 # for better ones when estimating k order.
 assert concordance['ZL']>=275,concordance
 allowed=defaultdict(list)
 for q,idx in zip(d,keys):
  w=q['label']
  if not w or not re.fullmatch('[a-z]+',w):continue
  p,i=idx
  if any(words[idx]!=w or sum(words[p,j]==w for j in loc[p])!=1 for words,_ in v.values()):continue
  if sum(row['label']==w and row['page']==q['page']for row in d)!=1:continue
  allowed[w].append(dict(panel=panels[p],p=p,k=q['k'],clock=q['clock'],ring=q['ring'],locus=panels[p]+'.'+str(i),sign=sig[ssid[p]],daylight_range=ranges(ssid[p]),sheet=sheets[p]))
 pairs=[];cross=0
 for w,entries in allowed.items():
  for x,y in combinations(entries,2):
   if x['sign']==y['sign']or x['sheet']==y['sheet']:continue
   cross+=1;l=x['daylight_range'];b=y['daylight_range']
   gap=max(l[0]-b[1],b[0]-l[1])
   if gap>tol:pairs.append(dict(a=x,b=y,word=w,separation=gap))
 pairs.sort(key=lambda q:(-round(q['separation'],8),q['a']['p'],q['b']['p'],q['a']['k'],q['b']['k']))
 return dict(sha={p.name:sha(p)for p in sources.values()},concordance=concordance,equal_counts=len(keys)-1,
             identical=dict(eligible=sum(len(i)for i in allowed.values()),different_sign_sheet_pairs=cross,disjoint=len(pairs),highest=pairs[0]if pairs else None),
             other_role={n:circles(v[n][1],fit)for n in ['ZL','IT']},
             other_edition=get_alt(raw,keys,v['IT'][0]))
if __name__=='__main__':
 q=ext();print(q['concordance'],clean(q['identical']))
 for k,v in q['other_role'].items():print(k,sum(v['words_per_panel']),clean(v['season']),v['fold_residual_r'],v['transfer']['mae'],v['transfer']['constant_mae'])
 a=q['other_edition'];print(a['n'],a['outcome']['ordinal']['season'],a['within'])
 write('extension.json',q)
