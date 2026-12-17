"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c132-millet/millet.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="aed655a4dfc8a0716b1dd2da4e488d6792ea17da1a8d009c45319ff2bd690123"
spec=importlib.util.spec_from_file_location("_verified141p132",src)
p132=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p132)
fp,digest,tags,ser=p132.fp,p132.digest,p132.tags,p132.ser
p102=p132.prev.prev
input99=p102.input99
import csv,re,io,json,zipfile
from collections import defaultdict
PAGES=['f107v','f112v','f114r']
URI='https://collections.library.yale.edu/'
SHA_Y='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'
SHA_T='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
SHA_P='6888cedfa0f0d625255e02592ec4c02caf67313a2476b399918d758e5c0d742b'
SHA_W='453a8dbde48c09d4df5f1a3d3a78a323c4957d709dbf56a315402f831f615024'
def member141(archive,name,h):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  item,=[i for i in z.infolist()if i.filename=='glyph-map/'+name+'.tsv']
  assert item.file_size<80_000_000
  b=z.read(item)
 assert digest(b)==h
 return b
def cols141(b):
 return csv.DictReader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t')
def meta141(Y,T):
 assert digest(Y)==SHA_Y and digest(T)==SHA_T
 manifest=json.loads(Y);C=manifest['items']
 assert len(C)==213
 P=member141(T,'pages',SHA_P);out=[]
 for p in PAGES:
  d,=[x for x in cols141(P) if x['image']==p]
  o=d['iiif_canvas'].rpartition('/')[-1];w=int(d['width']);h=int(d['height'])
  assert d['iiif_canvas']==URI+'manifests/oid/2002046/canvas/'+o
  page,=[q for q in C if q['id']==d['iiif_canvas']]
  assert page['type']=='Canvas'and page['width']==w and page['height']==h
  assert d['yale_label']in [v for u in page['label'].values()for v in u]
  a,=[x['body']for y in page['items']for x in y['items']if x['motivation']=='painting']
  assert a['width']==w and a['height']==h
  svc,=a['service']
  assert (svc.get('@type')or svc.get('type'))=='ImageService2'
  url=URI+'iiif/2/'+o
  assert (svc.get('@id')or svc.get('id'))==url
  assert a['id']==d['iiif_image']==url+'/full/full/0/default.jpg'
  H=d.get('sha256') or d.get('image_sha256') or d.get('jpeg_sha256')
  if not H:
   H,=[x for x in d.values()if re.fullmatch('[0-9a-f]{64}',x)]
  assert re.fullmatch('[0-9a-f]{64}',H)
  out.append([p,int(o),w,h,H])
 return out
