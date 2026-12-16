"""C100-A3/B/C. Reproducible aggregate profiles and exact dynamic segmentation maxima."""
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


tags=['ZL','IT','RF']
input99={"IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","RF":"eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2","ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
meta={"IT":[1063,"8059579a41eb86a0aae22648930f6a4bd0072f7ea257ba339c5f6edc76f58a01",{"*P0":2,"+P0":1034,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"<$>":287,"<%>":287,"<->":2,"other":2},{" ":4459,".":9409,"?":12},[0,0,0,0,0,1,1,1,0,0]],"RF":[1064,"a4feeaaa726a460d3b117c70c5fba978993770e4603f9acf4fba51505e256818",{"*P0":2,"+P0":1035,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"other":2},{" ":4463,",":193,".":9334,"?":17},[0,0,0,0,0,0,0,0,23,23]],"ZL":[1064,"32ca538f37020797a23c98b1e98e45f49298883ce656bbc5946ce31894842097",{"*P0":2,"+P0":1035,"+Pc":1,"+Pr":3,"@P0":23},{"+P0":20},{"<$>":283,"<%>":283,"other":8},{" ":4463,"'":17,",":784,".":8829,"0":4,"1":11,"2":5,"4":1,"5":5,"6":5,"7":4,"8":7,"9":3,":":153,";":15,"?":71,"@":15,"[":153,"]":153,"{":72,"}":72},[0,0,0,0,0,0,1,0,0,0]]}
from lxml import html
rawsum="a4c4a36fb4a5f2b14a067cf3d8d441e8f17abee02335de01ae8f11d9a491d317"
CIT0=re.compile(r'^[\s（(〔【　]*《[^》]+》')
NOTE0=re.compile(r'^(?:[（(〔【]\s*)?(?:案|按|校記|校勘|編者按|今按|原案|原按|原註|原注|附註|附注|注[：:]|註[：:])')
INNOTE=re.compile(r'《(?:吳普(?:本草)?|名醫(?:別錄)?|太平御覽|御覽|藝文類聚)》|[（(〔【]\s*(?:案|按|校記|編者按|今按|原註|原注|附註|附注)')
MARK_CLASSES={'reference','references','reflist','note','notes','footnote','annotation','annotations','commentary','mw-ref','reference-text','note-inline'}
def normalize(z):
 return ' '.join(''.join(z.itertext()).split())
def legal(div):
 s=normalize(div)
 if NOTE0.search(s)or CIT0.search(s):return 'n'
 if div.tag!='div'or not s or INNOTE.search(s):return 'x'
 for y in div.iter():
  if not isinstance(y.tag,str):continue
  if y.tag in ('small','sup','cite','ref','rt','rp','ruby','blockquote','aside','script','style','img','table'):return 'x'
  if {'data-jc-innerhtml','hidden'}&set(y.attrib)or y.get('role')in ('note','doc-footnote','doc-endnote')or set(y.get('class','').lower().split())&MARK_CLASSES:return 'x'
 return 'u'
def han(s):
 return ''.join(re.findall(r'[\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\U00030000-\U000323af]',s))
def unpack(el):
 root,=el.xpath('//main')
 seq=[x for x in root if isinstance(x.tag,str)]
 assert not any('mw-heading'in x.get('class','').split()for x in seq)
 idx=[i for i,z in enumerate(seq)if z.tag in ('h1','h2','h3','h4','h5','h6')]
 item=[];v=0;k=0
 for a,b in zip(idx,idx[1:]+[len(seq)]):
  z=seq[a];w=normalize(z)
  if z.tag=='h1' or w in ('附：《吳氏本草》十二條','附：諸藥制使'):
   v={'卷一':1,'卷二':2,'卷三':3}.get(w,0);k=0
  elif v and z.tag=='h3':
   group=seq[a+1:b];k+=1
   assert group and group[0].tag=='div'
   f=legal(group[0])=='u'
   q=f and all(y.tag=='div' and legal(y)=='n'for y in group[1:])
   item.append((v,k,w,han(''.join(group[0].itertext())),q,f))
 return item
def snapshots(rows):
 groups={};receipt={}
 for filt,k in zip('QUB',[4,5,None]):
  for mode in '01':
   lab=filt+mode
   t=[[v,i,(han(w)if mode=='1'else '')+y]for (v,i,w,y,q,f)in rows if k is None or(k==4 and q)or(k==5 and f)]
   receipt[lab]=[[sum(v==z[0]for z in t)for v in (1,2,3)],fp([z[:2]for z in t]),fp(t)]
   groups[lab]=t
 return groups,receipt
def prep(data):
 assert digest(data)==rawsum and len(data)==921131
 rows=unpack(html.fromstring(data,parser=html.HTMLParser(encoding='utf-8')))
 assert [(v,i)for v,i,w,*_ in rows if '丹雄雞'in w]==[(1,122)]
 g,r=snapshots(rows)
 for u in '01':
  assert r['Q'+u][0]==[91,77,63]and sum(r['U'+u][0])==259 and r['B'+u][0]==[144,113,102]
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
  if v==1 and i==122:fo=[n,len(m),len(t),sum(l>n for l in lens),lens.count(n)]
 return [len(seq),sum(lens),top,lens.count(top)]+[sum(i*n for i,n in enumerate(h)) for h in hs]+[len(seq)-h[0]for h in hs]+[len(h)-1 for h in hs]+hs+[fo,fp(seq)]
def measures(g):
 return {lab:[stats([z for z in bag if i==0 or i==z[0]])for i in (1,2,3,0)]for lab,bag in g.items()}
def toy():
 assert han('々〇另𠀀Ａ文．主，治')=='〇另𠀀文主治'
 assert han('𰀀a\U000323b0')=='𰀀'
 s='<html><main><h1>題</h1><h3>除</h3><div>略</div><h1>卷一</h1><h3>甲主</h3><div>治。例</div><div>《乙》</div><h3>乙</h3><div>主</div><div>例</div><h3>丙</h3><div>注：題</div><h3>丁</h3><div>字<small>一</small></div><h3>附：諸藥制使</h3><div>項</div><h3>去</h3><div>尾</div></main></html>'
 g,r=snapshots(unpack(html.fromstring(s)))
 assert [r[f+'1'][0][0]for f in 'QUB']==[1,2,4]
 assert stats(g['Q1'])[4:6]==[1,1] and stats(g['Q0'])[4:6]==[0,0]
 ex=stats([[1,122,'主治'],[2,8,'一主'],[3,92,'甲']])
 assert ex[:13]==[3,5,2,2,2,1,2,1,1,1,[1,2],[2,1],[2,1,1,0,2]]
 assert stats([[2,1,'']])[10:13]==[[1],[1],[]]
 assert all(legal(html.fromstring('<div>'+t+'</div>'))=='n'for t in ('《甲》','（按：）','今按'))
 assert all(legal(html.fromstring('<div>'+t+'</div>'))=='x'for t in ('','頭《吳普》','a<small>乙</small>'))
 return True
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

thresholds=[1,2,3,9]
histQ=[129,210,12,7,0,0,0,0,0,1]
histB=[17,311,21,9,0,0,0,0,0,1]
assert sum(histQ)==sum(histB)==359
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

def exactcap(text,vocab):
 # Earliest finishing available occurrence leaves a superset of future intervals.
 pos=0;nt=0
 while True:
  stop=min((a+len(v) for v in vocab if (a:=text.find(v,pos))>=0),default=-1)
  if stop==-1:return nt
  nt+=1;pos=stop
def capacity(text,method):
 if method=='U' and '#'in text:return 999
 return exactcap(text,('daiin',)if method=='S' else ('daiin','dair','laiin'))
def intervals(page,method,lim=7):
 ends=[[]]
 for j in range(1,len(page)+1):
  ends.append([capacity(''.join(x for i,x in page[j-d:j]),method) for d in range(1,min(lim,j)+1)])
 return ends
def local(ends,t):
 f=[[0]]
 for j,q in enumerate(ends[1:],1):
  r=[-1]*(j+1)
  for d,h in enumerate(q,1):
   good=int(h>=t)
   for m,u in enumerate(f[j-d]):
    if u>=0 and u+good>r[m+1]:r[m+1]=u+good
  f.append(r)
 return f[-1][1:]
def total(a,need):
 prev={0:0}
 for row in a:
  after={}
  for m,b in enumerate(row,1):
   if b<0:continue
   for n,s in prev.items():
    if n+m<=need and s+b>after.get(n+m,-1):after[n+m]=s+b
  prev=after
 return prev.get(need,-1)
def bound(v,h):
 if -1 in v:
  assert all(i==-1 for i in v)
  return -1
 return max([0]+[sum(h[t:])-29-u for t,u in zip(thresholds,v)])
def combine(rows,policy,need=330):
 box=rows if policy=='N'else [[[val if (1 if j==len(k)-1 else 10)<=m<=19 else -1 for m,val in enumerate(z,1)]for j,z in enumerate(k)]for k in rows]
 sums=[total(scores,need) for scores in box]
 return [sums,bound(sums,histQ),bound(sums,histB),fp(box)]
def cohort(pages,method):
 docs=[intervals(g,method)for _,g in pages]
 sums= -1 if method=='U' else sum(capacity(''.join(x for i,x in g),method)for p,g in pages)
 target=-1;allcaps=[]
 for j,((p,g),e)in enumerate(zip(pages,docs),1):
  for i in range(len(g)):
   for d in range(1,min(7,len(g)-i)+1):
    v=e[i+d][d-1]
    allcaps.append([j,i,d,v])
    if p=='f105v' and d==7 and [n for n,_ in g[i:i+d]]==list(range(32,39)):
     assert target==-1
     target=v
 temp=[[local(e,t) for e in docs]for t in thresholds]
 return [sums,target,fp(allcaps),combine(temp,'N'),combine(temp,'P')]
def scoreC(book):
 return {tag+m:cohort(pages,m)for tag,pages in book.items()for m in ('S','V','U')}
def toyC():
 # Exhaustive alternative to earliest-finish selection, then exhaustive cut sets.
 def full(s,words):
  return max((1+full(s[i+len(w):],words)for i in range(len(s))for w in words if s.startswith(w,i)),default=0)
 for n in range(1,9):
  for s in product('12',repeat=n):
   words=('111','11','12','2222')
   assert exactcap(''.join(s),words)==full(''.join(s),words)
 q=[(i,x)for i,x in enumerate(['da','iin','la','iin','dair','daiin','daiin','#','laiindaiin'])]
 assert capacity('daiin','S')==1 and capacity('daiin#','U')==999
 assert capacity('daiinlaiindair','V')==3
 assert intervals(q[:2],'V')==[[],[0],[0,1]]
 rng=random.Random(54109);times=0
 for n in range(1,10):
  for m in 'SVU':
   v=q[:n]
   if n%2==0:v=rng.sample(q,n)
   for t in thresholds:
    test=local(intervals(v,m),t);slow=[-1]*n
    for bits in product((0,1),repeat=n-1):
     c=[0]+[i+1 for i,k in enumerate(bits)if k]+[n]
     intervals2=list(zip(c,c[1:]))
     if max(y-x for x,y in intervals2)>7:continue
     g=sum(capacity(''.join(u for _,u in v[x:y]),m)>=t for x,y in intervals2)
     slow[len(c)-2]=max(slow[len(c)-2],g);times+=1
    assert test==slow
 rows=[[-1,0,1,-1],[1,2],[0,0,1]]
 for n in range(14):
  want=max((sum(v)for p in product(*[range(len(z))for z in rows])if sum(p)+len(p)==n and min(v:=[r[i]for r,i in zip(rows,p)])>=0),default=-1)
  assert total(rows,n)==want
 tab=[[[1]*22,[1]*20]]*4
 assert combine(tab,'P',10)[0]==[-1]*4 and combine(tab,'N',10)[0]==[2]*4
 assert combine(tab,'P',11)[0]==[2]*4 and combine(tab,'P',38)[0]==[2]*4 and combine(tab,'P',39)[0]==[-1]*4
 assert bound([310,2,0,0],histB)==3 and bound([201,0,0,0],histQ)==0
 return times

def emit(x,expected):
 assert fp(x)==expected
 print(ser(x).decode(),end='')
assert toy()
assert toysB()==12
assert toyC()==6084
jraw=Path(sys.argv[1]).read_bytes()
mraw={v:(Path(sys.argv[2])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
g,pr=prep(jraw)
emit(pr,'394c33b7a568ba8a960ddc6ee09f5f7e402d8eed397825bc6905299fac271637')
g,pr2=prep(jraw);assert pr==pr2
ms=measures(g)
emit(ms,'27c24b5442ab400f94db59065b711fb3ef3939a918620b0cd097afbbd41ee53b')
assert ms['B1'][3][10]==histB
q=ms['Q1'][3][10].copy();q[0]+=359-ms['Q1'][3][0]
assert q==histQ
body=extract(mraw)
a,p0=makePositions(body)
emit(p0,'d8fd5bfd7deb1d701c30040f7784deeb0489d7d943e0005f6b9f186f85647a96')
body=extract(mraw)
a,p1=makePositions(body);assert p0==p1
emit(evaluate(body,a),'c3234bf71869a80f999e08b4b8b181cc535f1759aed5385344a9027cc3e64a6c')
book,pr=replayB(mraw)
emit(pr,'0eb4e550e78122b641ef8dce7ec660c46b528e82f19b2dfe95414493e352400c')
book,nextp=replayB(mraw)
assert pr==nextp
emit(scoreC(book),'47a2731a59597a7202e1e4f8bca902b3a37284d0f3dea6aa2c5f9896e1ca19c1')
