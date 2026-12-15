"""Select the first eligible item by source position; never use agreement with an authored solution."""
from keys import *
def lock():
 for row in (D/'START').read_text().splitlines():
  h,n=row.split('  ',1)
  assert c.sha((D/n).read_bytes())==h
def rank(v):
 return (v['leaf'],v['face'][-1],int(v['loc'].split('.')[1]),v['span'][-1]=='п',v['j'])
def unit(v):return v['span'],v['j']
def visible(slots,ed):
 def no_author(t):return {k:v for k,v in t.items()if k!='c'}
 return {unit(t):no_author(t) for t in c.align(slots,ed,False)[1]if t['leaf']in {4,5,9}}
def choose(slots,key,excluded):
 a=visible(slots,'ZL');b=visible(slots,'IT')
 raws={ed:c.study.read(ed,False)[1]for ed in ('ZL','IT')}
 for v in sorted(a.values(),key=rank):
  span,j=unit(v)
  q=[(span,j+i)for i in range(3)]
  if not all(k in a and k in b and a[k]['w']==b[k]['w']and a[k]['loc']==b[k]['loc']for k in q):continue
  ws=[a[k]['w']for k in q]
  if set(ws)&excluded:continue
  pred=[apply(w,key)for w in ws]
  if any(not x or len(x)<2 for x in pred)or not 9<=sum(map(len,pred))<=22:continue
  valid=True
  for ed in ('ZL','IT'):
   spans=c.words(raws[ed][v['loc']])
   if span[-1]in 'лп':
    src=spans[0 if span[-1]=='л'else 1]
    assert src[j-1:j+2]==ws
   else:
    if any(j<=sum(map(len,spans[:k]))<j+2 for k in range(1,len(spans))):valid=False
  if valid:return dict(span=span,j=j,location=v['loc'],words=ws,prediction=pred)
 return None
if __name__=='__main__':
 lock();s,_=c.parse(c.load());key,excluded,tr=verify(s)
 first=choose(s,key,excluded)
 text=json.dumps(first,ensure_ascii=False,indent=1)+'\n'
 p=D/'anchor.json'
 if '--record'in sys.argv:
  with p.open('x')as f:f.write(text)
 else:assert text==p.read_text()
 print(text)
