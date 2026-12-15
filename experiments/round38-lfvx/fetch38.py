"""Populate an empty input folder. Run only when public sources must be fetched.
No application code from the archive or webpages is executed. Command-line
switches: --article, --images and --map (optional independently of corpus)."""
import sys,hashlib,subprocess,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve()
assert not base.exists(), 'Choose a fresh path'
base.mkdir(parents=True)
hmap={p:h for h,p in [l.split()for l in (D/'LOCK').read_text().splitlines()]}
def grab(url,h,path,dynamic=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists()
    subprocess.run(['curl','-fsSL','--retry','2','--max-time','650',url,'-o',str(path)],check=True)
    observed=hashlib.sha256(path.read_bytes()).hexdigest()
    print(path.name,observed,'same'if h==observed else 'DIFF',flush=True)
    if not dynamic:assert observed==h
for spec in ('ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt','VT0e-n.txt'):
    grab('https://www.voynich.nu/data/'+Path(spec).name,hmap[spec],base/spec)
shutil.copytree(D/'reference'/'round5-steno',base/'round5-steno')
if '--article'in sys.argv:
    a=json.loads((D/'settings.json').read_text())
    grab(a['url'],a['file_sha'],base/'v38art.html',True) # exact 10-row content hash checked in compare38.py
if '--images'in sys.argv:
    hashes={'f75v':'654edf15a65d1a2bb0d7bb4995f8f6fba1625d5eed847c9b6969d1c44e385a23',
      'f76v':'affdb2ff70e84ae277d3d30d18b3a468bd4eded393f70514978ad8b0c48df49e',
      'f78r':'0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893',
      'f78v':'9c574f3a564cc55252633174784745a075689be93a9c7249f381f71434f282e0',
      'f80v':'29c94fba8ec872eb71faab93fc4a02e09cd4ef31d1b9001bd44f011d141cfb0b'}
    for ph,ix in zip(hashes,[1006209,1006211,1006214,1006215,1006219]):
        grab('https://collections.library.yale.edu/iiif/2/'+str(ix)+'/full/full/0/default.jpg',hashes[ph],base/(ph+'.jpg'))
if '--map'in sys.argv:
    grab('https://ryanallen.com/voynich/glyph-map/glyph-map.zip','d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e',base/'glyph.zip',True)

