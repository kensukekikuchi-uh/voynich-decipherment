"""C105-A/B/C | Repeated markers and stability of the intervening formula."""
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


def choose105(words):
 rank=Counter()
 for w in words:
  seen=set();v=set()
  for j in range(1,len(w)-1):
   seen.add(w[j-1]);b=w[j:j+2]
   v.update((a,b)for a in seen if a not in b)
  rank.update(v)
 n=max(rank.values())
 top=sorted(key for key,value in rank.items()if value==n)
 a,b=top[0];pos=[]
 for w in words:
  x=w.find(a);y=w.find(b,x+1)
  pos.append([x,y-x-1]if min(x,y)>=0 else None)
 assert len(list(filter(None,pos)))==n
 return n,top,pos
def prep105(raw):
 book,labs,pa=preparatory(raw);old=fp(pa)
 assert old=='e6ebf23fda709ef5e1869f6614fbf28d3cd47566292e27cd432af7d67ad9161e'
 g,_=prep(raw[0])
 n,top,pos=choose105([t for _,_,t in g['W1']]);a,b=top[0];q=n-29
 info={};ms={}
 for v in tags:
  k=v+'L0'
  ms[v]=[[s for _,s in lines]for p,lines in book[k]]
  u=sum('#'in s for page in ms[v]for s in page)
  info[v]=[u,q-u,[sum(map(len,page))for page in ms[v]],pa[k][2]]
 assert q>=200 and all(z[1]>0 for z in info.values())
 pre=[old,n,q,len(top),a=='味',b=='主治',fp(pos),info]
 return ms,pos,pre
def occ105(pages):
 lists=[];offset=0
 for p in pages:
  lists.append((''.join(p),[offset+i for i,t in enumerate(p)for _ in t]))
  offset+=len(p)
 return lists
def candidates105(pages,h):
 assert h>=1
 out=[]
 joined=occ105(pages)
 for k in range(1,max(len(s)for s,r in joined)+2):
  total=Counter();counts=Counter();used=defaultdict(lambda:-1)
  for s,r in joined:
   for x in range(len(s)-k+1):
    t=s[x:x+k]
    if '#'in t:continue
    total[t]+=1
    i=r[x];j=r[x+k-1]
    if i>used[t]and j-i<=6:
     used[t]=j;counts[t]+=1
  chosen=sorted(t for t,m in total.items()if m>=h)
  if not chosen:break
  out.extend((t,total[t],counts[t])for t in chosen)
 return out
def summarize105(pool,q):
 d=[t for t,_,z in pool if z>=q]
 lengths=Counter(map(len,d));k=max(lengths,default=0)
 number=[lengths[i]for i in range(1,k+1)]
 assert all(number)
 return [k,number,len(d),len(d)-lengths[1],fp(d),[t in d for t in ('daiin','dair','laiin')]]
def run105(book,pre):
 q=pre[2];out={}
 for v,p in book.items():
  h=pre[-1][v][1];pool=candidates105(p,h)
  out[v]=[fp(pool),{'V':summarize105(pool,q),'U':summarize105(pool,h)}]
 return out

def toy105():
 assert choose105(['abcabc','abc','bca'])== (2,[('a','bc'),('b','ca')],[[0,0],[0,0],None])
 assert choose105(['aba','aba','cde'])[1]==[('c','de')]
 assert choose105(['abcd'])[1]==[('a','bc'),('a','cd'),('b','cd')]
 assert ('aa',3,1)in candidates105([['aaaa']],1)
 assert ('ab',1,1)in candidates105([['a','','','','','','b']],1)
 assert ('ab',1,0)in candidates105([['a','','','','','','','b']],1)
 assert 'ab'not in {t for t,c,f in candidates105([['a'],['b']],1)}
 rng=random.Random(121);n=0
 for trial in range(60):
  pages=[[rng.choice(('', 'a','b','aba','#','bbb','a#')) for _ in range(rng.randrange(1,5))]for _ in range(2)]
  strings=[''.join(p)for p in pages];v=Counter()
  for s in strings:
   for i in range(len(s)):
    for j in range(i+1,len(s)+1):
     if '#'not in s[i:j]:v[s[i:j]]+=1
  h=rng.randrange(1,5)
  truth=[]
  for t,freq in sorted(v.items(),key=lambda q:(len(q[0]),q[0])):
   if freq<h:continue
   count=0
   for p in pages:
    # Exhaustive whole-page partition; these pages have at most 4 rows.
    best=0
    for mask in range(1<<(len(p)-1)):
     points=[0]+[1+i for i in range(len(p)-1)if mask>>i&1]+[len(p)]
     best=max(best,sum(t in ''.join(p[i:j])for i,j in zip(points,points[1:])))
    count+=best
   truth.append((t,freq,count))
  assert truth==candidates105(pages,h)
  n+=1
 return n

