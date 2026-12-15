from rank39 import *
from maskrun import *
from PIL import ImageOps
import urllib.request,concurrent.futures
def items(M):
    z=zipfile.ZipFile(M/'glyph.zip')
    assert sha((M/'glyph.zip').read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    def it(n): return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+n+'.tsv')),delimiter='\t')
    pages={r['image']:r for r in it('pages')}
    ww=list(it('words'))
    box=lambda r:[int(r['box_'+q]) for q in ('x0','y0','x1','y1')]
    raw=json.loads((H/'rank.json').read_text())
    pilot={'1r.7'}|set(PLACES)
    found={}
    for loc,wi,no in raw['variants']['original']['imtis']['split']['instances']:
        f='f'+loc.split('.')[0]
        leaf=int(re.match('f([0-9]+)',f)[1])
        if leaf>57 or loc in pilot:continue
        d=pages[f]
        data=[r for r in ww if r['locus']=='f'+loc and r['box_x0']!='']
        data.sort(key=lambda r:box(r)[0])
        j=[i for i,r in enumerate(data,1) if r['reading'].replace(' ','')=='otchol']
        found['f'+loc]=dict(leaf=leaf,page=f,locator=loc,position=wi,v101=no,
          xy=[box(r) for r in data],indices=[r['word_id'] for r in data],source=d['iiif_image'],sha=d['sha256'],
          target=j[0] if len(j)==1 and len(data)>=2 else None)
    assert len(found)==17
    return found
def file(M,d):return M/(d['source'].split('/')[5]+'.jpg')
def get(M,d):
    path=file(M,d)
    if not path.exists():
        alt=Path(os.environ.get('VM_INK','no-cache'))/'raw'/(d['page']+'.jpg')
        if alt.is_file() and sha(alt.read_bytes())==d['sha']:
            path.symlink_to(alt.resolve())
        else:
            assert d['source'].startswith('https://collections.library.yale.edu/iiif/2/')
            with urllib.request.urlopen(d['source'],timeout=200) as fp:bb=fp.read()
            assert sha(bb)==d['sha']
            path.write_bytes(bb)
    assert sha(path.read_bytes())==d['sha'],path
    return d['page']
def fetch(M,it):
    inputs={d['page']:d for d in it.values() if d['target']}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:
        for future in concurrent.futures.as_completed([e.submit(get,M,d) for d in inputs.values()]):
            print(future.result(),flush=True)
if __name__=='__main__':
    M=Path(os.environ['M39'])
    d=items(M)
    if 'fetch' in sys.argv:fetch(M,d)
    else:print(json.dumps(d,indent=1))
