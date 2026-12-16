"""C103-B | Page allocations and minimum unmatched catalogue stars."""
from pathlib import Path
import re, sys, json, hashlib, gzip, bisect, random
from collections import defaultdict, Counter
from itertools import product
assert __debug__
def digest(x):
 return hashlib.sha256(x).hexdigest()
def ser(x):
 return (json.dumps(x,separators=(',',':'),ensure_ascii=True,sort_keys=True)+'\n').encode('ascii')
def fp(x):return digest(ser(x))



from lxml import html
def han(s):
 return ''.join(re.findall(r'[\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\U00030000-\U000323af]',s))
REVISION=2490492
DISPLAY='7969837a28dff403aafe52ccf61cf054a7db9370e65e2c11bfbea4444d787905'
HEADS='ddb0d98bd1ce6b9fe8a4b57c3975d0fa2c8ea21122883ed98550ec548da9c791'
def wsrows(raw,dis,hh,rev):
 s=raw.decode('utf8')
 ids=re.findall(r'"wgRevisionId"\s*:\s*(\d+)',s)
 assert ids and set(map(int,ids))=={rev}
 doc=html.fromstring(raw,parser=html.HTMLParser(encoding='utf-8'))
 choices=[x for x in doc.iter()if isinstance(x.tag,str) and 'mw-parser-output'in (x.get('class')or '').split()]
 main=max(choices,key=lambda x:len(x.findall('p')))
 sections=['上經','中經','下經'];records=[];entries=[];title=[];name=None
 def string(x):return ' '.join(''.join(x.itertext()).split())
 for el in main:
  if el.tag=='div' and el.get('class','').startswith('mw-heading'):
   el=el[0]
  if el.tag=='p':
   label=el.find('b');para=string(el);records.append(['p',para])
   if label is None or(el.text or '').strip():continue
   tag=string(label);title.append([name,tag])
   val=han(para);h=han(tag)
   assert val.startswith(h)
   v=sections.index(name)+1
   j=sum(a[0]==v for a in entries)+1
   entries.append([v,j,tag,val,val[len(h):]])
  elif el.tag in ['h%d'%k for k in range(1,7)]:
   t=string(el)
   records.append([el.tag,t])
   if el.tag=='h2':name=t
 assert fp(records)==dis and fp(title)==hh
 return entries
def rows(ws):
 g={};r={}
 for name,k in [('W0',4),('W1',3)]:
  y=[[e[0],e[1],e[k]]for e in ws]
  g[name]=y
  r[name]=[[sum(1 for v,i,s in y if v==z)for z in range(1,4)],fp([t[:2]for t in y]),fp(y)]
 return g,r
def prep(data):
 ws=wsrows(data,DISPLAY,HEADS,REVISION)
 assert [e[:2] for e in ws if e[2]=='丹雄雞']==[[1,110]]
 g,r=rows(ws)
 assert all(a[0]==[117,120,122]for a in r.values())
 return g,r
def stats(items):
 seq=[]
 for v,i,s in items:
  m=[j for j,k in enumerate(s)if k=='主']
  t=[j for j in m if s[j+1:j+2]=='治']
  seq.append([v,i,len(s),m,t])
 lens=[q[2]for q in seq];top=max(lens)
 def hist(j):
  z=Counter(len(q[j])for q in seq)
  return [z[i] for i in range(max(z)+1)]
 hs=[hist(j)for j in (3,4)]
 fo=[]
 for v,i,n,m,t in seq:
  if v==1 and i==110:fo=[n,len(m),len(t),sum(l>n for l in lens),lens.count(n)]
 return [len(seq),sum(lens),top,lens.count(top)]+[sum(i*n for i,n in enumerate(h)) for h in hs]+[len(seq)-h[0]for h in hs]+[len(h)-1 for h in hs]+hs+[fo,fp(seq)]
def measures(g):
 return {lab:[stats([z for z in bag if i==0 or i==z[0]])for i in (1,2,3,0)]for lab,bag in g.items()}
