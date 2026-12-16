import hashlib,itertools,collections,sys,re,json,math,unicodedata,fitz
from pathlib import Path
url='https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
b=Path(sys.argv[1]).read_bytes()
assert len(b)==1853132 and sha(b)=='0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160'
doc=fitz.open(stream=b,filetype="pdf")
def J(r):print(json.dumps(r,separators=(',',':'),sort_keys=True))
def spans(p):
 return [s for t in p.get_text('dict',flags=fitz.TEXT_PRESERVE_WHITESPACE)['blocks'] if 'lines'in t for l in t['lines']for s in l['spans']]
def audit98():
 p=doc[7]; groups=collections.defaultdict(list); eva=[]
 for t in spans(p):
  if t['font']=='F58':eva.append((t['origin'][-1],''.join(t['text'].split())))
  if t['font'].startswith('gkaiu'):
   for c in t['text']:
    if 0x4e00<=ord(c)<=0x9fff:groups[round(t['origin'][1])].append((t['origin'][0],c))
    elif not(c.isspace()or unicodedata.category(c)[0]=='P'):raise ValueError(ord(c))
 hs=[''.join(c for _,c in sorted(g,key=lambda item:item[0]))for _,g in sorted(groups.items())]
 es=[v for _,v in sorted(eva)]
 assert len(es)==len(hs)==8 and all(re.fullmatch(r'[a-zA-Z]+',v)for v in es)
 h=''.join(hs);raw=''.join(es);v=raw.lower()
 def occ(a,w):return [e.start()for e in re.finditer(w,a)]
 return {'han':[list(map(len,hs)),len(h),sha(h),occ(h,'主'),[ord(h[i+1])for i in occ(h,'主')]],'eva':[list(map(len,es)),len(v),sha(raw),sha(v)]+[occ(v,w)for w in ['daiin','dair','laiin']]}
def dh98():
 pic=[]
 for m in doc[6].get_images():
  obj=fitz.Pixmap(doc,m[0])
  pic.append([m[0],obj.width,obj.height,obj.n,sha(obj.samples),sorted(obj.color_count(colors=True).values(),reverse=True)[:8]])
 return pic
def traces(thr):
 out=[]
 for m in sorted(doc[6].get_images(),key=lambda m:doc[6].get_image_rects(m[0])[0].y0):
  o=fitz.Pixmap(doc,m[0]); w=o.width;data=o.samples
  cntx=collections.Counter();cnty=collections.Counter()
  for i,(r,g,b) in enumerate(zip(*[iter(data)]*3)):
   if max(r,g,b)-min(r,g,b)>=thr:
    cntx[i%w]+=1;cnty[i//w]+=1
  def seg(c,k):
   js=[j for j in sorted(c)if c[j]>=k]
   return [[u[0][1],u[-1][1]]for _,it in itertools.groupby(enumerate(js),key=lambda x:x[0]-x[1]) if (u:=list(it))]
  out.append([seg(cntx,5),seg(cnty,5),seg(cntx,15)])
 return out
def dim98():
 p=doc[7];groups=collections.defaultdict(list)
 for t in spans(p):
  if t['font'].startswith('gkaiu'):
   for c in t['text'].strip():
    groups[round(t['origin'][1])].append((t['origin'][0],c))
 hs=[''.join(c for _,c in sorted(g,key=lambda item:item[0]))for _,g in sorted(groups.items())];h=''.join(hs)
 ts=[]
 for m in sorted(doc[6].get_images(),key=lambda m:doc[6].get_image_rects(m[0])[0].y0):
  o=fitz.Pixmap(doc,m[0]);w=o.width;d=o.samples; a=collections.Counter(); b=collections.Counter()
  for i,(r,g,v)in enumerate(zip(*[iter(d)]*3)):
   if max(r,g,v)<235:a[i%w]+=1
   if max(r,g,v)-min(r,g,v)>=50:b[i%w]+=1
  ts.append([[j for j in sorted(a)if a[j]>=27],min(b),max(b),[j for j in sorted(b)if b[j]>=7]])
 return [len(h),list(map(len,hs)),[e.start()for e in re.finditer('主',h)],ts]
from fractions import Fraction as F
def affine(k,p):
 assert len(k)==len(p)>=2
 x=[F(a+b,2)for a,b in p]
 def candidate(slope):
  b=[u-slope*v for u,v in zip(x,k)]
  return [(max(b)-min(b))/2,slope,(max(b)+min(b))/2]
 m=min(candidate((x[i]-x[j])/(k[i]-k[j]))for i in range(len(x))for j in range(i))
 return [[z.numerator,z.denominator] for z in m]
def all98():
 a=audit98();p=dim98();ks=[a["han"][3],p[2],a["eva"][4],sorted(sum(a["eva"][4:],[]))]
 rows=[]
 for t in [50,120]:
  w=traces(t)
  pts=[v[0]for v in w]
  rows.append([t,pts,[affine(k,pts[i])for k,i in zip(ks,[0,0,1,2])]])
 return [a,dh98(),p[:3],rows]
J(all98())