def median2(x):
 s=sorted(x);k=len(s)
 return s[(k-1)//2]+s[k//2]
def band141(p,w,h,rows):
 other=bad=n=0;loc=defaultdict(list)
 for r in rows:
  if r['image']!=p:continue
  z=re.fullmatch(re.escape(p)+r'\.([0-9]+)\.w([0-9]+)',r['word_id'])
  if not z:
   other+=1;continue
  try:x,y,u,v=[int(r[name])for name in ['ink_x0','ink_y0','ink_x1','ink_y1']]
  except (TypeError,ValueError):bad+=1;continue
  if not (0<=x<u<=w and 0<=y<v<=h):bad+=1;continue
  loc[int(z[1])].append((x,u,y+v));n+=1
 order=sorted(loc)
 centers=[median2(t for a,b,t in loc[k])for k in order]
 widths=[max(b for a,b,t in loc[k])-min(a for a,b,t in loc[k]) for k in order]
 def part(i):
  if i>len(order):return None,None
  return 20000*widths[-i]//median2(widths),len(loc[order[-i]])
 x,u=part(13);y,v=part(14)
 return [n,other,bad,len(loc),int(order==list(range(1,len(order)+1))),sum(a>=b for a,b in zip(centers,centers[1:])),x,y,u,v]
def line141(q,txt):
 assert len(q)>=13
 n,x=q[-13];row=txt[n]
 N=[]
 for t in 'CD':
  y=p132.words132(row,'L',t)
  assert ''.join(y)==x
  N.append(len(y))
 return [len(q),int([i for i,t in q]==list(range(1,len(q)+1))),len(x),*N,x.count('#'),int(x.startswith(('p','f'))),*[int(k in x) for k in ['dain','daiin','chedy']]]
def para141(tops,blocks):
 n=[len(t)for p,l,t in blocks if l]
 single={(p,l[0])for p,l,t in blocks if len(l)==1}
 s,e=[{(p,l[i])for p,l,t in blocks if l}for i in (0,-1)]
 target=('f112v',35)
 return [len(n),len(single),sum(x<=34 for x in n),sum(35<=x<=73 for x in n),*sorted(set(n))[:2],len(tops&single),*[int(target in v)for v in (s,e,single)]]
def measure141(raw,M,T):
 book,_=p102.replayB(raw);body=p102.extract(raw)
 groups,_=p102.makePositions(body)
 A={};B={}
 for tag in tags:
  pages=dict(book[tag+'L0']);A[tag]=[]
  lines=defaultdict(dict)
  for ln in raw[tag].splitlines():
   x=re.fullmatch(rb'<(f\d+[rv])\.(\d+),.P0>(.*)',ln)
   if x:lines[x[1].decode()][int(x[2])]=x[3].decode('ascii')
  for p in PAGES:A[tag].append(line141(pages[p],lines[p]))
  if tag!='RF':
   tops={(p,pages[p][-13][0])for p in PAGES}
   B[tag]=para141(tops,groups[tag+'L'+tag[0]+'0'])
 W=member141(T,'words',SHA_W)
 c=[band141(p,w,h,cols141(W))for p,o,w,h,z in M]
 return {'a':A,'b':B,'c':c}
def toys141():
 def case(i,l,z,w):
  return dict(image='a',word_id='a.'+str(i)+'.w1',ink_x0=str(l),ink_y0=str(z),ink_x1=str(w),ink_y1=str(z+1))
 x=[case(i,0,i*2,10)for i in range(1,15)]
 assert band141('a',10,30,x)==[14,0,0,14,1,0,10000,10000,1,1]
 y=[case(1,0,7,9),case(2,1,3,5),case(2,7,3,8),*x[2:],case(33,0,3,0),case('x',1,8,9)]
 assert band141('a',10,30,y)==[15,1,1,14,1,1,7000,9000,2,1]
 assert line141([(i,'pdain#chedy')for i in range(1,14)],{1:'p.dain,?.chedy'})==[13,1,11,4,3,1,1,1,0,1]
 assert para141({('f112v',35)},[('f112v',[35],'a'*34),('x',[32,33],'b'*73),('b',[],'')])==[2,1,1,1,34,73,1,1,1,1]
 return 4
def audit141(meta,measure,visual):
 assert [fp(q)for q in (meta,measure,visual)]==["9cee59667c73432b690f823a870378a1ce8b5dc174e2283067dfca822d7740b1","77a72311a0a11c4f0cc77a5b41beed465e629b445b20f93f7dd86962e1e2d1a5","485e829d5971ba762189252f822627f4f7faa68968d2367b22037b96b8c9bb9a"]
 assert [t[0]for t in meta]==PAGES
 assert set(measure["a"])==set(tags)
 obs,gates,status=visual
 for j,(name,order,sha)in enumerate([
  ('A',[1,2,0],"5c3d5881552ad936312a0925141be8742caaa21f49977e66a8319b3b5ca3bf6b"),
  ('B',[0,2,1],"2ad4f3ccc63ee8f815a524b806395be46fc973ea571a3dcef52c7c93dbe587f4")]):
  receipt=[]
  for i in order:
   p,o,w,h,s=meta[i];b,d=obs[j][i]
   assert b==obs[1-j][i][0]and b>0
   assert len(d)==8 and all(type(t)is int and t>=-1 for t in d)
   assert all(v in (-1,0,1)for v in d[-2:])
   receipt.append([o,b,w,h,s,d])
  assert fp(receipt)==sha
 c=measure["c"][1];a,b=[o[1][1]for o in obs]
 checks=[all(x[1][:2]==[47,1]for x in measure["a"].values()),c[3:6]==[47,1,0],0<c[6]<7500<=c[7]]
 checks.extend(d[:2]==[47,13]and d[2]>0 and d[-2:]==[1,1] for d in (a,b))
 assert gates==list(map(int,checks))
 assert status==(0 if not all(gates) else 1 if a[5]==b[5]==0 else 2 if min(a[4],b[4])>0 else 0)
def main():
 assert toys141()==4
 if sys.argv[1:]==['--toys']:print('Synthetic layout and text checks passed.');return
 meta,m,v=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit141(meta,m,v)
 if sys.argv[1:]==['--aggregates']:print('Vote digests, metadata and registered decision verified.');return
 assert len(sys.argv)==4,'use YALE_JSON ATLAS_ZIP IVTFF_DIR'
 y,t=[Path(arg).read_bytes() for arg in sys.argv[1:3]]
 assert meta141(y,t)==meta
 raw={v:(Path(sys.argv[3])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 assert measure141(raw,meta,t)==m
 print('Source metadata and coordinates reproduced. Visual judgements are inputs, not inferred.')
if __name__=='__main__':main()
