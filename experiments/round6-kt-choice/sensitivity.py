"""Post-primary sensitivity. Full predeclared source selection; no refit after removing a context."""
import carrier as c,ranklaw as k
import os,json,sys,re,collections,numpy as np,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
def panels(tag):
 rows={}
 for l in (c.VM/'ZL3b-n.txt').read_text('latin1').splitlines():
  if m:=re.match(r'^<([^,.>]+)>',l):rows[m[1]]=dict(re.findall(r'\$(\w)=([^ >]+)',l))
 flags=c.locface('ZL'if tag=='RF'else tag)
 g=collections.defaultdict(list)
 for line in c.d.read(tag):
  page=line.page;h=line.hand;u=rows[page];q=u['Q'];z=u['I']+u.get('L','?')
  key=None
  if h=='3'and page in ('f58r','f58v')and z=='SA':key='S3_A_58'
  if h=='3'and q=='Q'and z=='HB':key='H3_B_Q'
  if h=='2'and q in 'DEFG'and z=='HB':key='H2_B_DG'
  if h=='5'and q in 'FH'and z=='HB':key='H5_B_FH'
  if h=='1'and q in 'OQ'and z=='HA':key='H1_A_OQ'
  if h=='1'and q in 'OS'and z=='PA':key='P1_A_OS'
  if not key:continue
  leaf=re.match(r'f[0-9]+',page)[0]
  for i,w in enumerate(line.words):
   j=c.one(w,'k','t')
   if not j or w[j-1]+w[j+1]=='ch':continue
   mask=w[:j]+'_'+w[j+1:]
   g[key].append(c.Occ(f'{page}.{line.no}.{i+1}',(page,flags.get((page,line.no),-1),(i==0,i==len(line.words)-1),j,len(w)),page,leaf,mask,(w[j-1],w[j+1]),int(w[j]=='k')))
 assert len(g)==6
 return g
def evaluate(f,t):
 v=c.predict(f,t);r=k.prep(v,t);d=k.diagnose(r)
 d['all']=len(t);d['used']=d['N'];d['sha']=c.fingerprint(t)['sig'];d['testPages']=sorted(set(x.page for x in t))
 return d
def structural(t,flag):
 out=[]
 for o in t:
  a,b=o.masked.split('_')
  u={'prefix':a,'suffix':b,'outside':(a[:-1],b[1:])}[flag]
  out.append(o._replace(cell=o.cell+(u,)))
 return out
def decompose(f,t):
 scores=c.predict(f,t)
 ct=collections.defaultdict(list)
 cols=collections.defaultdict(collections.Counter)
 for s,u in zip(scores,t):
  ct[u.cell].append((s,u.y,''.join(u.context),u.loc,u.masked))
  cols[''.join(u.context)][u.y]+=1
 types={a:collections.Counter()for a in cols};freq={a:collections.Counter()for a in cols}
 for u in f:
  y=''.join(u.context)
  if y in types:types[y][u.y]+=1
 a=collections.defaultdict(lambda:[0,0,0]);samples={}
 for c0,rows in ct.items():
  for (s1,x,cx,lx,mx),(s2,y,cy,ly,my) in itertools.combinations(rows,2):
   if x==y:continue
   i,j=sorted([cx,cy]);pair=i+'|'+j
   b=(int(s1>s2)-int(s2>s1))*(x-y)
   a[pair][b+1]+=1
   if b and pair not in samples:samples[pair]=(lx,mx,x,ly,my,y)
 r=evaluate(f,t)
 assert r['U2']-r['pairs']==sum(z[2]-z[0]for z in a.values())
 assert r['pairs']==sum(sum(z)for z in a.values())
 order=sorted(a,key=lambda h:(-abs(a[h][2]-a[h][0]),h))
 return dict(posCt={k:[types[k][1],types[k][0],cols[k][1],cols[k][0]]for k in sorted(cols)},
   components={pair:a[pair]for pair in order},leader=order[:6],examples={q:samples.get(q)for q in order[:6]})
def leaveout(f,t):
 scores=c.predict(f,t)
 packs={}
 for ctx in sorted(set(o.context for o in t)):
  sites=[(s,o)for s,o in zip(scores,t)if o.context!=ctx]
  z=k.prep(*zip(*sites));W=sum(u[2]for u in z);u=sum(h[1]for h in z)
  tail=float(k.survival(k.law(z,1))[abs(W-u)])
  packs[''.join(ctx)]=[W,u,u/(2*W)if W else None,tail]
 return packs
def main():
 out={'extra':{},'structure':{},'decomposition':{},'leaveone':{}}
 for tag in c.SRC:
  groups=c.vms(tag);seen=set(o.leaf for q in groups.values() for o in q)
  f=groups['fit'];extra=panels(tag);result=out['extra'][tag]={}
  for label,t in extra.items():
   assert not({o.leaf for o in t}&seen)
   result[label]={}
   for mode,t1,t2 in [('all',f,t),('dedup',c.dedup(f),c.dedup(t))]:
    d=evaluate(t1,t2);result[label][mode]=d
    print(tag,label,mode,d['all'],d['N'],d['pairs'],d['AUC'],d['twoSidedP'],d.get('byLeaf'),flush=True)
  for label in ('B2','S3'):
   t=groups[label]
   target=out['structure'].setdefault(tag,{})[label]={}
   for flag in ('prefix','suffix','outside'):
    d=evaluate(f,structural(t,flag));target[flag]=d
    print(tag,label,flag,d['all'],d['N'],d['pairs'],d['AUC'],d['twoSidedP'],d.get('byLeaf'),flush=True)
   if tag=='ZL':
    d=out['decomposition'][label]=decompose(f,t)
    print(label,[(key,d['components'][key])for key in d['leader']],flush=True)
    pack=out['leaveone'][label]=leaveout(f,t)
    print(label,'leave-one',len(pack),min((v[2],p)for p,v in pack.items()),max((v[2],p)for p,v in pack.items()),max((v[3],p)for p,v in pack.items()),flush=True)
 j=json.dumps(out,sort_keys=True,indent=1)+'\n'
 if '--check'in sys.argv:assert j==(D/'sensitivity.json').read_text()
 else:(D/'sensitivity.json').write_text(j)
 print('SHA:',c.sha(j.encode()))
if __name__=='__main__':main()