def prepB105(raw):
 p,pos,receipt=prep105(raw)
 assert fp(receipt)=='e7ef980604b2ef9e4e944618b9649512a1db6779992b72b6144f274f72f8efaa'
 old=run105(p,receipt)
 assert fp(old)=='bc03e65a2ee3868979c80e5ff8b74f3ae5d67231af70c3013a4c540d2fbd033c'
 pairs=sorted(set(tuple(x)for x in pos if x is not None))
 cases={};audit={}
 for v,pages in p.items():
  h=receipt[-1][v][1]
  pool=candidates105(pages,h)
  assert fp(pool)==old[v][0]
  for t,q in (('V',receipt[2]),('U',h)):
   A=[s for s,c,n in pool if n>=q]
   B=[s for s in A if len(s)>=2]
   audit[v+t]=[len(A),len(B),q,fp(A),fp(B)]
   assert audit[v+t][3]==old[v][1][t][4] and all(len(t)<=6 for t in A)
   cases[v+t]=(A,B,q)
 return p,pairs,cases,[fp(receipt),fp(old),len(pairs),fp(pairs),audit]
def offsets105(pairs,m):
 opts=defaultdict(set)
 for x,z in pairs:
  for p in range(m*x,8*x+1):
   opts[p].update(range(m*z,8*z+1))
 return [(p,sorted(g))for p,g in sorted(opts.items())]
def blockbits105(page,A,B,offs):
 # Build groups of B candidates by starting character and exact ending row.
 # Only the earliest possible finish per occurrence is needed.
 s=''.join(page);L=len(s)
 r=[i+1 for i,w in enumerate(page)for _ in w]
 amax=max(map(len,A),default=0);bmax=max(map(len,B),default=0)
 ia={w:i for i,w in enumerate(A)}
 ib={w:i for i,w in enumerate(B)}
 aa=[];bb=[]
 for start in range(L):
  aa.append([(ia[s[start:start+n]],start+n)for n in range(1,min(amax,L-start)+1)if s[start:start+n]in ia])
  opts=defaultdict(int)
  for n in range(1,min(bmax,L-start)+1):
   t=ib.get(s[start:start+n])
   if t is not None:opts[r[start+n-1]]|=1<<t
  bb.append(list(opts.items()))
 n=len(page);M=len(B)
 out=[defaultdict(int)for _ in range(n+1)]
 start=0
 for i,w in enumerate(page):
  hit=defaultdict(int)
  for p,shifts in offs:
   a=start+p
   if a>=L or r[a]>i+7:break
   for u,right in aa[a]:
    for d in shifts:
     j=right+d
     if j>=L or r[j]>i+7:break
     for end,mask in bb[j]:
      if end<=i+7:hit[u,end]|=mask
  for (u,end),mask in hit.items():out[end][i]|=mask<<(u*M)
  start+=len(w)
 return out

def maxima105(pages,A,B,pairs,m):
 # For each pair independently, greedily take the first possible end after
 # the previously selected interval. Each bit indexes one pair.
 counters=[];offs=offsets105(pairs,m)
 for page in pages:
  edges=blockbits105(page,A,B,offs)
  prior=[0]
  for end in range(1,len(page)+1):
   busy=taken=0
   for i in range(end-1,max(-1,end-8),-1):
    taken|=edges[end].get(i,0)&~busy
    busy|=prior[i]
   prior.append(taken)
   k=0
   while taken:
    if k==len(counters):counters.append(0)
    carry=counters[k]&taken
    counters[k]^=taken
    taken=carry;k+=1
 return [sum(((bits>>i)&1)<<k for k,bits in enumerate(counters))for i in range(len(A)*len(B))]
