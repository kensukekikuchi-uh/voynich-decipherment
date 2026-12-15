"""Two reproducible readings of the same edition. Counts describe OCR, not equivalents or dialectal limits."""
from pathlib import Path
import re,subprocess,io,os,sys,collections,hashlib,json,csv,itertools,xml.etree.ElementTree as ET
from ocr import BOOK, CACHE, RANGE, PAGES, page, hashcheck
sh=lambda b:hashlib.sha256(b).hexdigest()
terms='occhigione occhigion accede acceede sciede chiede occhiar occhial'.split()
ctrl='occhi occhio olio sale'.split()
fragments='occhig ochig occig cchig'.split()
rx=re.compile(r'[^\W\d_]+', re.UNICODE)
hyphens='-\u00ad\u2010'
def hjoin(lines):
 """Tokenize words with boxes, joining only the last broken word of the line to the next top word."""
 pending=None
 for line in lines:
  used=[]
  for s,xyxy in line:
   words=rx.findall(s.lower())
   used.extend([w,[xyxy]] for w in words)
  if not used:continue
  if pending:
   if line and line[0][0][:1].isalpha():
    used[0][0]=pending[0]+used[0][0];used[0][1]=pending[1]+used[0][1]
   else:yield pending
   pending=None
  if line and line[-1][0] and line[-1][0][-1:] in hyphens:pending=used.pop()
  yield from used
 if pending:yield pending
def tess(p):
 groups=collections.defaultdict(list)
 with (CACHE/f'p{p:03d}.tsv').open(encoding='utf8')as f:
  for items in csv.reader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
   if not items or items[0]!='5' or len(items)<12:continue
   x,y,w,h=map(int,items[6:10])
   groups[tuple(items[2:5])].append((items[-1].strip(),[x,y,x+w,y+h]))
 return list(hjoin(groups.values()))
def embedded():
 a=subprocess.check_output(['pdftotext','-bbox-layout',str(BOOK),'-'])
 b=ET.fromstring(a)
 pages=b.findall('.//{*}page')
 assert len(pages)==136
 out={}
 for p in PAGES:
  lines=[]
  for line in pages[p+35].findall('.//{*}line'):
   cells=[]
   for w in line.findall('.//{*}word'):
    cells.append((w.text or '',[round(float(w.attrib[x])*210/72)for x in ('xMin','yMin','xMax','yMax')]))
   if cells:lines.append(cells)
  out[p]=list(hjoin(lines))
 return out
def flat():
 docs=subprocess.check_output(['pdftotext','-layout',str(BOOK),'-']).decode().split('\f')
 return {p:list(hjoin([[(t,[]) for t in s.split()]for s in docs[p+35].splitlines()]))for p in PAGES}
def one(w,u):
 if abs(len(w)-len(u))>1:return False
 if len(w)==len(u):return sum(x!=y for x,y in zip(w,u))==1
 if len(w)>len(u):u,w=w,u
 return any(u[:i]+u[i+1:]==w for i in range(len(u)))
def scan(layer):
 allstats={}
 for name,pp in RANGE.items():
  counts=collections.Counter()
  all_records=[]
  controls={}
  for p in pp:
   for i,(w,box) in enumerate(layer[p]):
    counts[w]+=1
    if w in ctrl and w not in controls:controls[w]=dict(p=p,idx=i,box=box,raw=w)
    tags=[]
    if w in terms:tags.append('exact')
    tags.extend('substr:'+f for f in fragments if f in w)
    if len(w)>=7:tags.extend('edit:'+u for u in terms if one(u,w))
    if tags:all_records.append(dict(p=p,idx=i,box=box,raw=w,tags=tags))
  allstats[name]=dict(n=sum(counts.values()),pages={p:len(layer[p])for p in pp},
       counts={x:counts[x] for x in terms+ctrl},diagnostics=all_records,first_control=controls)
 return allstats
def report():
 # Internal checks: linebreaks, exact target, controls, apostrophe and one edit
 test=[w for w,b in hjoin([[("nell’occhi-",[])],[("gione",[]),("sale",[])]])]
 assert test==['nell','occhigione','sale']
 assert one('occhigione','occhigion') and one('occhigione','ochigione') and one('occhigione','occhigionea')
 assert one('occhigione','occhigiOne') and not one('occhigione','occhigione') and not one('occhigione','ochigionea')
 hashcheck()
 joining='\n'.join(sh((CACHE/f'p{i:03d}.tsv').read_bytes())for i in PAGES)
 out=dict(PDF=sh(BOOK.read_bytes()),tsv_combined=sh(joining.encode()),embedded=scan(embedded()),
           tesseract=scan({p:tess(p)for p in PAGES}),flat=scan(flat()))
 for name in ('embedded','tesseract','flat'):
  for sec in RANGE:
   q=out[name][sec]
   print(name,sec,q['n'],q['counts'],'near/exact:',[(item['p'],item['raw']) for item in q['diagnostics']][:18],len(q['diagnostics']),'blank:',[p for p,n in q['pages'].items() if not n])
 return out
def photo(records):
 """Optional audit rendered to review pages only. Diagnostic spellings NOT used to choose a key."""
 from PIL import Image, ImageDraw,ImageFont
 rows={}
 for name in ('embedded','tesseract'):
  for sec in RANGE:
   z=records[name][sec]
   for item in z['diagnostics']+list(z['first_control'].values()):
    k=(item['p'],item['idx'],item['raw'],name)
    rows[k]=item
 import functools
 @functools.lru_cache(maxsize=2)
 def read(p):return Image.open(io.BytesIO(page(p))).convert('RGB')
 def save(rows,i):
  y0=0
  dst=Image.new('RGB',(1040,155*sum(len(v['box']) for k,v in rows)), 'white')
  d=ImageDraw.Draw(dst);ff=ImageFont.load_default(size=16)
  for k,item in rows:
   for b in item['box']:
    x,y,x1,y1=b
    im=read(item['p']);x0=max(0,min(im.width-850,(x+x1)//2-425)); yb=(y+y1)//2-65
    crop=im.crop((x0,yb,x0+850,yb+130))
    dst.paste(crop,(180,y0+10))
    d.rectangle((x-x0+177,y-yb+y0+6,x1-x0+183,y1-yb+y0+13),outline='#ef3540')
    d.text((8,y0+32),f'{k[3]} p{k[0]}',fill='black',font=ff);d.text((8,y0+58),f'#{k[1]} {k[2]}',fill='black',font=ff)
    y0+=155
  dst.save(f'check{i:02d}.png')
 rr=sorted(rows.items()); print(len(rr),'crop rows')
 for i in range(0,len(rr),9):save(rr[i:i+9],i//9)
if __name__=='__main__':
 out=report()
 Path('lex.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 if '--review' in sys.argv:photo(out)

