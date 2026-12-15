"""Count primary OKE across Table 7, TT, IT and ZL. No search on any other MS408 face."""
import sys,os,html,re,subprocess,json
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
D=Path(__file__).resolve().parent;B=D.parent/'round2-balnea'
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study
TT='https://www.voynich.com/pages/f84v.htm'
H='https://www.scribd.com/document/585411420/Voynich-10-The-Text-to-the-Ponds-at-Page-f84v-in-the-Voynich-Manuscript'
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
L=Path(os.environ.get('BALNEA_CACHE','/tmp/voy_balnea'))
HKEY='a3345303ffa5693d67bd7d98f6066b17aeb30bc097e9de9fb7573eecc71d10ff'
TTKEY='e6890e20e07cf346e20e909316e5a1422fcc127f718bd65a1f0c157358283931'
N=['N1','N2'];P=['P'+str(i) for i in range(1,40)];X=['X'+str(i)for i in range(19,23)];Y=['Y'+str(i)for i in range(30,36)]
KEYS=N+P+X+Y
TARGET=['X19','Y30','Y35']
def pin():
 for l in (D/'START').read_text().splitlines():
  h,f=l.split('  ',1)
  assert sha256((D/f).read_bytes()).hexdigest()==h
def read(file,url,h=None):
 if file.exists():b=file.read_bytes()
 else:
  if '--fetch' not in sys.argv:raise FileNotFoundError(file)
  b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','100',url])
 if h is not None:assert sha256(b).hexdigest()==h
 if not file.exists():
  file.parent.mkdir(parents=True,exist_ok=True)
  with file.open('xb')as f:f.write(b)
 return b
from html.parser import HTMLParser
class Reader(HTMLParser):
 def __init__(self):super().__init__();self.off=False;self.l=[]
 def handle_starttag(self,tag,a):
  if tag in ('script','style'):self.off=True
 def handle_endtag(self,tag):
  if tag in ('script','style'):self.off=False
 def handle_data(self,s):
  if s.strip()and not self.off:self.l.append(s.strip())

def table():
 r=Reader();r.feed(read(C/'richter.html',H).decode())
 i=next(j for j,line in enumerate(r.l)if line.startswith('Table 7'))
 rows=[' '.join(z.split())for z in r.l[i-41:i]]
 assert sha256('\n'.join(rows).encode()).hexdigest()==HKEY
 d={}
 for l in rows:
  x=re.fullmatch(r'<f84v\.([PN])\.(\d+);H>\s*(.*)',l)
  t,n,s=x.groups();p,_,tail=s.partition('{figure}')
  d[t+n]=re.findall('[a-z]+',p.lower())
  if tail:
   key=('X' if int(n)<30 else 'Y')+n
   d[key]=re.findall('[a-z]+',tail.lower())
   assert len(d[key])==1
 assert set(d)==set(KEYS)
 return {k:d[k]for k in KEYS}
def tt():
 s=read(C/'TT-f84v.htm',TT,TTKEY).decode('latin1')
 r=re.findall('<FONT FACE="EVA Hand 1">(.*?)</FONT>',s,re.S)
 assert len(r)==43
 a=[z.lower().split()for z in r[:41]]
 for text,count in zip(r[-2:],[4,6]):
  labels=[w.lower().split()for w in text.split(',')]
  assert len(labels)==count
  a+=labels
 assert len(a)==51 and sum(map(len,a))==337
 assert all(re.fullmatch('[a-z]+',w) for row in a for w in row)
 return dict(zip(KEYS,a))
def ivtff(ed,split):
 r=study.read(ed,split)[1]
 rows=[r['f84v.'+str(i)]for i in range(1,52)]
 assert [x['kind']for x in rows]==['P1']*2+['P0']*39+['Pb']*10
 return {k:[w.replace(',','') for w in v['w']]for k,v in zip(KEYS,rows)}
