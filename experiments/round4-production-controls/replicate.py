"""Audit a preselected, deliberately mixed group of medical codices. Requires Pillow and curl."""
from design import *
import sys,random,subprocess,os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
BASE=Path(__file__).resolve().parent
def read(fname):return json.loads((BASE/fname).read_text())
def put(fname,x):(BASE/fname).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def blind():
 seq=[(k,n,g)for k,n,g in selections()if g!='recto'];random.Random(30261021).shuffle(seq)
 return {str(i).zfill(2):s for i,s in enumerate(seq,1)}
def sources(where):
 for code,ident in CODES.items():
  yield where/(ident+'.xml'),'https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/'+ident+'/'
  yield where/(code+'.json'),'https://cudl.lib.cam.ac.uk/iiif/'+ident
def entries(where):
 views={k:indexes(where,k)for k in CODES}
 # Structural opportunity check based on the specific items, not merely the manuscript title.
 root=ET.parse(where/(CODES['J']+'.xml')).getroot()
 for e in root.iter():e.tag=e.tag.split('}')[-1]
 p=root.find('.//msDesc').findall('./msPart')[3]
 text=lambda e:' '.join(''.join(e.itertext()).split())if e is not None else ''
 x={text(v.find('./locus')):text(v) for v in p.findall('./msContents/msItem')}
 assert 'Medical recipes' in x['145r-150r'] and 'smalache (continued)' in x['145r-150r']
 assert 'Medical recipes' in x['135r-136v'] and 'epidemiae' in x['137r-139r']
 assert 'perhaps copied' in text(p.find('./physDesc/handDesc')) and '134' in text(root.find('.//msDesc/physDesc/objectDesc/supportDesc/foliation'))
 ratings=read('ratings.json');rect=read('rectos.json');r=blind()
 assert set(ratings)==set(r)and set(rect)==set(RECTOS)
 for name,u in [*r.items(),*[(f'J{v}',('J',v,'recto'))for v in RECTOS]]:
  k,n,g=u
  unit=k
  if k=='J':
   a=int(n[:-1]);unit='J'+str(2 if a<70 else 3 if a<124 else 4)
  v=views[k][n]
  row=dict(mask=name,unit=unit,folio=n,group=g,viewer=v['view'],jpg=v['iiif']+'/full/1600,/0/default.jpg')
  if g=='recto':
   grade,note,x,y=rect[n]
   row.update(rating=grade,note=note,roi_xywh=[x,y,85,70])
  else:row.update(ratings[name])
  yield row
def fname(row):
 return (''if row['group']=='recto'else 'src')+row['mask']+'.jpg'
def fetch(pair):
 path,url=pair
 if path.exists():return
 tmp=path.with_name(path.name+'.partial')
 subprocess.run(['curl','--max-time','80','--retry','2','-fsSL','--max-filesize','15000000','--proto','=https',url,'-o',str(tmp)],check=True)
 os.replace(tmp,path)
def count(rows):
 out={}
 for unit in ['E','D','J2','J3','J4','all']:
  bygroup={}
  for g in ['boundary','inside','auxiliary','recto']:
   sub=[r for r in rows if r['group']==g and (unit=='all'or r['unit']==unit)]
   if not sub:continue
   z=Counter(r['rating']for r in sub)
   q=dict(n=len(sub),counts=dict(z))
   if g!='recto':
    y=z['F']+z['S'];q.update(positive=y,closed_or_separated=y-sum(r['openFrame']for r in sub),including_short=y+sum(r['unqualifiedShort']for r in sub))
   bygroup[g]=q
  out[unit]=bygroup
 return out
def main():
 assert len(sys.argv)==3 and sys.argv[1]in ('check','fetch','blind','review')
 op=sys.argv[1];path=Path(sys.argv[2])
 for l in (BASE/'BLIND-SHA256SUMS').read_text().splitlines():
  h,n=l.split();assert sha((BASE/n).read_bytes())==h,(n,'changed')
 if op=='fetch':
  path.mkdir(parents=True,exist_ok=True)
  with ThreadPoolExecutor(max_workers=2)as ex:list(ex.map(fetch,sources(path)))
 rows=list(entries(path));assert len(rows)==63
 if op=='fetch':
  with ThreadPoolExecutor(max_workers=2)as ex:list(ex.map(fetch,[(path/fname(r),r['jpg'])for r in rows]))
 for r in rows:
  f=path/fname(r)
  with Image.open(f)as im:
   w,h=im.size;assert 900<=w<=1750 and h>1300
   r.update(width=w,height=h,sha256=sha(f.read_bytes()))
   if op=='blind'and r['group']!='recto':
    dst=path/'lower';dst.mkdir(exist_ok=True)
    im.crop((0,round(h*.7),w,h)).save(dst/(r['mask']+'.jpg'),quality=98)
 if op=='blind':
  print('48 lower-margin crops in lower/. Hide the source cache and tables from reviewer.');return
 links=[dict(url=url,sha256=sha(f.read_bytes()))for f,url in sources(path)]
 result=count(rows)
 if op=='review':
  assert not any((BASE/n).exists()for n in ['observations.json','summary.json','metadata.json'])
  put('observations.json',rows);put('summary.json',result);put('metadata.json',links)
 assert rows==read('observations.json')and result==read('summary.json')
 if links!=read('metadata.json'):print('WARNING TEI/manifest raw bytes changed; all selection checks and canvas/photograph hashes still passed.')
 assert len({r['sha256']for r in rows})==63
 print('3 TEI, 3 manifests, 63 distinct photographs. All structural checks and image hashes pass.')
 print(json.dumps(result['all'],ensure_ascii=False))
if __name__=='__main__':main()
