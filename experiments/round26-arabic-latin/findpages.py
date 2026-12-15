from check import *
import gzip
ix=json.load(gzip.open(D/'m26canonh.json.gz'))
text=gzip.open(D/'m26canonh.txt.gz').read()
print(len(ix),ix[-1],len(text),len(text.decode()))
def f(s):
 s=s.lower().replace('t','i').replace('f','s').replace('j','i').replace('u','v')
 s=re.sub('[^a-z]+','',s)
 return C.Counter(s[i:i+7] for i in range(len(s)-6))
strtext=text.decode();dots=[f(strtext[b:e]) for b,e,x,y in ix]
for book in src('la'):
 m,t,h,p=lines(book,1)
 for pg in ['67r','66r','73v','169r','185v','206v','215v','216r','233r','431r','509v','510v','534v']:
  ss=norm([s for s,l in zip(t,p) if l[:-1]==pg])
  if not ss:continue
  c=f(ss); g=int(pg[:-1])*2+34+(pg[-1]=='v')
  vals=[(sum((c&dots[i]).values()),i)for i in range(g-42,g+30)]
  print(pg,g,sorted(vals,reverse=True)[:3])