def counts(d,keys):
 w=[(k,i+1,t)for k in keys for i,t in enumerate(d[k])]
 valid=[(k,i,t)for k,i,t in w if re.fullmatch(r'[a-z]+',t)]
 hit=[(k,i,t)for k,i,t in valid if 'oke' in t]
 data=dict(groups=len(w),readable=len(valid),invalid=[[k,i]for k,i,t in w if not re.fullmatch(r'[a-z]+',t)],literal=sum(t=='oke'for k,i,t in hit),all=len(hit),nstrings=len(set(t for k,i,t in hit)),occurrences=sum(t.count('oke') for k,i,t in hit),oke_start=sum(t.startswith('oke')for k,i,t in hit),qoke_start=sum(t.startswith('qoke')for k,i,t in hit),other=sum(not t.startswith(('oke','qoke'))for k,i,t in hit))
 assert data['all']==data['oke_start']+data['qoke_start']+data['other']
 return data
def evaluate(d,h):
 areas={'all':KEYS,'intro':N,'body':P,'right':X+Y}
 lab={}
 for k in X+Y:
  word=d[k][0]
  if len(d[k])!=1 or not re.fullmatch('[a-z]+',word):lab[k]=None
  else:lab[k]=dict(contains_oke='oke'in word,starts_ok_oc=word.startswith(('ok','oc')))
 return dict(breakdown={k:counts(d,v)for k,v in areas.items()},line_hits={k:counts(d,[k])['all']for k in d},right=lab,water_forms={k:d[k]for k in TARGET},changed_rows_vs_H=[k for k in d if d[k]!=h[k]],changed_joins_vs_H=[k for k in d if ''.join(d[k])!=''.join(h[k])])
def latin():
 ob=json.loads((B/'observations.json').read_text())
 t=json.loads((B/'topics.json').read_text())
 old=json.loads((B/'token_ids.json').read_text())['edition']['exact']
 mm={r['A']:r['M'] for r in t if not r['uncertain']}
 book={};records={}
 for row in sorted(json.loads((B/'sources_BT.json').read_text()),key=lambda q:int(re.search(r'\d+',q['file'])[0])):
  n=int(re.search(r'\d+',row['file'])[0])
  s=read(L/row['file'],row['url'],row['sha256']).decode()
  raw=[html.unescape(t)for t in re.findall(r'<ul id="nav"><li><a [^>]*>(.*?)</a>',s)]
  words=[z.lower()for w in raw for z in re.findall(r'[a-zA-Z]+',w)]
  ids=[book.setdefault(w,len(book)+1)for w in words];assert ids==old[str(n)]
  found=[w for w in words if re.fullmatch(r'aqu(?:a|ae|e|am|as|is|arum)(?:que|ve|ne)?',w)]
  def feature(ed,k):return {'G':'G'in ob[ed][str(k)][2],'r':'r'in ob[ed][str(k)][3]}
  records[n]=dict(n=len(words),aqua=Counter(found),A=feature('A',n),M=feature('M',mm[n]) if n in mm else None)
 assert len(records)==30
 out={}
 for ed in ('A','M'):
  data=[v for v in records.values()if v[ed]is not None]
  out[ed]={}
  for f in ('G','r'):
   stats={}
   for x in (True,False):
    vv=[a for a in data if a[ed][f]==x]
    stats['yes' if x else 'no']=dict(total=len(vv),any_aqua=sum(bool(a['aqua']) for a in vv),count_aqua=sum(sum(a['aqua'].values())for a in vv))
   out[ed][f]=stats
   assert min(u['total']for u in stats.values())<5
 return dict(plates=out,chapters=records,eligible_for_transfer=False)
def main():
 pin();h=table();d={'H':h,'TT':tt()}
 for ed in ('IT','ZL'):
  for split in (False,True):d[ed+('-split'if split else '-join')]=ivtff(ed,split)
 res=dict(H=H,H_sha_normalized=HKEY,TT=TT,TT_sha=TTKEY,IVTFF={n:study.triples.HASH[n]for n in ('ZL3b-n.txt','IT2a-n.txt')},specified_right=TARGET,analyses={k:evaluate(v,h)for k,v in d.items()},external=latin())
 for k,v in res['analyses'].items():
  print(k,v['breakdown']['all'],v['changed_rows_vs_H'][:10])
 print(res['external']['plates'])
 s=json.dumps(res,ensure_ascii=False,indent=1)+'\n'
 p=D/'result.json'
 if '--record' in sys.argv:
  with p.open('x') as f:f.write(s)
 else:assert p.read_text()==s
 print(sha256(s.encode()).hexdigest())
if __name__=='__main__':main()
