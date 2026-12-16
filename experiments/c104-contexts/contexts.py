"""C104-A | Majorization bounds for recurring marker contexts."""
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


pairs104=((1,0),(2,0),(3,0),(4,0),(0,1),(0,2),(0,3),(0,4),(1,1),(2,2))

def context104(s,l,r):
 p=s.find('主治')
 q=s.find('主治',p+2)
 if p<l or p+2+r>len(s)or(q!=-1 and q<p+2+r):return None
 return s[p-l:p],s[p+2:p+2+r]

def freq104(series):
 return sorted(Counter(t for t in series if t is not None).values(),reverse=True)
def tally104(series):
 z=freq104(series)
 return [sum(z),len(z),fp(series),fp(z)]

def pages104(g):
 lines=[[s for i,s in l]for p,l in g]
 texts=[''.join(s)for s in lines]
 positions=[(j,m.start(),len(m.group(0)))for j,s in enumerate(texts,1)for m in re.finditer('daiin|dair|laiin',s)]
 return texts,positions,[sum(map(len,lines)),sum('#'in s for t in lines for s in t),len(positions),fp(positions)]
def windows104(texts,positions,l,r):
 hits=[]
 for j,p,w in positions:
  s=texts[j-1];b=p+w
  hits.append(None if p<l or b+r>len(s)else(s[p-l:p],s[b:b+r]))
 return hits

def deficit104(d,c,b,u,missing=29):
 # For any i source classes, even pooling the largest i*b target capacities
 # cannot supply more than this many images.
 n=0;rows=[];bind=[0,0,0];best=0
 for i,t in enumerate(d,1):
  n+=t
  cap=sum(c[:i*b])
  rows.append([i,n,cap])
  if n-cap-missing>best:best=n-cap-missing;bind=[i,n,cap]
 return [best,max(0,best-u),*bind,fp(rows)]

def prepare104(raw):
 book,labs,pa=preparatory(raw);old=fp(pa)
 assert old=='e6ebf23fda709ef5e1869f6614fbf28d3cd47566292e27cd432af7d67ad9161e'
 h,_=prep(raw[0])
 c=[[context104(x,i,j)for a,b,x in h['W1']]for i,j in pairs104]
 m={k:pages104(p)for k,p in book.items()}
 return [freq104(x)for x in c],m,[old,[tally104(x)for x in c],{k:v[2]for k,v in m.items()}]
def compute104(h,ms):
 res={}
 for k,(texts,positions,stats)in ms.items():
  out=[]
  for d,(l,r)in zip(h,pairs104):
   z=[]
   for m in (1,2,3):
    seq=windows104(texts,positions,l*m,r*m)
    c=freq104(seq)
    a=[deficit104(d,c,b,stats[1])for b in range(1,5)]
    assert [x[0]for x in a]==sorted([x[0]for x in a],reverse=True)
    z.append([sum(c),len(c),fp(seq),fp(c),a])
   out.append(z)
  res[k]=out
 return res
def toy104():
 assert context104('甲主治乙主治',1,1)==('甲','乙')
 assert context104('甲主治乙主治',1,2)is None
 assert context104('主治主治',0,1)is None
 assert context104('主治主治',0,0)==('','')
 assert context104('主治',1,0)is None and context104('一',0,0)is None
 f=[('f',[(0,'daiinX#da'),(1,'irX#laiinZ#dair')]),('v',[(3,'daiinX')])]
 s,p,q=pages104(f)
 assert q[:3]==[3,2,5]and p[1]==(1,7,4)
 assert windows104(s,p,1,1)==[None,('#','X'),('#','Z'),None,None]
 assert windows104(s,p,0,1)==[('','X'),('','X'),('','Z'),None,('','X')]
 assert freq104(windows104(s,p,0,1))==[3,1]
 assert deficit104([7,6,3,2],[6,5,3,3],1,1,0)[:5]==[2,1,2,13,11]
 assert deficit104([],[],1,1,0)[:5]==[0]*5
 from itertools import combinations_with_replacement
 tests=0
 for n in range(1,5):
  for d0 in combinations_with_replacement(range(2),n):
   d=freq104(d0)
   for c0 in [(),(0,),(0,0),(0,1),(0,1,2),(0,0,0,1)]:
    c=freq104(c0)
    for b in (1,2):
     best=0
     for alt in product([-1]+list(range(len(c))),repeat=n):
      if any(alt.count(t)>k for t,k in enumerate(c)):continue
      if any(len({a for x,a in zip(d0,alt)if x==y and a>=0})>b for y in set(d0)):continue
      best=max(best,n-alt.count(-1))
     bound=deficit104(d,c,b,0,0)
     assert n-best>=bound[0]
     assert deficit104(d,c,b,1,1)[1]==max(0,bound[0]-2);tests+=1
 return tests
def source():
 return (Path(sys.argv[1]).read_bytes(),{v:(Path(sys.argv[2])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))})
assert toy()and toysB()==12 and toy104()==168

def summarize(score):
 short={}
 for k,y in score.items():
  ab=[[[t[:2]for t in w[4]]for w in r]for r in y]
  short[k]=[fp(y),ab,y[1][0][:2],y[2][0][4][0][:5]]
 return [fp(score),short]
def main():
 raw=source()
 h,ms,pre=prepare104(raw)
 assert fp(pre)=='847e60ddb369df7658e70891dcb68fe63915dda9bd3d914d257054ab87c5490a'
 hh,mm,r=prepare104(raw)
 assert r==pre
 y=compute104(hh,mm)
 assert fp(y)=='6cf07b5eeeb2bf2b5fbe449b12cdd9f8d7858469c8f45a86e3cbe8c7969d2e89'
 out=summarize(y)
 assert fp(out)=='cfa4a7053fdc88cc84401637771ddaf159a51ead2ac7b67ce1a9468224332325'
 for v in (pre,out):print(ser(v).decode(),end='')
if __name__=='__main__':main()
