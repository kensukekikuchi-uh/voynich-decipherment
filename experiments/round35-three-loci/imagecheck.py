"""Geometry checks independent of manuscript content; hashes required."""
import os,csv,zipfile,hashlib,io,json,math,statistics
from pathlib import Path
D=Path(os.environ['VOY_MARG_DATA'])
declarations=[line.split() for line in Path('sources.txt').read_text().splitlines() if line.startswith('visual ')]
g=Path(os.environ.get('VOY_GLYPH',D/'glyph.zip'))
for kind,name,h,url in declarations:
    p=g if name=='glyph.zip' else D/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
z=zipfile.ZipFile(g)
def table(f):
    return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+f+'.tsv')), delimiter='\t')
pages={r['iiif_image']:r for r in table('pages')}
a={}
for kind,name,h,url in declarations:
    if name=='glyph.zip':continue
    r=pages[url]
    assert r['sha256']==h
    a[name]=[r['image'],r['width'],r['height'],r['iiif_canvas']]
# Midpoints of the two intervals the image-only reader estimated for the centre.
words=[r for r in table('words') if r['locus'] in {'f73r.5','f73r.22','f73r.33'}]
A={'pages':a,'center':[1285,1735],'radii':{}}
for n in [5,22,33]:
    T=[r for r in words if r['locus']=='f73r.'+str(n)]
    d=[math.hypot((float(r['box_x0'])+float(r['box_x1']))/2-1285,
         (float(r['box_y0'])+float(r['box_y1']))/2-1735)for r in T if r['box_x0'] and r['box_y0']]
    assert all(r['trust']=='auto' for r in T)
    A['radii'][str(n)]={'n_auto':len(d),'min_med_max':[round(v,2)for v in [min(d),statistics.median(d),max(d)]]}
A['terminals']={}
mask=[e[2] for e in json.loads(Path('positions.json').read_text())]
for reader,calls in [('I','rr?rr?srsrs?'),('II','s???rs? r?r s?'.replace(' ',''))]:
    assert len(calls)==len(mask)==12
    scores={v:sum(x==v==y for x,y in zip(mask,calls)) for v in ('r','s')}
    assert all(mask.count(v)==4 for v in ('r','s'))
    A['terminals'][reader]={'sequence':calls,'controls_out_of_four_each':scores,'passes_controls':min(scores.values())>=3,'f55r_4_w4':calls[3],'f116r_18_w12':calls[6]}
print(A['radii'],A['terminals'])
Path('imagecheck.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
