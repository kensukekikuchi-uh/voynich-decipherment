"""Precommitted DT → IVTFF positional reproducibility test. Not an independent decryption."""
from pathlib import Path
from hashlib import sha256
import json,re,html,sys,subprocess
from itertools import combinations
from collections import defaultdict, Counter
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study,plates
P=json.loads((D/'PRE.json').read_text())
SEL=P['selected']
R=['f1v.5','f1v.4','f1v.6','f1v.3']
T='f9v.5'

def check():
 for file in ('START','SECONDARY-START'):
  for line in (D/file).read_text().splitlines():
   h,k=line.split('  ',1)
   assert sha256((D/k).read_bytes()).hexdigest()==h
def paper():
 f=plates.C/'king-page.html'
 if not f.exists():
  if '--fetch' not in sys.argv:raise FileNotFoundError(f)
  b=subprocess.check_output(['curl','-fsSL','--max-time','80',P['text_source']])
 else:b=f.read_bytes()
 txt=html.unescape(b.decode().split('class="plain notranslate">',1)[1].split('</div>',1)[0])
 assert sha256(txt.encode()).hexdigest()==P['source_sha256']
 if not f.exists():
  f.parent.mkdir(exist_ok=True,parents=True)
  with f.open('xb') as fh:fh.write(b)
 pages=txt.split('\f'); assert len(pages)==38
 dt={}
 for n in range(11,18):
  page='f1v' if n<=13 else 'f9v'
  for line in pages[n-1].splitlines():
   m=re.fullmatch(r'(\d+)\s*(.+)',line)
   if not m or '.' not in m[2]:continue
   k=page+'.'+m[1]; assert k not in dt
   chunks=m[2].split('•')
   assert all(t.strip() for t in chunks[:-1])
   dt[k]=[t.split() for t in chunks if t.strip()]
 assert list(dt)==[p+'.'+str(i+1)for p,n in [('f1v',10),('f9v',12)]for i in range(n)]
 for k,(i,j,n,term) in SEL.items():
  s=dt[k][i-1][j-1]
  assert s.endswith(term) and len(s.split('.'))-len(term.split('.'))==n
 return dt
def photos():
 out={}
 for p,(ident,h) in P['photos'].items():
  link=f'https://collections.library.yale.edu/iiif/2/{ident}/full/full/0/default.jpg'
  path=plates.get(str(ident)+'.jpg',link,h,Path('/tmp/vm-units/raw')/(p+'.jpg'))
  with Image.open(path)as im:
   out[p]=dict(url=link,size=list(im.size),sha256=h)
 return out
def chunks(row):
 assert row['kind']=='P0'
 parts=[[]]
 for j,s in enumerate(row['w']):
  if j and row['b'][j-1]=='<->':parts.append([])
  parts[-1].append(s.replace(',',''))
 return parts
def compare(obs,dt):
 size={};pairs={};bad=Counter()
 for l,a in dt.items():
  v=chunks(obs[l]);size[l]=list(map(len,v))
  if len(v)!=len(a):bad['span_count']+=1;continue
  for i,(author,ed) in enumerate(zip(a,v),1):
   if len(author)!=len(ed):bad['group_count_in_span']+=1;continue
   for j,(s,t) in enumerate(zip(author,ed),1):
    if not re.fullmatch('[a-z]+',t):bad['nonbasic_unknown_or_empty']+=1;continue
    pairs[(l,i,j)]=(s,t)
 return size,pairs,bad
