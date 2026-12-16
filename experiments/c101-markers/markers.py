"""C101-A | A separate public edition and limited marker test."""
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
def bounds101(wa,old):
 out={}
 for marker,k in [('Z',10),('T',11)]:
  r=wa['W1'][3];hist=r[k]
  assert sum(hist)==r[0]==359 and sum(i*f for i,f in enumerate(hist))==r[k-6]and sum(hist[1:])==r[k-4]
  need=[max(0,sum(hist[t:])-29)for t in (1,2,3,9)]
  res={}
  for name,x in old.items():
   z=[]
   for v in x[3:]:
    vals=v[0]
    dif=[max(0,m-j)for m,j in zip(need,vals)]if min(vals)>=0 else [-1]*4
    z.append([dif,max(dif)])
   res[name]=z
  out[marker]=[need,res]
 return out

def main():
 assert toy()
 data=Path(sys.argv[1]).read_bytes()
 prior=Path(sys.argv[2]).read_bytes().splitlines(keepends=True)[-1]
 assert digest(prior)=='47a2731a59597a7202e1e4f8bca902b3a37284d0f3dea6aa2c5f9896e1ca19c1'
 g,p=prep(data)
 assert fp(p)=='fc0706ec220b3ee6b517db3628cc5eb74fe6550be40952fc8cb4442f2cfca8f3'
 g0,v=prep(data)
 assert v==p
 x=measures(g0)
 assert fp(x)=='bdfdd996a525d97b8463dfd07146ce3ae093758fdeae329bf1d543adc99673af'
 w=bounds101(x,json.loads(prior))
 assert fp(w)=='aa56844f3022db344f38df5f2107c6256470b369c7b707f3917f000b038f5381'
 for line in (p,x,w):print(ser(line).decode(),end='')
if __name__=='__main__':main()
