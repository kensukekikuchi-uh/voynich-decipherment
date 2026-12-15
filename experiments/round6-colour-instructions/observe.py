"""Per-site color summaries, packet controls, context and exact search. No transliteration regularization of proposed readings beyond explicit sensitivity."""
from acquire import V,D,Path,path,Image,sha
import numpy as np,json,re,statistics,csv,zipfile,io
from collections import Counter
def emit(name,obj):
 s=json.dumps(obj,indent=1,sort_keys=True,ensure_ascii=False)+'\n';p=Path(name)
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
def color(r,g,b):
 if g-r>=5 and g-b>=5:return 'green'
 if b-r>=5 and b-g>=1:return 'blue'
 if r-g>=24 and r-b>=30:return 'red family'
 return 'unclassified'
def obs():
 key=json.load(open('key.json'));raw=[l.strip().split('|') for l in Path('READER.md').read_text().splitlines() if re.match(r'^\d\d\|',l)]
 assert len(raw)==29
 summaries={};cols={'COL':Counter(),'LET':Counter(),'native':Counter(),'decoy':Counter()}
 for k,reading,_ in raw:
  d=key[k];x,y,w,h=d['roi'];x+=w//2;y+=h//2
  im=np.array(Image.open(path(d['folio'])))
  tags=[(x,y)] if k!='27' else [(1958,1938),(1954,1984)]
  group={'C':'decoy','F':'LET','L':'native','P':'native'}.get(d['name'],'COL')
  cols[group][reading]+=1
  def get(x,y,i):
   m=np.median(im[y-i:y+i+1,x-i:x+i+1],axis=(0,1))
   return {'median':m.astype(int).tolist(),'category':color(*m)}
  summaries[k]=dict(category=group,reading=reading,locations=[{'x':x,'y':y,**{str(2*i+1):get(x,y,i) for i in [7,12,22]}} for x,y in tags])
  print(k,d['folio'],d['name'],reading,[(row['25']['median'],row['25']['category']) for row in summaries[k]['locations']])
 print(cols)
 emit('color.json',{'totals':cols,'samples':summaries})
def trans():
 files=dict(ZL='../ZL3b-n.txt',IT='../structure/IT2a-n.txt',VT='../structure/VT0e-n.txt',RF='../structure/RF1b-e.txt',GC='../calendar/GC2a-n.txt')
 hashes=dict(ZL='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',IT='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',VT='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',RF='e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',GC='b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f')
 o={}
 for k,v in files.items():
  p=Path(v)
  if not p.exists():p=Path(p.name)
  assert sha(p)==hashes[k]
  alphabet='non-EVA' if k=='GC' else 'EVA'
  report=dict(source='https://www.voynich.nu/data/'+p.name,sha256=hashes[k],alphabet=alphabet,f2r=[],controls={})
  q=['ytoail','ios.an.on']
  if k!='GC':
   report.update({m:{z:[] for z in q} for m in ['exact','literalAnywhere','relaxed']})
  i=0
  for line in p.read_bytes().decode('latin1').splitlines():
   m=re.match(r'^<([^,>]+),([^>]+)>\s*(.*)$',line)
   if not m:continue
   locus,style,txt=m.groups()
   if not locus.startswith('f'):continue
   i+=1
   if locus.startswith('f2r.'):
    report['f2r'].append(locus)
    if locus in ['f2r.14','f2r.15']:report['controls'][locus]=txt
   if k=='GC':continue
   t=re.sub(r'<![^>]*>','',txt).replace('<%>','').replace('<$>','').strip()
   # preserve interruptions, brackets, uncertain sign, colon and special syntax as barriers
   for z in q:
    if z==t:report['exact'][z].append(locus+','+style)
    if z in t:report['literalAnywhere'][z].append(locus+','+style)
    if z.replace('.','') in re.sub(r"[.,'{}]","",t):report['relaxed'][z].append(locus+','+style)
  report['loci']=i;o[k]=report
  print(k,i,report.get('relaxed',{}),report['controls'])
 d=V/'glyph.zip'
 if not d.exists():d=D/'glyph.zip'
 assert sha(d)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 with zipfile.ZipFile(d) as z:
  rows=[r for r in csv.DictReader(io.StringIO(z.read('glyph-map/words.tsv').decode()),delimiter='\t') if r['page']=='f2r']
  def stat(rr):return list(map(float,np.round(np.percentile(rr,[25,50,75]),1)))
  o['bodyGeometry']=dict(nWords=len(rows),loci=sorted(set(r['locus'] for r in rows)),inkHeightQuartiles=stat([int(r['ink_y1'])-int(r['ink_y0']) for r in rows]),yAnchorToNextQuarter=stat([np.median([int(r['ink_y1']) for r in rows if r['locus']==f'f2r.{i+1}'])-np.median([int(r['ink_y1']) for r in rows if r['locus']==f'f2r.{i}']) for i in list(range(1,7))+list(range(8,13))]))
 print(o['bodyGeometry']);emit('text.json',o)
if __name__=='__main__':obs();trans()