def constraints(keys,training):
 missing=[k for k in keys if not training.get(k)]
 if missing:return dict(status='missing',missing=missing)
 indep=training['f1v.5']
 candidates=[];failures=[]
 for x,y in combinations(range(1,len(indep)),2):
  I,O,Nu=indep[:x],indep[x:y],indep[y:]
  ok=True
  for k in ('f1v.4','f1v.6'):
   if not training[k].endswith(indep) or len(training[k])<SEL[k][2]+len(indep):
    failures.append(dict(I=I,O=O,Nu=Nu,first_failure=k));ok=False;break
  if not ok:continue
  nn=None
  for k in keys:
   if k in ('f1v.4','f1v.5','f1v.6'):continue
   t=training[k];start=SEL[k][2]
   initial=O+O if SEL[k][-1]=='o.o.n' else I+O
   allowed={t[j+len(initial):]for j in range(start,len(t)-len(initial)) if t[j:].startswith(initial)}
   nn=allowed if nn is None else nn&allowed
   if not nn:
    failures.append(dict(I=I,O=O,Nu=Nu,first_failure=k));break
  for n in sorted(nn or []):candidates.append(dict(I=I,O=O,Nu=Nu,N=n,pred=I+O+O+n))
 pred=sorted({v['pred']for v in candidates})
 return dict(status={0:'incompatible',1:'one prediction'}.get(len(pred),'multiple'),candidates=candidates,pred=pred,failures=failures)
def score(pre,pairs):
 if pre['status']!='one prediction':return 'no prediction'
 i,j,_,_=SEL[T]
 if (T,i,j) not in pairs:return 'ineligible target'
 v=pairs[(T,i,j)][1]
 return dict(hit=v==pre['pred'][0],w=v,eligible_other=sum(k==T and (ii,jj)!=(i,j) and form==pre['pred'][0] for (k,ii,jj),(s,form) in pairs.items()))
def controls(dt,pairs):
 ret={}
 for term in P['control']:
  out={}
  for face in ('f1v','f9v'):
   pos={k+':'+str(i)+':'+str(j):(pairs[(k,i,j)][1] if (k,i,j) in pairs else None)for k,row in dt.items() if k.split('.')[0]==face for i,col in enumerate(row,1)for j,s in enumerate(col,1) if s==term}
   others=Counter(t for (k,i,j),(s,t) in pairs.items() if s!=term and k.split('.')[0]==face)
   vv=sorted(set((w for w in pos.values() if w))|set(out.get('f1v',{}).get('valid_types',[])))
   out[face]=dict(positions=pos,valid_types=sorted(set(w for w in pos.values() if w)),other_n=sum(others.values()),other_freq={w:others[w]for w in vv})
  out['intersection']=sorted(set(out['f1v']['valid_types'])&set(out['f9v']['valid_types']))
  ret[term]=out
 return ret
def main():
 check();dt=paper()
 results=dict(source=P['text_source'],photos=photos(),author={k:list(map(len,v)) for k,v in dt.items()},versions={})
 train={};left={k:dt[k]for k in dt if k.startswith('f1v.')}
 for ed in ('ZL','IT'):
  for split in (False,True):
   key=ed+('-split' if split else '-join')
   _,rows=study.read(ed,split)
   size,pairs,_=compare(rows,left)
   train[key]={k:pairs.get((k,i,j),(None,None))[1]for k,(i,j,_,_)in SEL.items()if k!=T}
   pre=constraints(list(train[key]),train[key])
   results['versions'][key]=dict(source=study.ED[ed],sha256=study.triples.HASH[study.ED[ed]],training=train[key],primary=pre)
 shared=[k for k in train['IT-join'] if train['IT-join'][k] and train['ZL-join'][k]]
 assert set(shared)==set(R)
 for ed in ('ZL','IT'):
  sec=constraints(R,train[ed+'-join'])
  assert sec['pred']==['cheey']
  results['versions'][ed+'-join']['secondary']=sec
 for ed in ('ZL','IT'):
  for split in (False,True):
   key=ed+('-split' if split else '-join');v=results['versions'][key]
   size,pairs,bad=compare(study.read(ed,split)[1],dt)
   v.update(group_sizes=size,controls=controls(dt,pairs),unusable=bad,eligible_groups=len(pairs))
   for name in ('primary','secondary'):
    if name in v:v[name]['score']=score(v[name],pairs)
   print(key, v['primary']['status'],v.get('secondary',{}).get('score','-'),size[T],len(pairs))
 f=D/'result.json'
 text=json.dumps(results,ensure_ascii=False,indent=1)+'\n'
 if '--record' in sys.argv:
  with f.open('x')as fh:fh.write(text)
 else:assert f.read_text()==text
 print(sha256(text.encode()).hexdigest())
if __name__=='__main__':main()
