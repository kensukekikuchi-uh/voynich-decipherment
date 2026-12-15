"""Record manuscript position checks. Optional original materials, no network use.
Set VM_IMAGES to the directory of four original pictures and VM_GLYPH to Allen zip.
Photos can be named by Yale accession number. Checks derive, not assume, the extents.
"""
import csv,io,zipfile,os,json,hashlib,pathlib
from pathlib import Path
from audit import files,root
A=Path(os.environ.get('VM_GLYPH','/tmp/vm-units/glyph.zip'))
B=Path(os.environ.get('VM_IMAGES','/tmp/vm-units/raw'))
if 'VM_IMAGES' in os.environ:C=B
else:C=root.parent/'voy_marginal'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=sha(A)
assert m=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
pics={};panels={}
with zipfile.ZipFile(A) as z:
 def lines(name):return z.read('glyph-map/'+name+'.tsv').decode().splitlines()
 for r in lines("pages")[1:]:
  key,pg,W,H,digest,canvas,url=r.split('\t')[:7]
  if key not in ('f1r','f76r','f89v+f90r-part','f90r'):continue
  i=canvas.rsplit('/',1)[1]
  file=next(x for x in (B/(key+'.jpg'),B/(i+'.jpg'),C/(i+'.jpg'))if x.exists())
  assert sha(file)==digest
  pics[i]={'page':pg,'display':key,'width':int(W),'height':int(H),'sha256':digest,'url':url,'canvas':canvas}
 for r in csv.DictReader(lines("words"),delimiter='\t'):
  p=r['page']
  if p not in ('f1r','f76r','f89v1','f90r1','f90r2')or not r['box_x0']:continue
  if p in ('f1r','f76r')and r['locus']not in ('f1r.1','f76r.13'):continue
  panels.setdefault(p,[]).append(r)
out={}
for p,rows in panels.items():
 box=[(min if c.endswith('0')else max)(int(y['box_'+c])for y in rows)for c in ('x0','y0','x1','y1')]
 out[p]={'n_boxes':len(rows),'xyxy':box,'photo':rows[0]['image'],'loci_with_box':sorted(set(y['locus']for y in rows))}
for p,q in [('f89v1','f90r1'),('f90r1','f90r2')]:
 assert out[p]['photo']==out[q]['photo'] and out[p]['xyxy'][2]<out[q]['xyxy'][0]
assert len(out['f90r1']['loci_with_box'])==9
print(json.dumps(dict(AllenArchive=m,images=pics,wordMap=out),sort_keys=True,indent=2))

