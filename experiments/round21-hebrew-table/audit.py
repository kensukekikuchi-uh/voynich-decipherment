"""Reproduce forward table consistency checks, not a Voynich translator."""
from pathlib import Path
from urllib.request import Request,urlopen
import sys,json,hashlib,re,unicodedata,os,itertools,random,collections
import fitz
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def digest(s):
 return hashlib.sha256(s.encode() if isinstance(s,str) else s).hexdigest()
def load(n):return json.loads((H/n).read_text())
def pp(o):return json.dumps(o,ensure_ascii=False,indent=2)+'\n'
def lock(f='LOCK'):
 for s in (H/f).read_text().splitlines():
  h,n=s.split();assert digest((H/n).read_bytes())==h,n
lock()
K=load('key.json');S=load('sources.json')
def obtain(path):
 meta=S[path];p=D/path
 if not p.exists() and '--fetch' in sys.argv:
  D.mkdir(parents=True,exist_ok=True)
  data=urlopen(Request(meta['url'],headers={'User-Agent':'Academic text verification 1.0'}),timeout=180).read()
  if not path.endswith(('.json','.html')):assert digest(data)==meta['sha256'],path
  p.write_bytes(data)
 if path.endswith('.json'):
  a=json.loads(p.read_text())['versions'][0]
  assert meta['versionTitle']==a['versionTitle'] and meta['text_sha256']==digest(json.dumps(a['text'],ensure_ascii=False,separators=(',',':'))),path
  return a['text']
 if not path.endswith('.html'):assert digest(p.read_bytes())==meta['sha256'],path
 return p
def plain(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.category(c).startswith('M'))
def hw(s):
 return ' '.join(re.sub('[^א-ת ]','',plain(s)).split())
def vw(s):
 return ' '.join(s.lower().replace('4','q').replace('-',' ').split())
def fold(t):
 return t.translate(str.maketrans('ךםןףץ','כמנפצ'))
def chars(t,extended=False):
 # Long forms before single signs. No unmarked deletion even for unknowns.
 while t:
  sym=t[0]
  if sym==' ': yield (' ',);t=t[1:];continue
  if t[:2] in ('ch','sh'):sym=t[:2]
  if extended and re.match('c[ktpf]h',t):
   opts=set(a+b for l,r in [('ch',t[1]),(t[1],'ch')] for a in K[l] for b in K[r])
   t=t[3:]
  else:
   opts=K.get('e' if extended and sym=='c' else sym,['□'])
   t=t[len(sym):]
  yield tuple(sorted(set(fold(e) for e in opts))) if extended else tuple(opts)
def step(prior,c,y):
 z=[prior[0]+1]
 for j,b in enumerate(y,1):z.append(min(prior[j]+1,z[-1]+1,prior[j-1]+int(c!=b)))
 return z
def dist(src,y,extended=False,ignore=False):
 if extended:y=fold(y)
 if ignore:y=y.replace(' ','')
 a=list(range(len(y)+1))
 for group in chars(src,extended):
  if ignore and group==(' ',):continue
  alt=[]
  for s in group:
   b=a
   for c in s:b=step(b,c,y)
   alt.append(b)
  a=list(map(min,zip(*alt)))
 return a[-1]
def brute(src,y,ex=False,ig=False):
 # wholly independent Levenshtein recurrence over all short alternatives
 if ex:y=fold(y)
 if ig:y=y.replace(' ','')
 costs=[]
 for alt in itertools.product(*chars(src,ex)):
  x=''.join(alt); x=x.replace(' ','') if ig else x
  d=[[i+j for j in range(len(y)+1)] for i in range(len(x)+1)]
  for i,u in enumerate(x,1):
   for j,v in enumerate(y,1):
    d[i][j]=d[i-1][j-1] if u==v else 1+min(d[i-1][j],d[i][j-1],d[i-1][j-1])
  costs.append(d[-1][-1])
 return min(costs)