def key105b(s):
 a,b=s;return (len(a),a,len(b),b)
def sum105b(A,B,q,values):
 z=[p for p,f in zip(product(A,B),values)if f>=q]
 n=max(values,default=-1)
 lengths=[len(a)+len(b)for a,b in z]
 info=[len(values),n,values.count(n),len(z),len(set(a for a,b in z)),len(set(b for a,b in z)),max((len(a)for a,b in z),default=0),max((len(b)for a,b in z),default=0),max(lengths,default=0),[lengths.count(j)for j in range(3,13)],fp(values),fp(z)]
 return info,set(z)
def score105b(book,pairs,cases,return_sets=False):
 main={};joint={};survive={}
 for v in tags:
  A,B,_=cases[v+'U']
  for m in (0,1):
   values=maxima105(book[v],A,B,pairs,m)
   table=dict(zip(product(A,B),values))
   for t in 'VU':
    a,b,q=cases[v+t]
    key=v+t+str(m)
    made=[table[item]for item in product(a,b)]
    main[key],survive[key]=sum105b(a,b,q,made)
 for t in 'VU':
  for m in (0,1):
   k=t+str(m)
   z=sorted(set.intersection(*(survive[v+k]for v in tags)),key=key105b)
   joint[k]=[len(z),len(set(x for x,y in z)),len(set(y for x,y in z)),max((len(x)+len(y)for x,y in z),default=0),fp(z)]
 return [main,joint,survive] if return_sets else [main,joint]

def toy105b():
 def direct(p,A,B,pairs,m):
  mx=0
  for lines in p:
   n=len(lines);good=[]
   for i in range(n):
    for j in range(i+1,min(i+7,n)+1):
     s=''.join(lines[i:j])
     if any(s.startswith(A,a)and s.startswith(B,b)and any(m*x<=a<=8*x and m*z<=b-a-len(A)<=8*z for x,z in pairs)for a in range(len(s))for b in range(len(s))):
      good.append(((1<<(j-i))-1)<<i)
   best=0
   def rec(r,c,used):
    nonlocal best
    best=max(best,c)
    for k in range(r,len(good)):
     if not used&good[k]:rec(k+1,c+1,used|good[k])
   rec(0,0,0);mx+=best
  return mx
 for lines,p,z in [(['a','','','','','','bc'],[(0,0)],1),(['a','','','','','','','bc'],[(0,0)],0),(['a','bc'],[(0,0)],1),(['#'*8+'a'+'#'*8+'bc'],[(1,1)],1),(['#'*9+'abc'],[(1,0)],0)]:
  assert maxima105([lines],['a'],['bc'],p,1)==[z]
 assert maxima105([['a'],['bc']],['a'],['bc'],[(0,0)],1)==[0]
 assert maxima105([['aba']],['ab'],['ba'],[(0,0)],0)==[0]
 assert sum105b(['aa'],['aa'],1,[0])[0][3:9]==[0]*6
 rng=random.Random(39203)
 a=['a','b','aa','ab','ba'];b=a[2:];tests=0
 for _ in range(36):
  pages=[[rng.choice(['aab','aaa','bbbb','ba','a','#','b',''])for _ in range(rng.randrange(1,6))]for j in range(2)]
  pairs=rng.sample(list(product(range(3),repeat=2)),4)
  for m in (0,1):
   assert maxima105(pages,a,b,pairs,m)==[direct(p,x,y,pairs,m) for p,x,y in ((pages,x,y)for x,y in product(a,b))]
   tests+=len(a)*len(b)
 return tests

