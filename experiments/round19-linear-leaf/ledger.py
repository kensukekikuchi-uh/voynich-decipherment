"""Static reimplementation of the 71-row binary contingency test plus physical line audit. No code invoked from third-party archives."""
import math,json,re,ast,sys,os,hashlib,zipfile
from pathlib import Path
from collections import Counter, defaultdict
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent
D=Path(os.getenv("VOY_MARG_DATA",H/"inputs")).resolve()
sys.path.insert(0,str(H.parent/'round16-sherwood'))
from ava import corpus,sha
for lock in ('conditions.lock','prior.lock'):
 for ln in (H/lock).read_text().splitlines():
  chk,fn=ln.split()
  assert sha(H/fn)==chk,fn
imgs=json.loads((H/'images.json').read_text())
F=sorted(imgs,key=lambda k:(int(k[1:-1]),k[-1]))
assert len(F)==122
orig={k for k in F if int(k[1:-1])<=57}
extra=set(F)-orig
commit='c11c64137ff319d4fe30ef69970e8ec616fcd2c4'
url='https://codeload.github.com/Workwrite-Niidome/voynich-manuscript-analysis/zip/'+commit
zipfile0=D/'m19Nii.zip';arc='b28c1c3332812a9ea680ff85fc92f564440deed9daa72c1b03686e1b30c3dbb4'
if '--fetch' in sys.argv and not zipfile0.exists():
 D.mkdir(exist_ok=True,parents=True)
 b=urlopen(Request(url,headers={'User-Agent':'Public transcription comparison'}),timeout=120).read()
 assert hashlib.sha256(b).hexdigest()==arc
 zipfile0.write_bytes(b)
assert sha(zipfile0)==arc
z=zipfile.ZipFile(zipfile0)
def get(n):
 return z.read('voynich-manuscript-analysis-'+commit+'/'+n)
srcs=['archive/data/RF1b-e.txt','archive/scripts/top5_validation.py','analysis/validation/top5_morpheme_validation.md','analysis/morphology/morpheme_physical_features.md','FINAL_PAPER_v3.md','README.md']
source={'url':url,'archive_sha256':arc,'members':{n:hashlib.sha256(get(n)).hexdigest() for n in srcs}}
assert source['members'][srcs[0]]==json.loads((H.parent/'round16-sherwood/transcriptions.json').read_text())['RF']['sha256']
astsrc=ast.parse(get(srcs[1]).decode())
def get_ids(name):
 z=[n.value for n in astsrc.body if isinstance(n,ast.Assign) and any(a.id==name for a in n.targets if isinstance(a,ast.Name))]
 assert len(z)==1
 obj=ast.literal_eval(z[0]);assert isinstance(obj,set) and all(re.fullmatch('f[0-9]+[rv]',i) for i in obj)
 return obj
lin,bro=get_ids('LINEAR_LEAVES'),get_ids('BROAD_LEAVES')
assert not lin&bro and lin|bro<=orig
known=lin|bro
def origvals():
 # Match the release's sequence; its regex strips all angle-bracket groups before the replacement of <->.
 out=defaultdict(list);num=Counter();all_loc=defaultdict(list)
 for line in get(srcs[0]).decode().splitlines():
  x=line.strip()
  if (m:=re.match(r'<(f\d+[rv])>',x)):
   out[m[1]]=[];continue
  if not(m:=re.match(r'<(f\d+[rv])\.(\d+)',x)):continue
  q,n=m.groups();text=x[x.index('>')+1:].strip()
  s=re.sub(r'\{[^}]*\}', '',text)
  s=re.sub(r'@\d+;?','',s)
  s=re.sub('<[^>]*>','',s)
  s=s.replace('<->','.')
  s=re.sub("[,?!;']",'',s)
  seq=[w for w in re.split(r'[.\s]+',s) if re.fullmatch('[a-z]+',w)]
  out[q].extend(seq)
  for i,w in enumerate(seq,1):
   if w=='ty':all_loc[q].append([n,i])
 return {k:{'n':len(out[k]),'token':out[k].count('ty'),'at':all_loc[k]} for k in F}
def strict(s):
 d=corpus(s)
 out={}
 for f in F:
  toks=[(n,i,w) for n,i,w in d.get(f[1:],[]) if re.fullmatch('[a-z]+',w)]
  hits=[[n,i] for n,i,w in toks if w=='ty']
  out[f]={'n':len(toks),'token':len(hits),'at':hits}
 return out
def table(a,b,c,d):
 n=a+b+c+d;A=a+b;B=a+c
 # Condition on both marginals; integer numerators share one denominator.
 h={i:math.comb(B,i)*math.comb(n-B,A-i) for i in range(max(0,A+B-n),min(A,B)+1)}
 den=math.comb(n,A)
 assert sum(h.values())==den
 one=sum(x for i,x in h.items() if i>=a)
 two=sum(x for i,x in h.items() if x<=h[a])
 def q(u,v):return u/v if v else None
 return {'cells':[a,b,c,d],'n':n,'n_ty':A,'n_thin':B,'PPV':q(a,A),'absent_p':q(c,n-A),'difference':(a/A-c/(n-A) if 0<A<n else None),'odds':q(a*d,b*c),'sensitivity':q(a,B),'specificity':q(d,n-B),'one':one/den,'two':two/den,'fraction':[one,two,den]}
def statistic(DT,include,classes):
 a,b,c,d=[[] for i in range(4)];miss=[];absent=[]
 for p in F:
  if p not in include:continue
  r=DT[p]
  if r['n']<3:absent.append(p);continue
  has=r['token']>0
  if p not in classes:miss.append(p);continue
  ((a if classes[p] else b) if has else (c if classes[p] else d)).append(p)
 ret=table(*map(len,[a,b,c,d]))
 ret.update(with_thin=a,with_other=b,missing=miss,insufficient=absent)
 return ret
assert table(4,1,12,54)['odds']==18
M={'Public':origvals()}
for k in ('RF','ZL','IT','VT'):M[k]=strict(k)
classes={p:p in lin for p in known}
groups={'original71':known,'other41':orig-known,'extra10':extra,'transfer':(orig-known)|extra,'original112':orig,'any':set(F)}
def main():
 result={'source':source,'title_labels':classes,'release_table':table(4,1,12,54),'surfaces':M}
 for name,dt in M.items():
  a=statistic(dt,orig,classes)
  result[name]=a
  print(name,a['cells'],a['odds'],a['two'],'|',[(q,x['at']) for q,x in dt.items() if x['token']])
 (H/'ledger.json').write_text(json.dumps(result,indent=1,sort_keys=True)+'\n')
 print(sha(H/'ledger.json'))
if __name__=='__main__':main()
