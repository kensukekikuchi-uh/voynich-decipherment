"""Reduce Ryan Allen's CC BY 4.0 glyph map to one geometric record per line.
Credits: Ryan Allen, Voynich glyph map, ryanallen.com/voynich.
Yale University Library Beinecke MS 408. Transcription ZL3b.
"""
from pathlib import Path
import csv,zipfile,os,re,io,hashlib,json,statistics as st
from collections import defaultdict,Counter
MAP_SHA='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
B=Path(__file__).resolve().parent
def tab(z,name):
 return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+name+'.tsv'),encoding='utf-8'),delimiter='\t')
def extract():
 meta=json.loads((B/'transcription_sources.json').read_text())['ZL']
 n=meta['source'];path=next(p for p in [Path(os.environ.get('IVTFF_DIR',str(B)))/n,B.parent/n,B.parent/'structure'/n] if p.exists())
 assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
 panels=json.loads((B/'margins.json').read_text())
 loc={}
 for row in path.read_text(encoding='latin1').splitlines():
  m=re.fullmatch(r'<(f[^.>]+)\.(\d+),.P0>\s*(.*)',row)
  if not m or m[1] not in panels:continue
  k,n,s=m.groups();txt=re.sub('<[^>]*>','',s).lstrip(" {")
  init=txt[0] if txt and txt[0] in 'abcdefghijklmnopqrstuvwxyz' else None
  loc[k+'.'+n]=[k,int(n),int('<%>'in s),None if not init else int(init in 'pfkt')]
 assert len(loc)==1080
 fn=Path(os.environ.get('GLYPH_MAP','/tmp/vm-units/glyph.zip'))
 assert hashlib.sha256(fn.read_bytes()).hexdigest()==MAP_SHA
 source={x['file'][:-4]:x['ref'] for x in json.loads((B/'star_plates.json').read_text())[1:]}
 with zipfile.ZipFile(fn) as z:
  pages={r['image']:r for r in tab(z,'pages') if r['image'] in panels}
  assert len(pages)==23
  for k,p in pages.items():assert p['iiif_image'].split('/')[5]==source[k].split('/')[-1]
  ids={};ink=defaultdict(list);trust=Counter()
  for r in tab(z,'words'):
   if r['locus'] not in loc:continue
   l=r['locus'];k=r['image'];assert k==loc[l][0]
   if r['ink_x1']:ink[l].append(1000*float(r['ink_x1'])/float(pages[k]['width']))
   if int(r['word'])<=3:
    ids[r['word_id']]=(l,k,int(r['word']));trust[r['trust']]+=1
  y=defaultdict(list);fy=defaultdict(list)
  for r in tab(z,'letters'):
   if r['word_id'] not in ids or not r['cy']:continue
   l,k,j=ids[r['word_id']]
   val=28+1260*float(r['cy'])/float(pages[k]['height'])
   y[l].append(val)
   if j==1:fy[l].append(val)
 result={k:[] for k in panels}
 def med(v):return round(st.median(v),3) if v else None
 for l,(k,n,p,i) in loc.items():
  result[k].append([n,med(y[l]),med(fy[l]),round(max(ink[l]),3) if ink[l] else None,p,i])
 return dict(lines=result,trust=trust)
if __name__=='__main__':
 a=extract()
 print(a['trust'],sum(bool(r[1]) for v in a['lines'].values() for r in v))
 Path('lines.json').write_text(json.dumps(a,separators=(',',':'))+'\n')