def check():
 assert dist('okeo','האלכהא')==dist('aiin','עיין')==0
 assert dist('okco','האלכהא')==1 and dist('okco','האלכהא',True)==0
 assert dist('ch','טה')==0 and dist('cth','חתה',True)==0
 assert dist('okeo aiin','האלכהאעיין')==1 and dist('okeo aiin','האלכהאעיין',ignore=True)==0
 assert dist('oram','האמעג')==0 and dist('qdrm','בר המג',ignore=True)==0 and dist('qdirm','בר הימג',ignore=True)==0
 assert dist('g','ג')>0
 rng=random.Random(190819)
 for i in range(100):
  x=''.join(rng.choices(list(K)+['g','cth',' '],k=4))
  h=''.join(rng.choices('אבגדהוכךטף ',k=5))
  for ext in [True,False]:
   for ign in [True,False]:assert brute(x,h,ext,ign)==dist(x,h,ext,ign)
def pairdoc():
 d=fitz.open(obtain('m21v.pdf'))
 for name,fol,*ranges in load('pairs.json'):
  v=[];h=[]
  for n,lo,hi in zip(ranges[::3],ranges[1::3],ranges[2::3]):
   for b in d[n-1].get_text('dict',flags=0)['blocks']:
    for l in b['lines']:
     y=int(l['bbox'][1])
     if not lo<=y<=hi:continue
     vv=''.join(t['text'] for t in l['spans'] if 'EVA' in t['font'])
     hh=''.join(t['text'] for t in l['spans'] if re.search('[א-ת]',t['text']))
     if vw(vv):v.append(vv)
     if hw(hh):
      if n==12 and y==553:assert hh=='ו';h[-1]+=hh
      else:h.append(hh)
  src=vw(' '.join(v));tar=hw(' '.join(h))
  assert src and tar,name
  yield name,fol,src,tar
def gaps(h):
 s=h.replace(' ','')
 return {c:[sum((i==0 or s[i-1]!='ה') if c=='א' else (i==len(s)-1 or s[i+1]!='ה') for i,k in enumerate(s) if k==c),s.count(c)]for c in 'ארתט'}
def gapstats(lst):
 g=[gaps(h)for h in lst]
 return {c:[sum(a)for a in zip(*(x[c]for x in g))]for c in 'ארתט'}
def scores():
 out={}
 for n,f,x,y in pairdoc():
  vals=[dist(x,y,e,i) for e in [False,True]for i in [False,True]]
  z={'folio':f,'V_words':len(x.split()),'H_words':len(y.split()),'V_sha256':digest(x),'H_sha256':digest(y),'V_unregistered':sum('□' in a for a in chars(x)),'H_letters':len(y.replace(' ','')),'H_violations':sum(a[0] for a in gaps(y).values()),'distance':vals}
  out[n]=z
 return out
def summary():
 out=scores();grp={'calibration':list(out)[:2],'all_check':list(out)[2:],'long':list(out)[2:18]+list(out)[-2:],'stellar_in_prose':list(out)[18:-2]}
 def summed(names):
  return {'blocks':len(names),'H_letters':sum(out[n]['H_letters']for n in names),'H_graph':gapstats([y for n,f,x,y in pairdoc() if n in names]),'exact':[sum(out[n]['distance'][j]==0 for n in names)for j in range(4)],'cost':[sum(out[n]['distance'][j]for n in names) for j in range(4)]}
 return {'edition':'Wells-Bennett 1.0.1','distance_order':['basic','basic_without_spaces','expanded','expanded_without_spaces'],'totals':{k:summed(names)for k,names in grp.items()},'rows':out}
def save(n,o):
 v=pp(o);p=H/n
 if '--save' in sys.argv:p.write_text(v)
 else:assert p.read_text()==v,n
if __name__=='__main__':
 check()
 t=summary();save('alignment.json',t)
 for g,s in t['totals'].items():print(g,s)
 for k,v in t['rows'].items():print(k,v['V_words'],v['H_words'],v['distance'])