def toy():
 r='<html><script>"wgRevisionId":11</script><!-- literal --><div class="mw-parser-output"><p>初</p><div class="mw-heading X"><h2>上經</h2></div><p>一<b>二</b></p><p> <b>甲主</b>治。<b>主</b>𠀀</p><h2>中經</h2><p><b>乙</b>文</p></div></html>'.encode()
 a=fp([['p','初'],['h2','上經'],['p','一二'],['p','甲主治。主𠀀'],['h2','中經'],['p','乙文']])
 b=fp([['上經','甲主'],['中經','乙']])
 ws=wsrows(r,a,b,11)
 assert ws==[[1,1,'甲主','甲主治主𠀀','治主𠀀'],[2,1,'乙','乙文','文']]
 g,pr=rows(ws);assert stats(g['W1'])[4:6]==[2,1]and stats(g['W0'])[4:6]==[1,0]
 assert stats([[1,110,'主治'],[2,12,'一主'],[3,5,'甲']])[:13]==[3,5,2,2,2,1,2,1,1,1,[1,2],[2,1],[2,1,1,0,2]]
 assert stats([[2,1,'']])[10:13]==[[1],[1],[]]
 for x,y,z in ((a,b,21),(b,b,11),(a,a,11)):
  try: wsrows(r,x,y,z)
  except AssertionError:pass
  else:raise AssertionError('changed source')
 return True
