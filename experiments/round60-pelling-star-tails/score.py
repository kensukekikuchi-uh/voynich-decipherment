"""R60 numerical logs and identifiability control; optional author HTML verifies counted table."""
from collections import Counter
from pathlib import Path
import argparse,csv,hashlib,json,math,re
from PIL import Image,ImageDraw
HISTORIC_EXPECTED='f73d4254639f052eda440877c0f245db0ea53128ed9d493a7ae15a1f191c91d1'

def rows(path):
 with path.open() as f: return list(csv.DictReader(f,delimiter='\t'))

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stats(panel,answers,old_margins,answers_counts,author_html):
 data=json.loads(panel.read_text())
 ns=rows(answers)
 authors={d['folio']:(int(d['pelling_reported_tailed']),int(d['pelling_reported_other'])) for d in rows(answers_counts)}
 assert len(authors)==23
 if author_html:
  from lxml import html
  assert digest(author_html)==HISTORIC_EXPECTED
  p=html.fromstring(author_html.read_bytes())
  q=[x.text_content() for x in p.xpath('//blockquote|//pre') if 'f103r' in x.text_content() and 'f112r' in x.text_content()]
  assert len(q)==1
  raw={}
  for line in q[0].splitlines():
   m=re.match(r'(f\d+[rv]) (\d+)(?: \+ (\d+))?',line)
   if m: raw[m[1]]=(int(m[2]),int(m[3] or 0))
  assert raw==authors
  print('2016 public HTML: raw list reproduced at',digest(author_html))
 m=json.loads(old_margins.read_text())
 assert set(authors)==set(m)
 vals=[]
 for k in authors:
  a,b=authors[k]
  if sum((a,b))!=len(m[k]): vals.append([k,a,b,len(m[k])])
 print('Present faces and inventories',len(authors),sum(v[0] for v in authors.values()),sum(v[1] for v in authors.values()),sum(map(len,m.values())))
 print('Only face-total differences',vals)
 assert vals==[['f106r',15,0,16]]
 assert len(data['held'])==len(ns)==16
 assert len({(d['folio'],d['mark']) for d in data['held']})==16
 for i,d in enumerate(ns):
  assert int(d['frame'])==i+1
  assert (d['folio'],int(d['ordinal']))==(data['held'][i]['folio'],data['held'][i]['mark'])
  assert all(re.fullmatch(r'[01?]{3}',d[n]) for n in ('V','S','T'))
 for reader in ('V','S','T'):
  print('Reader',reader,','.join(d[reader] for d in ns))
  for axis,i in zip('TBD',range(3)):
   c=Counter(d[reader][i] for d in ns)
   print(axis,{k:c[k] for k in '10?'})
 for axis,i in zip('TBD',range(3)):
  both=lambda d,k: all(d[n][i]==k for n in ('S','T'))
  all3=lambda d,k: all(d[n][i]==k for n in ('S','T','V'))
  print(axis,'Masked both same',[(k,sum(both(d,k) for d in ns)) for k in '10?'],
        'all three same',[(k,sum(all3(d,k) for d in ns)) for k in '10?'])

def controls():
 rad=(40,17)
 points=[]
 for j in range(16):
  a=j*math.pi/8
  r=rad[j%2]
  points.append((round(64+r*math.sin(a)),round(53-r*math.cos(a))))
 # j=6: outline point on lower-right. Its two existing short sides are the apparent arms.
 tip=6
 tail=[points[tip],(98,93),(93,104),(86,111),(78,116),(75,124),(79,132)]
 outline=[(points[j],points[(j+1)%len(points)]) for j in range(len(points))]
 tail_edges=list(zip(tail,tail[1:]))
 y_edges=[outline[tip-1],outline[tip]]+tail_edges
 rest=[e for j,e in enumerate(outline) if j not in (tip-1,tip)]
 def raster(edges,w):
  img=Image.new('L',(128,144),245);paint=ImageDraw.Draw(img)
  for a,b in edges:paint.line((a,b),fill=41,width=w)
  return img.tobytes()
 for w in [1,2,3,4,7]:
  # Interpretation 1: trace ordinary closed star, add ornamental descender.
  ordinary=raster(outline+tail_edges,w)
  # Interpretation 2: first draw 2 arms and stem 'Y', then complete the star.
  # Exact same photographed geometry in this controlled opaque, same-ink model.
  letters=raster(y_edges+rest,w)
  assert ordinary==letters and ordinary!=raster(outline,w)
  print('Pixel-identical compatible processes, stroke width',w,hashlib.sha256(ordinary).hexdigest())

def main():
 p=argparse.ArgumentParser()
 p.add_argument('margins',type=Path)
 p.add_argument('--author-html',type=Path)
 a=p.parse_args(); q=Path(__file__).resolve().parent
 stats(q/'cases.json',q/'READINGS.tsv',a.margins,q/'COUNTS.tsv',a.author_html)
 controls()
if __name__=='__main__':main()

