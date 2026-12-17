"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c127-distance/distance.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="e6bae433ffacd0d33747008108231b39db87e157e08234e9bb86f287b39203f3"
spec=importlib.util.spec_from_file_location("_verified132prev",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp,digest,ser,tags=prev.fp,prev.digest,prev.ser,prev.tags
PRE127={"IT":[6930,362,0,15,5,"39c82cb8dfe82e23a1f4ae59e87069a2599f005eb2d1fe458af31e0c01379d1c","083afb27196d7480f99f889ea8b4950e240f837eb3bddd8ac1fa6300ded0715e","b59c77cdc817bd805c694f2bf323b2a913d3b35338217121b57c9265b05fd446"],"P":[1,361,0,15,5,"5806279960c90fd28cda076f4989deef32a967cff0fa40c036eac4a360bf2b68","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","9669e8a336f9188916832526dfba9f0e21ad72e7bf9a7c70171d41c88115cd93"],"RF":[6937,361,0,15,5,"c71585b239f956d1f20ef8ae619aea42538b34660b7944b519b69f7a719624bc","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","1d50c56b0b8c0e37ba1b791a57ce678e844b9c28dbc0f294f5430ad69b42c058"],"ZL":[6937,361,0,15,5,"35b9d81b4277c9aa81a3bdcdc8375dd23a225647e73fcde84fe57c419898acff","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","36232c9570da1258b8603437e137d656a4c7255308ee81857407b10340b95089"]}

from itertools import product
import random,re
H132='b03daaf9d69389f29154d695044adb19c262fc8f825dd1ba4ee69cccd020b497'
Y132={'F':'1e9ddc29542008adf7b564190b9d8144392223bb8bb6ad876bd78bdb5fe431a5','S':'3988dffb1c81b2a39ea64878edc5a3d4bc2896caca1d341cc84fa787976ffbd1'}
GAPS132={'F':[18,12,34,10,41],'S':[17,12,34,14,53]}
TOK132={'F':['kaiin','chedy','chedy','kaiin'],'S':['laiin','chedy','chedy','raiin']}
TARGET132={'F':('f107v',20),'S':('f116r',4)}
HSEG132=[4,2,6,2,7]
def words132(s,side,kind):
 s=s.replace('<->','.').replace('<~>','.')
 s=re.sub('<[^>]*>','',s)
 while '['in s:
  s,n=re.subn(r'\[([^\[\]]*)\]',lambda k:k[1].split(':')[0 if side=='L' else -1],s)
  assert n
 assert ']'not in s
 s=re.sub(r"@[0-9]{3};|\?|'",'#',s)
 assert '@'not in s
 s=s.replace(',','.' if kind=='C'else'')
 return re.findall('[a-z#]+',re.sub('[^a-z#.]','',s))
def change132(s,q):
 for action in {'X':'QR','Y':'RQ','N':'','R':'R','Q':'Q'}[q]:
  if action=='Q':s=s.replace('qo','')
  else:s=re.sub('ir|is|m','iin',s)
 return s
def anchored132(s,c):
 stops=[];i=0
 for b,t in zip(GAPS132[c],TOK132[c]):
  i+=b
  if s[i:i+len(t)]!=t:return []
  stops.append((i,i+len(t)));i+=len(t)
 return stops if len(s)==i+GAPS132[c][-1]else[]
def pre132(raw,h,f,s):
 assert digest(h.encode())==H132 and [len(x)for x in re.split('[主气]',h)]==HSEG132
 assert ''.join(re.findall('[主气]',h))=='主气气主'
 y={'F':f,'S':s}
 assert all(digest(z.encode())==Y132[k]and len(anchored132(z,k))==4 for k,z in y.items())
 book,_=prev.prev.replayB(raw)
 model={};pre={};proof=[]
 for v in tags:
  orig={}
  for row in raw[v].splitlines():
   match=re.fullmatch(rb'<(f\d+[rv])\.(\d+),(.P0)>(.*)',row)
   if match:
    page,n,k,text=match.groups()
    orig[page.decode(),int(n)]=text.decode('ascii')
  a=[]
  for page,lines in book[v+'L0']:
   for i,j,t in prev.prev.bseg(lines):
    a.append([page,[p for p,w in lines[i:j]],len(t),t.count('#'),prev.marks127(t)])
  assert fp(a)==PRE127[v][-1];proof.append(fp(a))
  for c,side,kind,q in product('FS','LR','JDC','NQRXY'):
   full=[];deck=[]
   for page,lines in book[v+side+'0']:
    if page!=TARGET132[c][0]:continue
    for i,j,t in prev.prev.bseg(lines):
     if lines[i][0]!=TARGET132[c][1]:continue
     ns=[u for u,_ in lines[i:j]]
     if kind=='J':z=change132(t,q);lens=[]
     else:
      words=[]
      for u,rawrow in lines[i:j]:
       w=words132(orig[page,u],side,kind)
       assert ''.join(w)==rawrow
       words.extend(w)
      assert ''.join(words)==t
      output=[z for r in words if (z:=change132(r,q))]
      z=''.join(output)
      lens=list(map(len,output))
     full.append([ns,len(z),z.count('#'),digest(z.encode()),lens])
     deck.append((z,tuple(lens)))
   assert 0<len(deck)<=7
   key=c+v+side+kind+q
   model[key]=deck;pre[key]=fp(full)
 assert len(pre)==180
 return (model,y),[H132,Y132['F'],Y132['S'],proof,pre]
def distance132(a,b,loose):
 r=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  p=[i]
  for j,y in enumerate(b):
   p.append(min(p[-1]+1,r[j+1]+1,r[j]+int(x!=y and(not loose or x!='#'and y!='#'))))
  r=p
 return r[-1]
def single132(y,c,z,lens,cache):
 if (c,z)not in cache:
  d=distance132(y,z,False)
  o=distance132(y,z,True)if '#'in y or '#'in z else d
  assert 0<=o<=d and (not d)==(z==y)
  cache[c,z]=(d,o)
 d,o=cache[c,z]
 edges=anchored132(z,c);b=m=a=-1
 if edges and lens:
  cuts={};start=0
  for i,L in enumerate(lens):
   cuts[start,start+L]=i;start+=L
  assert start==len(z)
  b=sum(interval in cuts for interval in edges)
  if b==4:
   idx=[cuts[e]for e in edges]
   gaps=[u-v-1 for u,v in zip(idx+[len(lens)],[-1]+idx)]
   m=sum(x==k for x,k in zip(gaps,HSEG132))
   a=sum(abs(x-k)for x,k in zip(gaps,HSEG132))
   assert sum(gaps)+4==len(lens)
 return [d,o,int(bool(edges)),len(lens)if lens else -1,b,m,a]
def score132(model,y):
 out={};cache={}
 for key,cases in model.items():
  c=key[0]
  rows=[single132(y[c],c,z,l,cache)for z,l in cases]
  d,o,p,n,b,m,a=map(list,zip(*rows))
  out[key]=[fp(rows),len(rows),min(d),d.count(0),min(o),o.count(0),sum(p),b.count(4),m.count(5),sum(t and k==25 for t,k in zip(p,n)),max(b),max(m),min((k for k in a if k>=0),default=-1)]
 return out
def toys132():
 test=" <%>qo,<->x{w}.?@217;[xy:zz]<~>m' "
 assert words132(test,'L','D')==['qo','xw','##xy','m#']
 assert words132(test,'R','C')==['qo','xw','##zz','m#']
 assert words132('a,b','L','D')==['ab']and words132('a,b','L','C')==['a','b']
 assert change132('iqorm','X')=='iiniin' and change132('iqorm','Y')=='iriin'
 def visit(a,b,lo):
  if not a or not b:return len(a)+len(b)
  return min(1+visit(a[1:],b,lo),1+visit(a,b[1:],lo),int(a[0]!=b[0]and(not lo or '#'not in (a[0],b[0])))+visit(a[1:],b[1:],lo))
 alphabet=['']+[''.join(u)for width in range(1,4)for u in product('ab#',repeat=width)]
 n=0
 for a,b,l in product(alphabet,alphabet,[0,1]):
  assert distance132(a,b,l)==visit(a,b,l)
  n+=1
 for c in 'FS':
  y='';b=[]
  for e,w,h in zip(GAPS132[c],TOK132[c]+[''],HSEG132):
   y+='x'*e+w;b+=[1]*(h-1)+[e-h+1]+([len(w)]if w else [])
  assert single132(y,c,y,b,{})==[0,0,1,25,4,5,0]
  assert single132(y,c,y,[1]*len(y),{})[4:]==[0,-1,-1]
  assert single132(y,c,y,[],{})==[0,0,1,-1,-1,-1,-1]
  assert single132(y,c,y+'x',[],{})[:3]==[1,1,0]
 return n

def audit132(p,s):
 assert fp(p)=='a05b8361a70b537cf42d2b41c66c7601e9917925c33f0025bd6f80c98716146e'
 assert fp(s)=='96b855be3653b2154fa9801941c7f20cf10ad93d61bb8e5db66a5085ce7bea8d'
 assert p[:3]==[H132,Y132['F'],Y132['S']] and p[3]==[PRE127[v][-1]for v in tags]
 assert set(p[4])==set(s) and len(s)==180
 for name,(sha,n,d,dz,o,oz,eq,b,m,w,bmax,mmax,amin) in s.items():
  assert len(sha)==64 and n==7
  assert 0<=o<=d and 0<=dz<=oz<=n and (o==0)==(oz>0)and(d==0)==(dz>0)
  assert n>=eq>=b>=m>=0 and eq>=w>=m and eq>=dz
  if name[-2]=='J'or not eq:assert bmax==mmax==amin==-1
  else:assert 0<=bmax<=4 and (b>0)==(bmax==4)
  if not b:assert mmax==amin==-1
 assert sum(s[k][3]for k in s if k[0]=='F')==24
 assert not any(s[k][6]for k in s if k[0]=='S')
 assert [s['F'+v+'LJX'][2]for v in tags]==[0,1,0]
 assert [s['S'+v+'LJX'][2]for v in tags]==[3,5,5]
 assert max(t[10]for t in s.values())==1
def main():
 assert toys132()==3200
 if sys.argv[1:]==['--toys']:
  print('Exhaustive short edits and split tests passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit132(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All 180 configurations verified.');return
 assert len(sys.argv)==3,'use FOXM_LINES IVTFF_DIR'
 h,f,q=[t.strip()for t in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()if t.strip()]
 raw={v:(Path(sys.argv[2])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 args,z=pre132(raw,h,f,q)
 assert z==p and pre132(raw,h,f,q)==(args,p)
 assert score132(*args)==s
 print('Positions and all candidate scores reproduced.')
if __name__=='__main__':main()