tags=['ZL','IT','RF']
input99={"IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","RF":"eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2","ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
meta={"IT":[1063,"8059579a41eb86a0aae22648930f6a4bd0072f7ea257ba339c5f6edc76f58a01",{"*P0":2,"+P0":1034,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"<$>":287,"<%>":287,"<->":2,"other":2},{" ":4459,".":9409,"?":12},[0,0,0,0,0,1,1,1,0,0]],"RF":[1064,"a4feeaaa726a460d3b117c70c5fba978993770e4603f9acf4fba51505e256818",{"*P0":2,"+P0":1035,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"other":2},{" ":4463,",":193,".":9334,"?":17},[0,0,0,0,0,0,0,0,23,23]],"ZL":[1064,"32ca538f37020797a23c98b1e98e45f49298883ce656bbc5946ce31894842097",{"*P0":2,"+P0":1035,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"<$>":283,"<%>":283,"other":8},{" ":4463,"'":17,",":784,".":8829,"0":4,"1":11,"2":5,"4":1,"5":5,"6":5,"7":4,"8":7,"9":3,":":153,";":15,"?":71,"@":15,"[":153,"]":153,"{":72,"}":72},[0,0,0,0,0,0,1,0,0,0]]}
def pieces(v,side):
 x=re.sub(r"<[^>]*>","",v)
 while '[' in x:
  x,n=re.subn(r'\[([^\[\]]*)\]',lambda z:z[1].split(':')[0 if side=='L' else -1],x)
  assert n
 assert ']'not in x
 x=re.sub(r"@[0-9]{3};|\?|'",'#',x)
 assert '@'not in x
 return re.sub('[^a-z#]','',x)

def extract(src):
 pages=['f%d%s'%(i,j)for i in range(103,117) if i not in (109,110)for j in 'rv'if i<116 or j=='r']
 assert len(pages)==23
 ret={}
 for tag,data in src.items():
  assert digest(data)==input99[tag]
  body={}
  for ln in data.splitlines():
   m=re.fullmatch(rb'<(f\d+[rv])\.(\d+),(.P[0cr])>(.*)',ln)
   if m is None:continue
   p,n,k,x=[v.decode('ascii')for v in m.groups()];n=int(n)
   if p not in pages or (p=='f116r' and n>30): continue
   pair=(p,n)
   assert pair not in body
   body[pair]=(k,x.count('<%>'),x.count('<$>'),pieces(x,'L'),pieces(x,'R'))
  assert fp([[p,n,*u[:3]]for(p,n),u in body.items()])==meta[tag][1]
  ret[tag]=body
 return ret

def blocks(code,target,body,keep):
 raw=target if code=='F'else body[{'Z':'ZL','I':'IT'}[code]]
 items=[];current=None
 for (p,n),(k,s,e,_,_)in raw.items():
  if code=='F':
   if not items or items[-1][0]!=p:items.append([p,[]])
   current=items[-1]
  elif s:
   assert current is None and s==1
   current=[p,[]]
   items.append(current)
  assert current is not None and current[0]==p
  if keep=='A'or k.endswith('P0'):current[1].append(n)
  if code!='F'and e:
   assert e==1
   current=None
 assert code=='F'or current is None
 return [(p,ns)for p,ns in items if ns]
def makePositions(body):
 out={};m={}
 for tag,side,code,keep in product(tags,'LR','ZIF','0A'):
  name=tag+side+code+keep;y=body[tag];z=3+(side=='R')
  groups=blocks(code,y,body,keep)
  a=[[p,ns,''.join(y[p,n][z]for n in ns)] for p,ns in groups if all((p,n)in y for n in ns)]
  out[name]=a
  m[name]=[len(groups),len(groups)-len(a),len(a),sum(len(ns)for p,ns,x in a),sum(len(x)for p,ns,x in a),sum(x.count('#')for p,ns,x in a),fp(a)]
 return out,m

figure='e4dfb716e6c41c89ecfaa9d3ca36aaefe2fa90787a0d6669606800ee333d8aad'
coord=[[8,118,153,204,275],[47,134],[228]]
def marks(x):
 return [len(x)]+[[u.start()for u in re.finditer('(?='+w+')',x)]for w in ('daiin','dair','laiin')]
def profile(a):
 measured=[marks(x)for _,_,x in a]
 f=[[len(t)for t in q[1:]]for q in measured];tot=[sum(t)for t in zip(*f)];j=[sum(t)for t in f]
 longest=max(t[0]for t in measured)
 target=[(r,x)for r,(p,ns,x) in zip(measured,a)if p=='f105v'and ns[0]==32]
 assert len(target)<=1
 base=tot+[sum(tot),sum(t[0]>0 for t in f),sum(i>0 for i in j),max(t[0]for t in f),max(j),longest,sum(q[0]==longest for q in measured)]
 if not target:return base+[0,0,-1,0,0,0,fp(measured)]
 r,x=target[0]
 return base+[1,int(r[0]==longest),r[0],int(r[1]==coord[0]),int(r[1:]==coord),int(digest(x.encode())==figure),fp(measured)]
def at32(y,z):
 x='';checked=[];hits=[[]for _ in range(4)]
 for c in range(1,8):
  key='f105v',31+c
  if key not in y:break
  x+=y[key][z];q=marks(x);checked.append(q)
  for k,ok in enumerate([q[0]==361,q[1]==coord[0],q[1:]==coord,digest(x.encode())==figure]):
   if ok:hits[k].append(c)
 return [len(checked),[q[0]for q in checked],*hits,fp(checked)]
def evaluate(body,a):
 return [{n:profile(g)for n,g in a.items()},{tag+c:at32(y,z)for tag,y in body.items()for z,c in enumerate('LR',3)}]
def toysB():
 assert pieces(" <%>[xy:ad:a]@123;?'{c}<-><$>",'L')=='xy###c'
 assert pieces(" <%>[xy:ad:a]@123;?'{c}<-><$>",'R')=='a###c'
 x={('f1r',1):('+P0',1,0,'da','a'),('f1r',2):('+Pc',0,1,'iin','iin'),('f1r',3):('+Pr',1,1,'x','x'),('f2v',1):('@P0',1,1,'ldair','laiin')}
 y=x.copy();del y['f1r',2]
 bag,m=makePositions({'ZL':x,'IT':x,'RF':y})
 assert m['RFLZA'][:6]==[3,1,2,2,6,0]
 assert m['ZLLZ0'][:6]==[2,0,2,2,7,0]
 assert profile(bag['ZLLZA'])[:4]==[1,1,0,2]
 assert profile(bag['ZLLZ0'])[:4]==[0,1,0,1]
 assert profile(bag['ZLRIA'])[:4]==[0,0,1,1]
 assert marks('daiinlaiinda#iin')==[16,[0],[],[5]]
 assert at32({('f105v',32):x['f1r',1],('f105v',34):x['f1r',2]},3)[0:2]==[1,[2]]
 assert profile([['f105v',[32],'dair'],['f1r',[6],'aaaa']])[8:16]==[4,2,1,1,4,0,0,0]
 for h in [{('f1r',1):x['f1r',1],('f2r',2):x['f1r',2]},{('f1r',1):x['f1r',1],('f1r',2):x['f1r',1]}]:
  try:blocks('Z',h,{'ZL':h},'0')
  except AssertionError:pass
  else:raise AssertionError('boundary')
 return 12

def replayB(raw):
 body=extract(raw)
 groups,receipt=makePositions(body)
 assert fp(receipt)=='d8fd5bfd7deb1d701c30040f7784deeb0489d7d943e0005f6b9f186f85647a96'
 old=evaluate(body,groups)
 assert fp(old)=='c3234bf71869a80f999e08b4b8b181cc535f1759aed5385344a9027cc3e64a6c'
 book={};pre={}
 for v,side,keep in product(tags,'LR','0A'):
  name=v+side+keep;z=3+(side=='R')
  pages=[[p,[[i,body[v][p,i][z]]for i in ns]] for p,ns,_ in groups[v+side+'F'+keep]]
  assert len(pages)==23 and pages[-1][0]=='f116r'
  n=[len(g)for p,g in pages]
  pre[name]=[sum(n),n,fp(pages)]
  book[name]=pages
 return book,pre


def preparatory(raw):
 ws,ms=raw;a,r=prep(ws)
 assert fp(r)=='fc0706ec220b3ee6b517db3628cc5eb74fe6550be40952fc8cb4442f2cfca8f3'
 assert fp(measures(a))=='bdfdd996a525d97b8463dfd07146ce3ae093758fdeae329bf1d543adc99673af'
 book,pr=replayB(ms)
 assert fp(pr)=='0eb4e550e78122b641ef8dce7ec660c46b528e82f19b2dfe95414493e352400c'
 labels={}
 for n,q in a.items():
  for letter,han0 in [('Z','主'),('T','主治')]:
   b=[x.find(han0)for i,j,x in q];labels[n+letter]=b
   pr[n+letter]=[sum(x>=0 for x in b),max(b),fp(b)]
 return book,labels,pr

widths=[*range(1,17),24,32,64]
def make102(pages,mode):
 vocab=('daiin',)if mode=='S'else ('daiin','dair','laiin')
 records=[];values=[];shift=0
 for pageid,(_,lines)in enumerate(pages,1):
  for i in range(len(lines)):
   text=''
   for d in range(1,min(8,len(lines)-i+1)):
    text+=lines[i+d-1][1]
    y=0 if mode=='U' and '#'in text else min((p for word in vocab if (p:=text.find(word))!=-1),default=-1)
    records.append([pageid,i,d,y])
    if y>=0:values.append((i+d+shift,i+shift,y))
  shift+=len(lines)
 return fp(records),sorted(values)
def maximum(lim,events):
 # Earliest finish, in face order, without requiring coverage of unused rows.
 taken=0;end=0
 for finish,b,y in events:
  if b>=end and y<=lim:
   taken+=1;end=finish
 return taken
def testbounds(x,ev,drop=29):
 need=[(t,max(0,sum(0<=i<=t for i in x)-drop))for t in sorted(set(x)-{-1})]
 cache={}
 def fetch(m):
  if m not in cache:cache[m]=maximum(m,ev)
  return cache[m]
 deficits=[];bind=[];profile=[]
 for w in widths:
  row=[[w,t,d,fetch(w*t)]for t,d in need]
  e=max([0]+[d-c for _,t,d,c in row])
  deficits.append(e);profile.extend(row)
  if w==8 and e:bind=next(z[1:]for z in row if z[2]-z[3]==e)
 assert deficits==sorted(deficits,reverse=True)
 return [deficits,next((w for w,e in zip(widths,deficits)if e==0),-1),bind,fp(profile)]
def run102(book,labs):
 sig={};ans={}
 for n,p in book.items():
  for m in ('S','V','U'):
   cell=n+m
   sig[cell],events=make102(p,m)
   for a,x in labs.items():ans[a+cell]=testbounds(x,events)
 return [sig,ans]
def toy102():
 def rows(s):return ('f1r',list(enumerate(s,1)))
 assert make102([rows(['da','iin'])],'S')[1]==[(2,0,0)]
 assert make102([rows(['da']),rows(['iin'])],'S')[1]==[]
 assert make102([rows(['da','','','','','','','iin'])],'S')[1]==[]
 assert make102([rows(['x#daiin'])],'U')[1]==[(1,0,0)]
 assert make102([rows(['xdair','ilaiin'])],'V')[1]==[(1,0,1),(2,0,1),(2,1,1)]
 assert testbounds([],[],0)[:3]==[[0]*19,1,[]]
 assert testbounds([0,-1,0],[(1,0,1)],1)[:3]==[[1]*19,-1,[0,1,0]]
 assert testbounds([1,1,-1],[(1,0,0),(2,1,9)],0)[1:3]==[9,[1,2,1]]
 rng=random.Random(7459);trials=0
 for _ in range(72):
  n=rng.randrange(1,6);s=[rng.choice(['daiin','da','iin','x','ylaiin','dair','#daiin'])for _ in range(n)]
  v=make102([rows(s)],rng.choice('SVU'))[1]
  for threshold in (0,1,2,7):
   masks=[sum(1<<j for j in range(i,r))for r,i,t in v if t<=threshold]
   best=0
   for bits in product((0,1),repeat=len(masks)):
    used=0
    for yes,mask in zip(bits,masks):
     if yes and used&mask:break
     if yes:used|=mask
    else:best=max(sum(bits),best)
   assert maximum(threshold,v)==best;trials+=1
 return trials

def splitG(text):
 return tuple(map(len,text.split('主治')))

def prep102B(raw):
 book,labs,pa=preparatory(raw)
 assert fp(pa)=='e6ebf23fda709ef5e1869f6614fbf28d3cd47566292e27cd432af7d67ad9161e'
 assert fp(run102(book,labs))=='7f0ac7335b916116a7953a94712cae065398de7a4db8c381790d4c07a25e8c6e'
 g0,_=prep(raw[0])
 g={k:[splitG(s)for i,j,s in z]for k,z in g0.items()}
 b={k:[fp(t),len(set(t)),[sum(len(x)==d for x in t)for d in range(1,max(map(len,t))+1)]]for k,t in g.items()}
 return g,{v:book[v+'L0']for v in tags},[fp(pa),b]

def subsets(g):
 alls=(1<<len(g))-1
 a=[alls,sum(1<<i for i,t in enumerate(g)if len(t)>1),sum(1<<i for i,t in enumerate(g)if len(t)>2)]
 for j,start,stop,step in ((0,4,11,1),(-1,10,41,10)):
  for sign in (1,-1):
   for k in range(start,stop,step):
    a.append(sum(1<<i for i,t in enumerate(g)if len(t)>1 and sign*t[j]>=sign*k))
 assert len(a)==25
 return a

# A state records the candidate-entry bit set after matching j selected markers.
def valid_blocks(gs,m,w):
 all_mask=(1<<len(gs))-1
 n=max(map(len,gs))-1
 buckets=[]
 for j in range(n+1):
  last=0;by=defaultdict(int)
  for i,g in enumerate(gs):
   if j<len(g):
    by[g[j]]|=1<<i
    if j+1==len(g):last|=1<<i
  buckets.append((last,by))
 from functools import lru_cache
 @lru_cache(None)
 def allowed(j,length):
  return sum(bit for a,bit in buckets[j][1].items() if a*m<=length and (length==0 or (a>0 and (w is None or length<=w*a))))
 @lru_cache(None)
 def compute(L,h):
  states={0:all_mask}
  good=0
  for j in range(min(len(h),n)+1):
   final=buckets[j][0]
   nxt=defaultdict(int)
   for left,live in states.items():
    good|=live&final&allowed(j,L-left)
    rest=live&~final
    if rest and j<n:
     for a,b in h:
      if a>=left:
       v=rest&allowed(j,a-left)
       if v:nxt[b]|=v
   states=nxt
  return good
 def solve(text):
  return compute(len(text),tuple(q.span()for q in re.finditer('daiin|dair|laiin',text)))
 return solve
def bseg(page):
 for i in range(len(page)):
  s=''
  for n in range(1,min(len(page)-i,7)+1):
   s+=page[i+n-1][1]
   yield i,i+n,s
def pageDP(n,admit):
 links=[[]for _ in range(n)]
 for (i,j,_),w in zip(bseg([[None,'']]*n),admit):links[i].append((j,w))
 # (number of segments, final row); only states ending exactly at n are exported
 a=[0]+[-1]*n;out=[]
 for r in range(1,n+1):
  b=[-1]*(n+1)
  for i in range(r-1,min(n,7*(r-1)+1)):
   val=a[i]
   if val<0:continue
   for j,wt in links[i]:
    if b[j]<val+wt:b[j]=val+wt
  out.append(b[-1]);a=b
 return out
def pagejoin(pf,policy,n=330):
 a={0:0}
 for k,f in enumerate(pf,1):
  choices=[(i,x)for i,x in enumerate(f,1)if x>=0 and (not policy or (1 if k==len(pf)else 10)<=i<=19)]
  b={}
  for j,x in a.items():
   for t,z in choices:
    if j+t<=n and x+z>b.get(j+t,-1):b[j+t]=x+z
  a=b
 return a.get(n,-1)
def scoreB(gs,pages,eligible,mode):
 universe=(1<<len(gs))-1
 pool=subsets(gs)
 cells=[[universe if mode=='U'and '#'in s else eligible(s)for i,j,s in bseg(lines)]for _,lines in pages]
 all_pages=[{}for _ in pages]
 full=[];tallies=[];caps={}
 for mask in pool:
  dist=[]
  for l,((_,lines),opts)in enumerate(zip(pages,cells)):
   flags=bytes(bool(e&mask)for e in opts)
   if flags not in all_pages[l]:all_pages[l][flags]=pageDP(len(lines),flags)
   dist.append(all_pages[l][flags])
  full.append(dist)
  tag=tuple(map(tuple,dist))
  if tag not in caps:caps[tag]=[pagejoin(dist,x)for x in (0,1)]
  tallies.append([max(0,mask.bit_count()-29),*caps[tag]])
 def deficit(k):
  if any(r[k]<0 for r in tallies):return -1
  return max(0,max(r[0]-r[k]for r in tallies))
 return [fp(sum(cells,[])),fp(full),tallies,deficit(1),deficit(2)]
def testB(gs,book):
 y={}
 for ws,g in gs.items():
  for m,w in ((1,8),(0,8),(1,16),(1,None),(0,None)):
   solver=valid_blocks(g,m,w)
   for v,p in book.items():
    for mode in 'VU':
     k=ws+v+mode+str(m)+('I'if w is None else str(w))
     y[k]=scoreB(g,p,solver,mode)
     if mode=='U':
      z=y[k.replace('U','V')]
      assert all(y[k][j]<=z[j]for j in (-1,-2))
 assert len(y)==60
 return y

def toy102B():
 assert splitG('主治主治乙丙主治')==(0,0,2,0)
 assert valid_blocks([(1,0)],0,None)('dairdaiin')==1
 assert valid_blocks([(0,0)],0,None)('dairdaiin')==0
 assert valid_blocks([(0,0,0)],0,None)('dairdaiin')==1
 assert valid_blocks([(1,1)],1,8)('dair#')==0
 p=[['f',list(enumerate(['da','ir#']))]]
 assert scoreB([(0,0)],p,valid_blocks([(0,0)],1,8),'U')[0]==fp([0,1,1])
 assert scoreB([(0,0)],p,valid_blocks([(0,0)],1,8),'V')[0]==fp([0,0,0])
 maxn=0
 from itertools import combinations
 for m,w in product((0,1),(1,3,None)):
  g=[(a,)for a in range(14)]+[(a,b)for a,b in product(range(4),repeat=2)]+[(1,0,1),(0,2,1),(0,0,0)]
  select=valid_blocks(g,m,w)
  for s in ['','daiin','dair','laiin','x','daiindair','xdairlaiinx','x#dair','hdairdz','dairxxlaiin','daiindairlaiin']:
   def feasible(gs):
    ts=s
    for spans in combinations([q.span()for q in re.finditer('daiin|dair|laiin',ts)],len(gs)-1):
     widths=[a-e for a,e in zip([p[0]for p in spans]+[len(ts)],[0]+[p[1]for p in spans])]
     if all(m*x<=y<=((len(ts)+1)if w is None else w)*x for x,y in zip(gs,widths)):return True
    return False
   assert select(s)==sum(1<<i for i,q in enumerate(g)if feasible(q));maxn+=len(g)
 rng=random.Random(1406)
 for n in range(1,11):
  weights={(i,j):rng.randrange(2)for i,j,_ in bseg([[i,'']for i in range(n)])}
  v=[-1]*n
  for bits in product((0,1),repeat=n-1):
   b=[0]+[i+1 for i,t in enumerate(bits)if t]+[n]
   if all(j-i<=7 for i,j in zip(b,b[1:])):
    v[len(b)-2]=max(v[len(b)-2],sum(weights[i,j]for i,j in zip(b,b[1:])))
  assert pageDP(n,weights.values())==v
 assert pagejoin([[1,0],[1,0]],0,2)==2 and pagejoin([[1,0],[1,0]],1,2)==-1
 assert pagejoin([[1]*10,[1]],1,11)==2 and pagejoin([[1]*10,[1]],1,12)==-1
 return maxn

stars=[19,14,13,13,10,10,16,14,15,15,16,16,17,19,12,13,16,15,13,12,13,13,10]
large=stars[:];large[6]-=1
short=large[:];short[-1]=0
schedules=[stars,large,short]
old103={"W1ITU08":"4c229025ae2006e620e06504123b4d6a2a9c53acff70eb6215bceb4d51366ccf","W1ITU18":"f099aa6af4c24b6930f261708efcb8d4c55df960522857684a947f8da8d5ed80","W1ITU1I":"849b96ff33d69b10dc0973f8be239408cd7e64e6c11c7b7ecf433d141ec77141","W1ITV08":"1b104188510b4767f564f618dfbe4ce92c6a1cb0fac99e49f15b49a9fa8f4bca","W1ITV18":"c656780ab91c5b6a3275948a8e9dd355c3ee028af3209214976e962cb67c335f","W1ITV1I":"e0cecfbf0fcd11c010b420f0f2313c82f12427db1ca7355f065b5d141be67d30","W1RFU08":"5395dc5e96cff7299b40be9cf434ec87c59ff737b847ab0381c986eaa7a35fe8","W1RFU18":"30f5ef200b67d6e413859dfbbbbf61d9d7b497272c9e1aec272f069b5ca5f934","W1RFU1I":"8e6ea45679295177d89a5537d7a691a6613fa4b07aae34c50608c7e502b0963c","W1RFV08":"3ede70ee527d17380b0440b08be1780a016b4e540185eeeb481e415934a8bb2e","W1RFV18":"152352d4a82a76e78a8945b4cfda9f0c7c29ff92884c638609957e10064999cc","W1RFV1I":"2a1bf9972a40f86304df30c01fbc04212ca2ce70d2fae20f7e323bcca146facc","W1ZLU08":"875351e8eed023897fd485eb58fecd9480a6ab0973d14bac5807e42cabb7fd98","W1ZLU18":"57d27a40f453f52413fa840f4960cf4c52de935435212db8cd53d34d9a42f6dc","W1ZLU1I":"383a841864f82ec42896f6f887ecb287ded538df147cfeee2212e039b36acfb2","W1ZLV08":"07d68ff0db7c518130365a05806bbebcd7095892d3d813b2825c3dbf99deca9f","W1ZLV18":"2ebb3e7b96b79ab1efa882313b3735def87a0e50bf440a4943fbf2d6c9eeab51","W1ZLV1I":"7bf4dd8db902198612f43681de193d1f39a42105e85adbe6d4a53b625cb7d736"}

def prior103(raw):
 g,pages,old=prep102B(raw)
 assert fp(old)=='24cebeb32c6b75806f079d6e6e721520dee6d2b07892a21c2615e88628e33a9a'
 assert fp(old103)=='08d308772c29db1d52a8270c91001f5f3f9f0e4f23296a016c5a86b3d74bc66e'
 assert [sum(i)for i in schedules]==[324,323,313]
 return g['W1'],pages,[fp(old),fp(old103),fp(schedules)]
def replay103(gs,book):
 out={}
 masks=subsets(gs)
 selected=[masks[i]for i in (1,13)]
 assert [m.bit_count()-29 for m in selected]==[290,272]
 for m,w in ((1,8),(0,8),(1,None)):
  solver=valid_blocks(gs,m,w)
  for v,p in book.items():
   for mode in 'VU':
    k='W1'+v+mode+str(m)+('I'if w is None else str(w))
    oldrow=scoreB(gs,p,solver,mode)
    assert fp(oldrow)==old103[k]
    universe=(1<<len(gs))-1
    cells=[[universe if mode=='U'and '#'in s else solver(s)for i,j,s in bseg(lines)]for _,lines in p]
    assert fp(sum(cells,[]))==oldrow[0]
    base=[[-1]*((len(l)-1)//7)+[0]*(len(l)-(len(l)-1)//7)for _,l in p]
    sections=[base]
    for mask,ix in zip(selected,(1,13)):
     dist=[pageDP(len(l),bytes(bool(t&mask)for t in c))for (_,l),c in zip(p,cells)]
     assert [pagejoin(dist,x)for x in (0,1)]==oldrow[2][ix][1:]
     sections.append(dist)
    out[k]=sections
 assert set(out)==set(old103)
 return out
def cap103(pf,stars,N=330):
 # Frontier at each cumulative segment count: undocked stars -> best covered.
 assert len(pf)==len(stars)
 left=sum(next((i for i,x in enumerate(row,1)if x>=0),N+1)for row in pf)
 right=sum(map(len,pf))
 states={0:[(0,0)]}
 for row,s in zip(pf,stars):
  left-=next((i for i,x in enumerate(row,1)if x>=0),N+1)
  right-=len(row)
  table=defaultdict(dict)
  for i,score in enumerate(row,1):
   if score<0:continue
   e=max(0,s-i)
   for j,z in states.items():
    if not N-right<=i+j<=N-left:continue
    target=table[i+j]
    for before,q in z:
     cost=before+e
     if target.get(cost,-1)<score+q:target[cost]=score+q
  states={}
  for ij,z in table.items():
   front=[];best=-1
   for e,q in sorted(z.items()):
    if q>best:front.append((e,q));best=q
   states[ij]=front
 records=dict(states.get(N,[]))
 dist=[];best=-1
 for i in range(sum(stars)+1):
  best=max(best,records.get(i,-1))
  dist.append(best)
 assert best==pagejoin(pf,0,N)
 return dist
def row103(dist,n,need):
 m=len(dist)-1
 e=next((j for j,x in enumerate(dist)if x>=need),-1)
 u=n-m+e if e!=-1 else -1
 assert dist==sorted(dist)
 return [need,e,u,e+u if e>=0 else -1,[dist[min(i,m)]for i in (0,6,12,24,48,m)],fp(dist)]
def run103(old):
 y={};cache={}
 for k,segments in old.items():
  out=[]
  for pf,d in zip(segments,[0,290,272]):
   f=tuple(map(tuple,pf))
   if f not in cache:cache[f]=[cap103(pf,s)for s in schedules]
   out.append([row103(a,330,d)for a in cache[f]])
  y[k]=out
 return y
def toy103():
 assert cap103([[0,0]], [2],1)==[-1,0,0]
 assert cap103([[-1,-1]], [0],2)==[-1]
 assert row103([-1,0,0],1,1)[:4]==[1,-1,-1,-1]
 assert cap103([[0,0,0],[1,2,2]], [2,2],3)==[-1,2,2,2,2]
 rng=random.Random(108)
 for _ in range(128):
  p=[[rng.choice([-1]+list(range(i+1)))for i in range(1,rng.randrange(3,7))]for j in range(rng.randrange(1,5))]
  stars=[rng.randrange(7)for l in p]
  N=rng.randint(1,18)
  best=[-1]*(1+sum(stars))
  for x in product(*[range(1,len(row)+1)for row in p]):
   if sum(x)!=N:continue
   q=[l[i-1]for l,i in zip(p,x)]
   if min(q)<0:continue
   E=sum(max(0,s-i)for s,i in zip(stars,x))
   assert sum(abs(s-i)for s,i in zip(stars,x))==N-sum(stars)+2*E
   for j in range(E,len(best)):best[j]=max(best[j],sum(q))
  assert cap103(p,stars,N)==best
 return 128
def source():
 return (Path(sys.argv[1]).read_bytes(),{v:(Path(sys.argv[2])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))})
assert toy()and toysB()==12 and toy102()==288 and toy102B()==2178 and toy103()==128

def main():
 raw=source()
 g,book,pre=prior103(raw)
 assert fp(pre)=='80ae8311aca5d658d5f977f28d48ebbc1cd54ef382875501e43570813d5907eb'
 h,p,again=prior103(raw)
 assert again==pre and h==g
 old=replay103(h,p)
 value=run103(old)
 assert fp(value)=='c491913fa8734928b371c27676c9f516a5b733c55d9657f71f852a29251a054c'
 for section in (pre,value):print(ser(section).decode(),end='')
if __name__=='__main__':main()