def prepC105(raw):
 book,pairs,cases,old=prepB105(raw)
 assert fp(old)=='a168a18ced1586ff213861d5b4a3156b30e84c6c9a829f7178c40c6e14e60ab3'
 rows=prep(raw[0])[0]['W1']
 words=[q[2]for q in rows]
 n,top,pos=choose105(words)
 g=[None if t is None else w[t[0]+1:t[0]+1+t[1]]for w,t in zip(words,pos)]
 f=Counter(t for t in g if t is not None)
 d={z:sorted((v for t,v in f.items()if len(t)==z),reverse=True)for z in sorted(set(map(len,f)))}
 assert sum(map(sum,d.values()))==n==318
 return book,pairs,cases,d,[fp(old),fp(g),[[z,sum(v),len(v),v[0],fp(v)]for z,v in d.items()],len(f)]

def replayC105(book,pairs,cases):
 main,common,sets=score105b(book,pairs,cases,True)
 assert fp([main,common])=='877a5b01f035e53be6e673c4d836beebaacbb3be9f32193de16c6be989bd254b'
 kept={k[:-1]:t for k,t in sets.items()if k.endswith('1')}
 for v in tags:assert kept[v+'V']<=kept[v+'U']
 return kept
def countC105(pages,d,keys):
 # Prefix support is monotone. Include a literal # inside G.
 out=defaultdict(list)
 if not keys:return out
 widths={j for z in d for j in range(z,8*z+1)}
 lengths={(len(a),len(b))for a,b in keys}
 joined=occ105(pages)
 for k in range(1,max(widths)+max(i+j for i,j in lengths)+1):
  valid=[(i,j)for i,j in lengths if k-i-j in widths]
  counts=Counter();used=defaultdict(lambda:-1)
  for s,r in joined:
   for x in range(len(s)-k+1):
    t=s[x:x+k];i=r[x];j=r[x+k-1]
    if i>used[t]and j-i<7:
     used[t]=j;counts[t]+=1
  if max(counts.values(),default=0)<2:break
  if valid:
   for t,c in counts.items():
    if c>1:
     for i,j in valid:
      key=t[:i],t[-j:]
      if key in keys:out[key].append((k-i-j,c))
 for t in out.values():t.sort(key=lambda row:(row[0],-row[1]))
 return out
def majorC105(d,c,h):
 rank=sorted(c,reverse=True)+[1]*(len(d)*h)
 demand=cap=best=0
 for i,n in enumerate(d):
  demand+=n;cap+=sum(rank[i*h:i*h+h]);best=max(best,demand-cap)
 return best
def bindC105(d,sup,r):
 d0=sorted(sum(d.values(),[]),reverse=True)
 entries=[]
 for h in (1,2,3):
  each=[majorC105(d[z],[c for k,c in sup if z<=k<=8*z],h)for z in d]
  whole=majorC105(d0,[c for k,c in sup],h)
  D=max(whole,sum(each))
  entries.append([each,whole,D,max(0,D-r)])
 return [fp(sup),entries]
def runC105(book,cases,d,sets):
 main={};common={};keys={}
 for v in tags:
  pools=countC105(book[v],d,sets[v+'U'])
  for kind in 'VU':
   k=v+kind;sel=sorted(sets[k],key=key105b)
   rows=[bindC105(d,pools[t],318-cases[k][2])for t in sel]
   verdict=[]
   for j in range(3):
    costs=[t[1][j][-1]for t in rows]
    best=min(costs)
    rest=[t for t,x in zip(sel,costs)if x==0]
    keys[k+str(j+1)]=set(rest)
    freq=[len(a)+len(b)for a,b in rest]
    verdict.append([best,costs.count(best),len(rest),len(set(a for a,b in rest)),len(set(b for a,b in rest)),max(freq,default=0),[freq.count(z)for z in range(3,13)],fp(rest)])
   main[k]=[len(sel),fp(rows),verdict]
 for mode in 'VU':
  for j in range(1,4):
   k=mode+str(j)
   keep=sorted(set.intersection(*(keys[v+k]for v in tags)),key=key105b)
   common[k]=[len(keep),max((len(a)+len(b)for a,b in keep),default=0),fp(keep)]
 return [main,common]

