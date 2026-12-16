import sys,io,csv,zipfile,re,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
if len(sys.argv) not in (3,4,5) or not __debug__: raise SystemExit('replay.py INPUT_ROOT GLYPH_ZIP [L|R|L_VOTES_FILE R_VOTES_FILE]')
R=Path(sys.argv[1])
def h37(t):
 if isinstance(t,str):t=t.encode('ascii')
 return hashlib.sha256(t).hexdigest()
def st37(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
def atlas37():
 z=Path(sys.argv[2]).read_bytes()
 assert h37(z)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 t=zipfile.ZipFile(io.BytesIO(z)).read('glyph-map/pages.tsv').decode('utf-8')
 A={}
 for row in csv.DictReader(t.splitlines(),delimiter='\t'):
  f=row['image']
  if not re.fullmatch(r'f\d+[rv]',f)or int(f[1:-1])>56:continue
  oid=int(row['iiif_canvas'].split('/')[-1])
  A[f]=[oid,int(row['width']),int(row['height']),row['sha256']]
 return A
def heads37():
 H={}
 for ln in (R/'ZL3b-n.txt').read_text().splitlines():
  m=re.match(r'^<(f[0-9]+[rv])>\s+<!',ln)
  if m and int(m[1][1:-1])<=56:H[m[1]]=dict(re.findall(r'\$(\w)=([\w?@]+)',ln))
 return H

def pairs37():
 A=atlas37();H=heads37()
 base=[('f'+str(i)+'r','f'+str(i)+'v')for i in range(17,57)]
 ctrl=list(zip('f4v f7r f9v f11r f16v'.split(),'f1v f2v f5r f8r f8v'.split()))
 assert len(set(f for t in ctrl+base for f in t))==90
 for i,(x,y)in enumerate(base):
  assert H[x]['I']==H[y]['I']=='H'and H[x]['H']==H[y]['H']and H[x]['Q']==H[y]['Q']
 return A,base,ctrl
def pairkey37(t,i,kind):
 return h37('c37-photo-v1:'+kind+'|'+t+'|'+str(i))
def anon37(t):
 A,base,ctrl=pairs37()
 records=base+ctrl
 rep=sorted(range(40),key=lambda i:pairkey37(t,i,'repeat'))[:8]
 rows=sorted([(i,c)for c,u in [(0,range(45)),(1,rep)]for i in u],key=lambda a:pairkey37(t,a[0],'o'+str(a[1])))
 anon=[];key=[]
 for j,(i,c) in enumerate(rows,1):
  flip=(int(pairkey37(t,i,'side')[:8],16)%2)^c
  u,v=records[i][::1-2*flip]
  anon.append([f'{j:02}',A[u],A[v]])
  key.append([j,i,c,flip])
 return anon,key
GRP=['4v 7r 9v 11r 16v','1v 2v 5r 8r 8v','2r 3r 3v 9r','4r 6r 6v 7v 14v']
fam=['oty','cthor','otaiin','chol','shol']
def src37(path='structure/RF1b-e.txt',subset=None):
 for row in (R/path).read_text(encoding='latin1').splitlines():
  m=re.match(r'^<(f[0-9]+[rv])\.[^,]+,.([^>]+)>(.*)',row)
  if m and (subset is None or m[1] in subset):yield m.groups()

def t37m(src,join,g,limit,pattern,tag):
 for f,k,t in src:
  if tag=='P'and k[0]!='P' or tag=='P0'and k!='P0':continue
  t=re.sub('<[^>]*>','',re.sub('<[-~]>',join,t))
  if g==3:t=re.sub(r'\[[^\]]*\]|\{[^}]*\}|[@][0-9]+;','',t)
  word=[w for w in re.split(pattern,t)if w]
  if limit==0:word=[w for w in word if re.fullmatch('[a-z]+',w)]
  if limit==1:word=[w for w in word if len(w)>1]
  if limit==3:word=[re.sub('[^a-z]','',w) for w in word];word=[w for w in word if len(w)>1]
  yield from word

def parse37k(subject,path='structure/RF1b-e.txt'):
 result=defaultdict(Counter)
 for row in src37(path,subject):
  for mode,opt in zip('ABS',[('.',3,1,r'[.\s]+','ALL'),('.',3,3,r'[.\s]+','ALL'),('.',0,0,r'[.\s]+','P0')]):
   result[mode,row[0]].update(t37m([row],*opt))
 return result

import math,itertools
FILES37={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
'Re':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')}
def sgn(v):return (v>0)-(v<0)
def scoreDir(p):
 return None if '?' in p else sgn(int(p[0])-int(p[1]))
def unflip(t,txt):
 data=txt.splitlines()
 assert len(data)==53
 A,K=anon37(t)
 order={};primary={};rep={}
 for j,i,c,fl in K:
  fields=data[j-1].split('\t')
  assert len(fields)==3 and fields[0]==f'{j:02}'and set(fields[1:])<=set('012?')
  rec=tuple(fields[1:][::1-2*fl]);(rep if c else primary)[i]=rec;order[i,c]=j
 assert set(primary)==set(range(45))and len(rep)==8
 cmp=Counter()
 for i in rep:
  for a,b in zip(primary[i],rep[i]):
   cmp['n']+=1
   cmp['equality']+=a==b
   cmp['both?']+=a==b=='?'
   if a!='?'and b!='?':cmp['def']+=1;cmp['binary']+=(a=='0')==(b=='0')
 assert cmp['n']==16
 return primary,[cmp['def'],cmp['binary'],cmp['equality'],cmp['both?'],sum(order[i,1]<order[i,0]for i in rep)]
def votes37(ts):
 votes={};repeat={}
 for t,txt in zip('LR',ts):
  votes[t],repeat[t]=unflip(t,txt)
 D={'L':[],'R':[],'J':[]};cat=[];faces=[]
 for i in range(45):
  a,b=[scoreDir(votes[t][i])for t in 'LR']
  tp='?' if None in (a,b) else ('zero' if 0 in (a,b)else ('reverse' if a!=b else ('r' if a==1 else 'v')))
  cat.append(tp)
  D['L'].append(a);D['R'].append(b);D['J'].append(a if tp in ('r','v')else None)
  if i<40:
   for x,y in zip(votes['L'][i],votes['R'][i]):
    faces.append('?' if '?'in(x,y)else '0' if x==y=='0' else '1' if '0' not in (x,y) else 'X')
 QC={'ctrl':sum(z==1 for z in D['J'][40:])>=4,'pairs':sum(bool(z)for z in D['J'][:40])>=12}
 for t,r in repeat.items():QC[t]=r[0]>=12 and r[1]*5>=4*r[0]
 return {'repeat':repeat,'pairs':dict(Counter(cat[:40])),'control':dict(Counter(cat[40:])),'by_face':dict(Counter(faces)),'direction_sha':h37(st37([D,cat,faces])),'QC':QC}, D, faces
def upper37(v):
 plus=v.count(1);zero=v.count(0);minus=v.count(-1);q=plus+minus
 return [plus,zero,minus,plus-minus,sum(math.comb(q,j)for j in range(plus,q+1))*(1<<zero),1<<len(v)]
def toy37():
 inp=[];out=[]
 for r in range(3):
  rows=[]
  for t in 'LR':
   A,K=anon37(t)
   p=[tuple('20' if i>=40 else ('10' if i%2==0 else '02'))for i in range(45)]
   TXT=''.join(f'{j:02}\t'+'\t'.join((p[i] if not c or r==0 else ('?','?')if r==1 else p[i][::-1])[::1-2*fl])+'\n'for j,i,c,fl in K)
   table,rr=unflip(t,TXT)
   assert list(map(table.get,range(45)))==p
   assert 0<rr[4]<=8
   rows.append(TXT)
  S,D,Z=votes37(rows)
  assert all(S['QC'].values())==(r==0)
  assert sum(z==1 for z in D['J'])==25
  out.append(S)
 for n in range(10):
  for q in range(n+1):
   for p in range(n-q+1):
    v=[0]*q+[-1]*(n-p-q)+[1]*p
    k=sum(sum(a*b for a,b in zip(v,r))>=sum(v)for r in itertools.product((-1,1),repeat=n))
    assert upper37(v)[4]==k
    inp.append(k)
 assert scoreDir(['1','1'])==0 and scoreDir(['?','?'])is None
 return [len(inp),h37(st37([inp,out]))]
def pre37():
 for p,s in FILES37.values():assert h37((R/p).read_bytes())==s
 result={'toy':toy37(),'anon':{t:[h37(st37(T))for T in anon37(t)]for t in 'LR'}}
 return result
def obs37(ts,pre):
 assert pre37()==pre
 A,base,ctrl=pairs37()
 H=heads37()
 S,D,faces=votes37(ts)
 use0=all(S['QC'].values());obj={'shape':S}
 find={}
 faces0=[f for pair in base for f in pair]
 groups=[[('f'+w)for w in group.split()]for group in GRP]
 pub=[[117,117,87,350,87,612],[0,0,22,427,270,607],[0,56,28,333,111,667],[80,107,27,134,187,348]]
 for ed,(path,sha)in FILES37.items():
  cnt=parse37k(set(faces0+sum(groups,[])),path)
  for mode in ('ABS'if ed=='Re'else 'S'):
   m=ed+mode
   find[m]={}
   for f in sorted(set(faces0+sum(groups,[]))):
    C=cnt[mode,f]
    find[m][f]=[C.total(),*(C[a]for a in fam),sum(v for w,v in C.items()if 'chol'in w)]
 if True:
  aux={}
  for m in ('ReA','ReB','ReS'):
   q=[]
   for u in groups:q.append([sum(row)for row in zip(*(find[m][f]for f in u))])
   aux[m]=[q,sum(abs(a*10000-b*y[0])*2<y[0] for x,y in zip(pub,q)for a,b in zip(y[1:],x)),[find[m][f][:2]for f in ('f9v','f14v')]]
  obj['source']=aux
 obj['frozen_data_sha']=h37(st37(find))
 agg={};gate={};detail={}
 for m,z in sorted(find.items()):
  for t,row in D.items():
   for k,I in (('O',[1]),('T',[1,2,3]),('J',[4,5]),('C',[2]),('A',[3]),('H',[4]),('S',[5])):
    vals=[];absent=0;qs={};raw=[]
    for (x,y),sg in zip(base,row[:40]):
     if not sg:continue
     a,b=z[x],z[y];qa=H[x]['Q']
     if not a[0] or not b[0]:absent+=1;continue
     v=sgn(sum(a[i]for i in I)*b[0]-sum(b[i]for i in I)*a[0])*sg*(-1 if k=='J'else 1)
     vals.append(v);qs[qa]=qs.get(qa,0)+v;raw.append([x,v])
    agg[m+t+k]=upper37(vals)+[absent,{q:sum(vals)-v for q,v in sorted(qs.items())},h37(st37(raw))]
  ct=Counter()
  for f,u in zip(faces0,faces):
   ct[u+':n']+=1;ct[u+':nO']+=bool(z[f][1]);ct[u+':O']+=z[f][1];ct[u+':T']+=sum(z[f][1:4]);ct[u+':sum']+=z[f][0]
  detail[m]=dict(ct)
 for k in 'OT':
  a=agg['ReAJ'+k]
  gate[k]=[use0,a[0]+a[2]>=8,200*a[4]<=a[5],bool(a[7])and min(a[7].values())>0,all(agg[m+'J'+k][3]>0 for m in find if m!='ReA')]
 exceptions=[]
 for f,p in zip(faces0,faces):
  if p=='0'and find['ReA'][f][1]and find['ReS'][f][1]and any(find[e+'S'][f][1]for e in ['ZL','IT','RF']):exceptions.append(f)
 obj.update({'rows':agg,'by_class':detail,'gates':gate,'exceptions':exceptions,'exclusive_counter':use0 and faces.count('0')>=10 and bool(exceptions)})
 return obj

pre=pre37()
assert pre==json.loads('{"anon":{"L":["16af2ce2f3a86ebf730a16dbf890c56e3038545d1fd88d4d7bf89f84f2119b0d","d2d695c6b20855c605f076f3af7658a762079e8065588cb8a48ab22682c5c119"],"R":["acd8174acb862650dfac64a727c8e92c620fb6b7942ad5cac3d5349b44e3946e","d840ba61570b2d1b591e6043a0d73940d18aec36340a44beb23c889950ac48ba"]},"toy":[220,"9cc32bb89c12c2ff7c3dedc946f6079bd92fd41d7278bcfb4bed2470182f62f8"]}')
if len(sys.argv)==3:
 dummy=''.join(f'{i:02}\t?\t?\n'for i in range(1,54))
 z=obs37([dummy,dummy],pre)
 print(st37({'pre':pre,'source':z['source'],'frozen_data_sha':z['frozen_data_sha']}),end='')
elif len(sys.argv)==4:
 t=sys.argv[3];assert t in ('L','R')
 print(st37(anon37(t)[0]),end='')
else:
 print(st37(obs37([Path(p).read_text('ascii')for p in sys.argv[3:]],pre)),end='')
