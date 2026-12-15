"""Retrieve only previously selected witness images. Native originals are not distributed."""
from index import *
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import zipfile,io,subprocess
Z=json.loads((P/'results.json').read_text())
M={'F219':('cpg3','https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg3/manifest','df9c6d6e1d24702f66634cd8746c146ee73b0ad82d8d943382bf944fc8acf008'),
 'F069':('cgm9300','https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00103107/manifest','1607443d7c409a7365d56b784e395035665981970632474b612b077caa394145'),
 'F001':('cgm38','https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00043227/manifest','32c2cbf692729b881957cbea6f1872ac3d9bd1552d2f84f42ea677f317cb0e74')}
def get(path,url,check=None):
 if not path.exists()and '--fetch'in sys.argv:
  assert url.startswith(('https://digi.ub.uni-heidelberg.de/','https://api.digitale-sammlungen.de/','https://collections.library.yale.edu/iiif/2/','https://ryanallen.com/voynich/'))
  b=subprocess.check_output(['curl','-fSsL','--max-time','60','--retry','1','--max-filesize','180000000',url])
  if check:assert hashlib.sha256(b).hexdigest()==check
  if path.suffix=='.jpg':Image.open(io.BytesIO(b)).verify()
  with path.open('xb')as f:f.write(b)
 if not path.is_file():raise FileNotFoundError(path)
 if check:assert sha(path)==check
 return path
def glyph():
 for p in [Path('/tmp/vm-units/glyph.zip'),C/'glyph.zip',prepare.MAP]:
  if p.is_file()and sha(p)==prepare.MAPSHA:return p
 return get(C/'glyph.zip',prepare.MAPURL,prepare.MAPSHA)
def resolve(loc,key):
 return next((p for p in [C/(loc+'.jpg'),Path('/tmp/vm-units/raw')/(loc+'.jpg'),prepare.DATA/'raw'/(loc+'.jpg')]if p.is_file()and sha(p)==key),None)
def witness_requests():
 for ed,(folder,url,hash0)in M.items():
  m=json.loads(get(C/(folder+'.json'),url,hash0).read_text())
  for side in ['left','right']:
   row=Z[ed]['example'][side];f,s=row['key'][:2]
   canvas=next(q for q in m['sequences'][0]['canvases']if q['label'].split()[0]==str(f)+s)
   u=canvas['images'][0]['resource']['service']['@id']+'/full/full/0/default.jpg'
   yield (ed+'-'+row['loc'],u,C/(ed+'-'+row['loc']+'.jpg'),0,None,[canvas['width'],canvas['height']])
def vms_requests():
 loci=sorted({z[side]['loc']for row in Z['ZL']['budget'].values()for z in row for side in ('left','right')})
 with zipfile.ZipFile(glyph())as z:
  photos={t['image']:t for t in prepare.table(z,'pages')}
  bounds=defaultdict(list)
  for t in prepare.table(z,'words'):
   if t['locus']in loci:bounds[t['locus']].extend([int(t['ink_y0']),int(t['ink_y1'])])
  for loc in loci:
   pg=loc.split('.')[0];r=photos[pg];wt=int(r['width']);ht=int(r['height']);url=r['iiif_image']
   old=resolve(pg,r['sha256'])
   if old is not None:
    yield (loc,url,old,0,r['sha256'],[wt,ht]);continue
   if not bounds[loc]:print('NO LOCATOR',loc);continue
   y=max(0,min(bounds[loc])-100);bottom=min(max(bounds[loc])+101,ht);dy=bottom-y
   u=url.replace('/full/full/','/0,%d,%d,%d/full/'%(y,wt,dy))
   yield (loc,u,C/('adj-'+loc+'.jpg'),y,None,[wt,dy])
def one(item):
 label,url,path,delta,check,wh=item
 try:
  p=get(path,url,check)
  with Image.open(p)as im:size=list(im.size)
  assert wh==size,(wh,size)
  return label,dict(url=url,sha256=sha(p),delta=delta,name=p.name,wh=size)
 except Exception as e:print(label,type(e).__name__,e,flush=True);return label,dict(unavailable=url)
def imagepaths():
 entries=json.loads((P/'images.json').read_text());out={}
 for label,z in entries.items():
  if 'unavailable'in z:continue
  k=next((file for file in (C/z['name'],Path('/tmp/vm-units/raw')/z['name'],prepare.DATA/'raw'/z['name'])if file.is_file()and sha(file)==z['sha256']),None)
  if k is None:k=get(C/z['name'],z['url'],z['sha256'])
  out[label]=k,z['delta']
 return out
def main():
 C.mkdir(parents=True,exist_ok=True)
 if '--make'not in sys.argv:
  pinned=json.loads((P/'images.json').read_text())
  for label,url,path,dy,check,size in witness_requests():
   row=pinned[label];assert row['url']==url and row['wh']==size
  paths=imagepaths()
  for k,z in pinned.items():
   if 'unavailable'in z:continue
   f,dy=paths[k]
   assert list(Image.open(f).size)==z['wh']and sha(f)==z['sha256']and dy==z['delta']
  print('Verified pinned source files:',len(paths),'registered rows,',len(set(t[0]for t in paths.values())),'scans or strips; glyph map:',sha(glyph()))
  return
 pairs=list(witness_requests())+list(vms_requests())
 results={}
 with ThreadPoolExecutor(3)as pool:
  for n,z in pool.map(one,pairs):
   results[n]=z;print(n,z.get('wh','-'),z.get('sha256','-')[:10],flush=True)
 s=json.dumps(results,sort_keys=True,indent=1)+'\n'
 if '--make'in sys.argv:(P/'images.json').write_text(s)
 else:assert (P/'images.json').read_text()==s
if __name__=='__main__':main()
