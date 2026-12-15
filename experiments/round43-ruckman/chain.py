"""Exact, ordered recovery of the remaining three spans, plus comma-split sensitivity."""
import proof
from beam import *
def check_spans(result):
 s=read('README.md').split('### Phase 10:',1)[1].split('\n> ',1)[1].splitlines()[0].lower()
 raw=[v.strip().split() for v in s.split('...')]
 assert len(raw)==4 and raw[0]==default_excerpt()
 starts=[[i+1 for i in range(len(result)+1-len(v)) if result[i:i+len(v)]==v] for v in raw]
 chains=[q for q in itertools.product(*starts) if q[0]==1 and all(b>a+len(v) for v,a,b in zip(raw,q,q[1:]))]
 later=[q for q in itertools.product(*starts[1:]) if all(b>a+len(v) for v,a,b in zip(raw,[1]+list(q[:-1]),q))]
 return dict(lengths=list(map(len,raw)),starts=starts,chain=chains,tail_only=later,total=sum(map(len,raw)),same_first27=compare(result[:27],raw[0])['same'])
def history():
 res={};hist={}
 for key in ['m43init.zip','m43v2.zip','m43repo.zip']:
  z=zipfile.ZipFile(root/key)
  filehash={f.split('/',1)[1]:hashlib.sha256(z.read(f)).hexdigest() for f in z.namelist() if not f.endswith('/')}
  hist[key]=filehash
  excerpt=z.read(next(f for f in z.namelist() if f.split('/',1)[-1]=='README.md')).decode().split('### Phase 10:',1)[-1].split('\n> ',1)
  res[key]=dict(total=len(filehash),sha=next(iter(z.namelist())).split('/')[0],sample_hash=hashlib.sha256(excerpt[1].splitlines()[0].encode()).hexdigest() if len(excerpt)>1 else None)
 for key,v in hist.items():
  base=hist['m43repo.zip']
  res[key]['changed']=sorted(k for k in set(v)|set(base) if v.get(k)!=base.get(k))
 return res
def split_all():
 st=proof.strip_tags
 try:
  proof.strip_tags=lambda data:st(data.replace(',','.'))
  return ivtff()
 finally:proof.strip_tags=st
def runchain():
 assert os.environ.get('PYTHONHASHSEED')=='0'
 ans={'revisions':history(),'default':{},'split_all':{},'invariant':{}}
 pg,seq,loc,g=ivtff();pre,suf,*_=valid(seq);altpg,altseq,altloc,_=split_all()
 for i,j in [(True,True),(False,True),(True,False),(False,False)]:
  key=f'add{int(i)}gap{int(j)}'
  data,edges=corpus(i,j);model=Beam(data)
  ws=pg['f1r'];p=[parts(w,pre,suf) for w in ws]
  ls=model.decode(p)
  hits=check_spans(ls)
  if i==j:
   extra=[dict(number=k+1,position=loc['f1r'][k],reading=w,selected=ls[k]) for k,w in enumerate(ws) if w in {'ar','cthar','cthardan'}]
   assert len(extra)>=4
   hits['selected_targets']=extra
   check=test(data,edges,True)
   ans['invariant'][key]=dict(read=sum(x['tokens'] for x in check['checks'].values()),changed=sum(x['changes'] for x in check['checks'].values()),identical_pages=sum(x['same_output'] for x in check['checks'].values()),f1r_27_changed=len(check['checks']['f1r']['stem_changes_excerpt']))
   for k,ps in [('frozen',(pre,suf)),('retrained',valid(altseq)[:2])]:
    asrc=altpg['f1r'];a=model.decode([parts(w,*ps) for w in asrc]);tok=[(n+1,w,altloc['f1r'][n],a[n]=='papaver') for n,w in enumerate(asrc) if w=='cthar']
    ans['split_all'][key+'_'+k]=dict(tokens_A=len(altseq),tokens=len(asrc),spans=check_spans(a),cthar=tok)
  ans['default'][key]=hits
 return ans
if __name__=='__main__':print(json.dumps(runchain(),indent=2,sort_keys=True))