def toy105c():
 assert majorC105([9,8,6],[10,2],1)==10 and majorC105([3,1],[],2)==1
 assert bindC105({1:[4,2],2:[5]},[(1,4),(2,2)],0)[1][0]==[[0,3],4,4,4]
 assert countC105([['a#bc'],['a#bc']],{1:[2]},{('a','bc')})[('a','bc')]==[(1,2)]
 assert countC105([['aaaaa']],{0:[2]},{('a','aa')})=={}
 assert countC105([['a','','','','','','','bc']]*2,{0:[2]},{('a','bc')})=={}
 rng=random.Random(133)
 for _ in range(42):
  pages=[[rng.choice(['a','ab','ba','bbbb','a#b','#',''])for i in range(4)]for j in range(2)]
  keys={('a','ab'),('b','ba'),('a','bb'),('aa','ab')}
  g={0:[2],1:[4],2:[3,2]}
  found=countC105(pages,g,keys)
  for a,b in keys:
   hits=set()
   for lines in pages:
    s=''.join(lines)
    for i in range(len(s)):
     for j in range(i+len(a),len(s)):
      if s.startswith(a,i)and s.startswith(b,j)and j-i-len(a)<=16:hits.add(s[i+len(a):j])
   direct=[]
   for gap in hits:
    t=a+gap+b;c=0
    for lines in pages:
     best=0
     for marks in product((0,1),repeat=3):
      ends=[0]+[i+1 for i,x in enumerate(marks)if x]+[4]
      best=max(best,sum(t in ''.join(lines[u:w])for u,w in zip(ends,ends[1:])))
     c+=best
    if c>=2:direct.append((len(gap),c))
   assert sorted(direct)==sorted(found[a,b])
 for types in ((0,0,0,0),(0,0,0,1),(0,1,0,1)):
  d=sorted(Counter(types).values(),reverse=True)
  for h in (1,2,3):
   for caps in product(range(1,4),repeat=2):
    lb=majorC105(d,[v for v in caps if v>=2],h)
    for fn in product((-1,0,1),repeat=len(types)):
     if any(fn.count(i)>caps[i]for i in (0,1)):continue
     if any(len({out for out,t in zip(fn,types)if t==a and out>=0})>h for a in set(types)):continue
     assert fn.count(-1)>=lb
 return 42
def source():
 return (Path(sys.argv[1]).read_bytes(),{v:(Path(sys.argv[2])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))})
assert toy()and toysB()==12 and toy105()==60 and toy105b()==1080 and toy105c()==42

def main():
 raw=source()
 p,x,pre=prep105(raw)
 assert fp(pre)=='e7ef980604b2ef9e4e944618b9649512a1db6779992b72b6144f274f72f8efaa'
 pp,xx,again=prep105(raw)
 assert pre==again and xx==x
 a=run105(pp,again)
 assert fp(a)=='bc03e65a2ee3868979c80e5ff8b74f3ae5d67231af70c3013a4c540d2fbd033c'
 book,pairs,cases,pri=prepB105(raw)
 assert fp(pri)=='a168a18ced1586ff213861d5b4a3156b30e84c6c9a829f7178c40c6e14e60ab3'
 q,z,c,r=prepB105(raw)
 assert (q,z,c,r)==(book,pairs,cases,pri)
 b=score105b(q,z,c)
 assert fp(b)=='877a5b01f035e53be6e673c4d836beebaacbb3be9f32193de16c6be989bd254b'
 bb,xx,cc,dd,pp=prepC105(raw)
 assert fp(pp)=='a3501e37e2e6f80355fd15e9a88008e2f45398232ca3806d41dcc9521eb61825'
 b2,x2,c2,d2,p2=prepC105(raw)
 assert (bb,xx,cc,dd,pp)==(b2,x2,c2,d2,p2)
 pools=replayC105(b2,x2,c2);res=runC105(b2,c2,d2,pools)
 assert fp(res)=='990c44b051b6b58af6ce391d80c578a60a0ce967b99441371c0348c57d3d6b41'
 for value in (pre,a,pri,b,pp,res):print(ser(value).decode(),end='')
if __name__=='__main__':main()
