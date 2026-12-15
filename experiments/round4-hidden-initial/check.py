from pathlib import Path
from itertools import groupby,product
from hashlib import sha256
import sys,json,os,random,re
B=Path(__file__).resolve().parent
A=B.parent/'round4-order'
def read(n):return json.loads(n.read_text())
def signs():
 p=Path(os.environ.get('ORDER_CACHE','/tmp/voy_ord'))/'hexham.txt'
 assert sha256(p.read_bytes()).hexdigest()==read(A/'texts.json')['hexham']['text_sha256']
 txt=' '.join(' '.join(p.read_text().split('\n')[168:194]).split()).split('In primis ')[1].replace('d. Summa 48 s. 7 d. Item ','d.; Item ')
 out=[]
 for line in txt.split(';')[:79]:
  ws=line.replace('/',' ').split()
  if ws[0]=='Item':ws=ws[1:]
  if ws[0].isdigit()or ws[0]=='I':ws=ws[1:]
  assert re.fullmatch('[a-zA-Z]{2}',ws[0][:2])
  out.append(ws[0][:2].lower())
 return out
def minseq(cells):
 # Candidate intersections shrink monotonically; starting the next segment later cannot cost more.
 best=None;n=0
 for cell in cells:
  if best is None or not (best&cell):
   best=set(cell);n+=1
  else:best&=cell
 return n
def bounds(g):
 seq=[v for v in g if len(v)]
 d=[minseq(x)for x in seq];allseq=sum(seq,[])
 return dict(clear=len(allseq),sections=len(seq),within_min=1+sum(z-1 for z in d),as_bound=minseq(allseq),segments=d)
def run():
 x=read(B/'settings.json');ref=x['reference'];out={}
 assert [t[0]for t in x['hex_2']]==[r[1]for g in ref['hexham'].values()for r in g]
 out['G']=bounds([[set((u,v))for _,u,v in ref['glasgow']]])
 out['H']=bounds([[set(t)for t in x['hex_2']]])
 for s in [*x['v'],'union']:
  q={}
  for tag,section,panels in [('lf15','lf',x['p15']),('lf19','lf',x['p19']),('lc15','lc',x['p15']),('lc19','lc',x['p19']),('q20','lines',x['p20'])]:
   for j in ((3,4) if tag=='q20'else (3,)):
    ds=[g[section] for k,g in x['v'].items()if s=='union'or s==k]
    g=[]
    for k in panels:
     cells=[]
     for rows in zip(*(r.get(k,[])for r in ds),strict=True):
      assert len(set(r[0]for r in rows))==1
      vals={v for row in rows for v in (row[2],row[j])}
      if None not in vals:cells.append(vals)
     g.append(cells)
    q[tag+('_words'if j==4 else '')]=bounds(g)
  out[s]=q
 return out
def test():
 rng=random.Random(730861)
 for i in range(300):
  cells=[set(rng.sample('abcd',rng.randint(1,3)))for k in range(rng.randint(1,7))]
  assert minseq(cells)==min(sum(1 for _,v in groupby(z))for z in product(*cells))
def build():
 for t in (B/'fixed.txt').read_text().strip().splitlines():
  dg,n=t.split(None,1);assert sha256((B/n).read_bytes()).hexdigest()==dg
 x=read(A/'initials.json');x['hex_2']=signs()
 return x
if __name__=='__main__':
 if '--build'in sys.argv:
  (B/'settings.json').write_text(json.dumps(build(),separators=(',',':'))+'\n')
  q=run();(B/'result.json').write_text(json.dumps(q,indent=1)+'\n')
  for s,d in q.items():print(s,d if s in ('G','H')else {k:(v['clear'],v['within_min'],v['as_bound'])for k,v in d.items()})
 if '--raw'in sys.argv:assert build()==read(B/'settings.json')
 assert __debug__;test();assert read(B/'result.json')==run()
 print('OK: computed results and 300 short arrays brute-forced.')
