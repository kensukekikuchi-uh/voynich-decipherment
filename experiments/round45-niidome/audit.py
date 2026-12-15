"""Controlled ablation of IVTFF @152; plus masked category calls. Do not equate a sign's shape to a sound."""
from patterns import *
def suppress_rest(raw,save):
 x=raw.replace('@152;',save)
 x=re.sub(r'@\d+;?','',x);x=re.sub(r'\{[^}]+\}','',x).replace('<->','.')
 return [w for w in re.split(r'[.,\s]+',x) if w]
def study():
 out={}
 for panels in [False,True]:
  rows=list(load(files['RF'],panels))
  tic=[]
  for mark in ['','X','d']:
   a=Counter();adj=Counter();double=Counter();pairs=[];Q=Counter()
   for r in rows:
    w=suppress_rest(r['raw'],mark)
    if not mark:assert w==r['w']
    a.update(w)
    Q[r['I']]+=w.count(term)
    for i,(u,v) in enumerate(zip(w,w[1:]),1):
     if u in ('qokeey','qokeedy')and v in ('qokeey','qokeedy'):adj[u+'/'+v]+=1
     if u==v and u.startswith('qok')and len(u)<=10:
      double[u]+=1
      if u==term:pairs.append((r['locus'],i))
   tic.append(dict(subst=mark,total=a.total(),qokeey=a[term],qokeedy=a['qokeedy'],qokeeXy=a['qokeeXy'],qokeeyI=Q,
        qok_counts={k:v for k,v in a.most_common()if k.startswith('qok')and len(k)<=10},
        doubled=dict(double.most_common()),qokeey_pairs=pairs,adjacent=adj,family_same=adj['qokeey/qokeey']+adj['qokeedy/qokeedy'],family_any=adj.total()))
  out['panels'if panels else'restricted']=tic
 # Source-token alignment, changing no @ markers. The second edition is a related reduction, not independent.
 rf={r['locus']:r['w']for r in load(files['RF'],True,'split')}
 er={r['locus']:r['w']for r in load(files['ER'],True,'split')}
 assert set(rf)==set(er)
 raw=[]
 for L,w in rf.items():
  for i,u in enumerate(w):
   if u=='qokee@152;y':
    assert len(w)==len(er[L])and er[L][i]=='qokeedy'
    raw.append([L,i+1])
 out['direct']={'raw_to_d':raw,'n':len(raw),'lines':len(set(L for L,_ in raw))}
 # Ensure original reported pair start indices really refer to the intended two tokens in the unmodified split.
 pairs=[]
 for L,i in out['restricted'][0]['qokeey_pairs']:
  orig=rf[L][i-1:i+1];new=er[L][i-1:i+1]
  assert len(orig)==len(new)==2 and all(w in ('qokeey','qokee@152;y')for w in orig)
  assert [w.replace('@152;','d')for w in orig]==new
  pairs.append(dict(locus=L,split_start=i,RF_e=orig,RF_er=new))
 out['pairs']=pairs
 return out
def apers(out):
 a=json.loads(Path('aperture.json').read_text());plate=sha(Path('forms.png').read_bytes())
 assert plate=='7e6d0b5c993962d24a3813c3af43186ab9a4b6e1553857eaeea1c71fb6200af5'
 # "D": two-lobed or angular 8-like form before final descending 9; E: low open arcs only.
 names={'source':'DEED DDED DED? EEDE EDED ED?D','language':'DEED DDED DEDD EEDE EDED EDED','text':'DEED DDED DEDD E?DE EDED EDED'}
 assert all(v['zt']==v['rf'].replace('@152;','d')for v in a)
 expected=''.join('D'if v['zt']=='qokeedy'else'E'for v in a)
 assert len(expected)==24
 for r in out['pairs']:
  if '@152;'in ''.join(r['RF_e']):
   xs=sorted((int(v['id'].split('.w')[-1]),v['idx'],v['rf'])for v in a if v['category']=='target'and v['id'].startswith(r['locus']+'.w'))
   assert [u[2]for u in xs]==r['RF_e']
   r['plate_indices']=[u[1]for u in xs]
 for n,p in names.items():
  p=p.replace(' ','');assert len(p)==len(expected)
  s={}
  for branch in ('control','target','qokee@152;y','target_plain'):
   ids=[i for i,v in enumerate(a)if v['category']==branch or v['rf']==branch or
     (branch=='target_plain' and v['category']=='target' and v['rf']=='qokeey')]
   s[branch]=dict(n=len(ids),match=sum(expected[i]==p[i]for i in ids),
       ambiguous=[i+1 for i in ids if p[i]=='?'],opposite=[i+1 for i in ids if p[i]not in (expected[i],'?')])
  names[n]=dict(calls=p,details=s)
 out['plate']=dict(sha256=plate,expected_orthography=expected,anonymousAI=names)
if __name__=='__main__':
 out=study();apers(out)
 for key in ('restricted','panels'):
  for u in out[key]:
   print(key,u['subst']or'empty',*[u[k]for k in ('total','qokeey','qokeedy','qokeeXy','adjacent','family_same','family_any')],list(u['qok_counts'].items())[:4],list(u['doubled'].items())[:4])
 print(out['plate']);dump('audit.json',out)

