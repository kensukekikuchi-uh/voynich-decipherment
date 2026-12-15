"""Consecutive row test. Transparent bounds; no scanned text merged across unsafe areas."""
from pathlib import Path
import re,sys,hashlib,json,itertools,os,unicodedata,tarfile
from functools import lru_cache
from collections import Counter,defaultdict
from xml.etree import ElementTree as ET
from dataclasses import dataclass
P=Path(__file__).resolve().parent;F=P.parent/'round5-face-repeat';U=P.parent/'round2-units'
sys.path[:0]=[str(F),str(U)]
import triples,ink,prepare
from triples import C
import numpy as np
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'before.md')=='1365d82cebc7550426100d9526dd9d24dcb628ed027cce855275317af75f8612'
assert sha(F/'triples.py')=='b513f6b9ef4b51aefe80c39a21bdca6f37f382b3cbd4363bea831c904684dc3d'
assert sha(U/'ink.py')=='a9ccd5a67b3548350e65a3aa18b24ba0d575300b85fd1bdb2b84a43eacf0aa84'
XML={'F001':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9','F069':'d001f8254afc7e6a85460a3b786a2da93b8b2ada009b89abc3fbcaf6a631fa42','F219':'8246b02ef71c881448be149c007772cf2dc188e9373146c439f8a09fc36cece2','F167':triples.HASH['F167.xml']}
V={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
SIZE=13
def exml():
 for name,h in XML.items():
  if name=='F167':continue
  if not (C/(name+'.xml')).is_file():break
 else:return
 C.mkdir(parents=True,exist_ok=True)
 with tarfile.open(triples.source('ReF.tgz'),'r:gz')as z:
  for f in z:
   name=Path(f.name)
   if f.isfile() and name.suffix=='.xml'and name.stem in XML and name.stem!='F167':
    b=z.extractfile(f).read();assert triples.sha(b)==XML[name.stem]
    p=C/name.name
    if not p.exists():
     with p.open('xb')as g:g.write(b)
def gl(w):
 if not w:return ()
 a=[]
 for c in unicodedata.normalize('NFC',w):
  cat=unicodedata.category(c)[0]
  if cat=='L':a.append(c)
  elif cat=='M'and a:a[-1]+=c
  else:return ()
 return tuple(a)
@dataclass
class Row:
 loc:str; key:tuple; para:int; group:tuple; words:list; ed:list
 @property
 def f(self):return self.key[0]
 @property
 def n(self):return self.key[-1]
 def same(self,v):return self.key[:-1]==v.key[:-1]and self.para==v.para and self.group==v.group
@dataclass
class Run:
 row:Row;glyph:tuple;cut:frozenset;wp:tuple;ann:tuple
def runs(row):
 i=0
 while i<len(row.words):
  if not row.words[i]:i+=1;continue
  j=i;a=[];t=[];p={0};q=[]
  while j<len(row.words)and row.words[j]:
   w=row.words[j];t.extend(w);a.extend((j+1,b)for b in range(len(w)))
   p.add(len(t));q.extend([row.ed[j]]*len(w));j+=1
  yield Run(row,tuple(t),frozenset(p),tuple(a),tuple(q))
  i=j
def voypages(ed):
 d=triples.meta();excluded=Counter();rows=[];prev=None
 for l in triples.source(V[ed]).read_text('latin1').splitlines():
  m=re.match(r'^<(f(\d+)([rv])\.(\d+)),.P0>\s*(.*)$',l)
  if not m:continue
  loc,f,s,n,v=m.groups();f=int(f);n=int(n)
  if (f,s)not in d:excluded['outside_ranges']+=1;continue
  if f in (10,108)or 75<=f<=84:excluded['known_leaves_and_Q13']+=1;continue
  q,illus,lang,h,b=d[f,s]
  if prev!=(f,s):para=0;prior_end=False;hand=h;prev=f,s
  if '<%>'in v or prior_end:para+=1
  prior_end='<$>'in v
  if g:=re.search(r'<@H=(.)>',v):hand=g[1]
  if hand not in '12345':excluded['unclear_hand']+=1;continue
  text=re.sub(r'<![^>]*>|<%>|<\$>|<@H=.>','',v)
  words=[tuple(x)if re.fullmatch('[a-z]+',x)else ()for x in text.strip().split('.')]
  rows.append(Row(loc,(f,s,'',n),para,(illus,lang,hand),words,list(range(len(words)))))
 return rows,dict(excluded)
def refr(name):
 exml();p=triples.source('F167.xml')if name=='F167'else C/(name+'.xml');assert sha(p)==XML[name]
 z=ET.parse(p).getroot();refs={};data=[]
 for t in z.findall('token'):
  for word in t.findall('tok_dipl'):
   refs[word.get('id')]=len(data);data.append((gl(word.get('utf')),t.get('id')))
 rows=[];last=-1
 for v in z.find('layoutinfo'):
  if v.tag=='page':f=int(v.get('no'));s=v.get('side')
  if v.tag=='column':col=v.get('name','')
  if v.tag=='line':
   q=v.get('range').split('..');a=refs[q[0]];b=refs[q[-1]]
   assert a==last+1 and a<=b,(name,last,a,b);last=b
   n=int(v.get('name'));words,ed=zip(*data[a:b+1])
   rows.append(Row(f'f{f}{s}{col}.{n}',(f,s,col,n),0,(name,),list(words),list(ed)))
 assert last==len(data)-1
 return rows,{}
def window(r,s,e):
 cs=sorted(i-s for i in r.cut if s<i<e)
 return dict(loc=r.row.loc,key=r.row.key,first=r.wp[s],last=r.wp[e-1],cuts=cs,begin=r.wp[s]==(1,0),
         editor_joint=[i for i in cs if r.ann[i+s-1]==r.ann[i+s]],ends=[s in r.cut,e in r.cut])
def pairidx(rows):
 bins=defaultdict(list);available=Counter();pool={};observed=Counter()
 for row in sorted(rows,key=lambda x:x.key):
  assert row.key not in pool,row.key
  for run in runs(row):
   t=run.glyph
   if len(t)<SIZE:continue
   pool[row.key]=row
   for i in range(len(t)-SIZE+1):bins[row.group,t[i:i+SIZE]].append((run,i))
 for k,r in pool.items():
  for off in range(1,6):
   nextk=k[:-1]+(k[-1]+off,)
   if nextk in pool and r.same(pool[nextk]):available[off]+=1
 best={}
 for group in bins.values():
  if len(group)<2:continue
  for (a,i),(b,j) in itertools.combinations(group,2):
   A=a.row;B=b.row
   if A.key==B.key:continue
   if i*j and a.glyph[i-1]==b.glyph[j-1]:continue
   if A.same(B)and 1<=B.n-A.n<=5:d=B.n-A.n
   elif A.f!=B.f:d=0
   else:continue
   m=SIZE
   while i+m<len(a.glyph)and j+m<len(b.glyph)and a.glyph[i+m]==b.glyph[j+m]:m+=1
   common=sorted(k-i for k in a.cut if i<=k<=i+m and j+k-i in b.cut)
   for mode,s,e in [('any',0,m),('whole',common[0],common[-1])if common else ('whole',0,0)]:
    if e-s<SIZE:continue
    r=window(a,i+s,i+e);v=window(b,j+s,j+e)
    delta=sorted(set(r['cuts'])^set(v['cuts']))
    dim=('lag'+str(d)if d else 'other')+'_'+mode+('_vary'if delta else'_same')
    k=dim,A.key,B.key;ordering=(-(e-s),r['first'],v['first'])
    if k in best and ordering>=best[k][0]:continue
    item=dict(left=r,right=v,delta=delta,letters=''.join(a.glyph[i+s:i+e]),n=e-s,lag=d,mode=mode)
    best[k]=ordering,item
 found=defaultdict(list)
 for (dim,a,b),(order,it)in sorted(best.items()):found[dim].append(it)
 counts={k:dict(pairs=len(arr),leafs=len({z[w]['key'][0]for z in arr for w in ('left','right')}),
     maxlen=max(z['n']for z in arr),starts=sum(z['left']['begin']or z['right']['begin']for z in arr))for k,arr in found.items()}
 return dict(rows=len(rows),evaluable_rows=len(pool),opportunities=dict(available),counts=counts),found
def corroborate(rows,wanted,one):
 r=rows.get(one['loc'])
 if not r:return dict(unique=False)
 many=[]
 for a in runs(r):
  n=len(wanted)
  for i in range(len(a.glyph)-n+1):
   if ''.join(a.glyph[i:i+n])==wanted:many.append(window(a,i,i+n))
 return dict(unique=len(many)==1,samecuts=len(many)==1 and many[0]['cuts']==one['cuts'] and many[0]['ends']==one['ends'],n=len(many))
def select(found,same=False):
 e='_same'if same else'_vary'
 cond=[['lag1_whole'],['lag'+str(i)+'_whole'for i in range(2,6)],['other_whole'],['lag1_any'],['other_any']]
 if same:cond=cond[:1]
 for n,k in enumerate(cond):
  arr=sorted([p for u in k for p in found[u+e]],key=lambda a:(a['left']['key'],a['right']['key'],a['left']['first'],a['right']['first']))
  yield n+1,arr
def inkmock():
 from scipy import ndimage
 def bars(gaps,offset):
  y,x=np.mgrid[:100,:600];m=np.zeros(y.shape,dtype=bool);cur=offset;cx=[]
  for w in [*gaps,0]:
   m[34:67,cur:cur+10]=True;cx.append(cur+4.5);cur+=w+10
  raw=np.where(m,60,225).astype('uint8');Y,X=np.nonzero(m)
  x0,h,dice,g=ink.measure_line(X,Y,raw)
  vals=np.asarray([ink.probe(g[z],np.array(cx)-x0,h)[:,0]for z in ('light','raw','dark')])
  return dict(cx=cx,h=h,dice=dice,cutoff=np.round(vals[:,1],6).tolist(),control=np.round(vals[:,6],6).tolist())
 def xpos(a,b):
  x,y=a['cx'][0],a['cx'][-1];u,v=b['cx'][0],b['cx'][-1]
  return abs(x+y-u-v)*.5<=a['h']+b['h'] and min(y,v)-max(x,u)>=.75*min(y-x,v-u)
 z=[bars([4,n,4,4,4,4,24,4,4,4,4,4],30)for n in (4,14,24)]
 assert max(z[0]['cutoff'])<.525 and min(z[2]['cutoff'])>=.75
 assert all(.525<=v<.75 for v in z[1]['cutoff'])and min(z[0]['control'])>=.75
 assert xpos(z[0],z[2])and not xpos(z[0],bars([4,24,4,4,4,4,24,4,4,4,4,4],130))
 def row(i,words):return Row('f1r.'+str(i),(1,'r','',i),0,('T',),list(map(tuple,words.split())),list(range(len(words.split()))))
 r=row(1,'abcdefg hijklm');u=row(2,'ab cdefg hijklm');v=row(2,'ab cdXfg hijklm')
 assert pairidx([r,u])[1]['lag1_whole_vary'][0]['delta']==[2]
 assert not pairidx([r,v])[1]['lag1_whole_vary']
 return z
def runall():
 out={'geometric':inkmock()}
 for name in ['ZL','IT','F219','F069','F001','F167']:
  rows,loss=voypages(name)if name in V else refr(name)
  summary,found=pairidx(rows);d=out[name]=dict(summary=summary,excluded=loss)
  print(name,summary['rows'],summary['opportunities'],{k:u['pairs']for k,u in summary['counts'].items()},flush=True)
  if name in V:
   d['pairs']=dict(found);d['budget']={}
   if name=='ZL':
    others={r.loc:r for r in voypages('IT')[0]}
    for label,same in [('vary',False),('same',True)]:
     for no,a in select(found,same):
      for p in a[:3]:p['IT']={side:corroborate(others,p['letters'],p[side])for side in ('left','right')}
      d['budget'][f'{label}{no}']=a[:3]
      print(label,no,len(a),[(p['left']['loc'],p['right']['loc'],p['letters'],p['delta'])for p in a[:3]],flush=True)
  else:
   for same in (False,True):
    chosen=next((a[0]for key,a in select(found,same)if a),None)
    if not chosen and same:
     chosen=next((lst[0]for dim,lst in sorted(found.items())if dim.endswith('_whole_same')and lst),None)
    if chosen:
     d['example']=chosen
     print(name,chosen['left']['loc'],chosen['right']['loc'],chosen['letters'],chosen['delta'])
     break
 s=json.dumps(out,sort_keys=True,ensure_ascii=False,indent=1)+'\n';path=P/'results.json'
 if '--make'in sys.argv:path.write_text(s)
 else:assert path.read_text()==s
if __name__=='__main__':runall()
