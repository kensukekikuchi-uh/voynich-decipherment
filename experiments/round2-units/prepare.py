#!/usr/bin/env python3
"""Acquire open research data into an external working directory. Never run downloaded code.
Ryan Allen, Voynich glyph map, https://ryanallen.com/voynich/ (2026-11-22 snapshot, CC BY 4.0).
ZL3b, IT2a and RF1b transcription files, https://www.voynich.nu/transcr.html.
Photographs: Beinecke MS 408, Yale University Library. No image in the distributed output."""
import csv,hashlib,io,os,subprocess,zipfile,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
DATA=Path(os.environ.get('VM_INK',str(HERE/'.ink')))
MAPURL='https://ryanallen.com/voynich/glyph-map/glyph-map.zip'
MAPSHA='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
MAP=DATA/'glyph.zip'
SHEETS='f1r f76r f111r f7r f84r f113v f23r f75r f104v f42v f80r f108r f56v f78v f106v f66r f48v f69r'.split()
FILES={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
       'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(p,url,sha,limit=180000000):
    if not p.is_file():
        p.parent.mkdir(exist_ok=True,parents=True)
        b=subprocess.check_output(['curl','-sfSL','--retry','1','--max-time','165','--max-filesize',str(limit),url])
        got=hashlib.sha256(b).hexdigest()
        if got!=sha:raise ValueError(f'Unexpected checksum at {url}: {got}, wanted {sha}')
        with p.open('xb') as f:f.write(b)
    if digest(p)!=sha:raise ValueError(f'Unexpected checksum in {p}')
    return p
def transfile(k):
    choices=[HERE.parent/k,HERE.parent/'structure'/k,DATA/k]
    return next((p for p in choices if p.exists()),choices[-1])
def table(z,f):
    return csv.DictReader(io.StringIO(z.read('glyph-map/'+f+'.tsv').decode('utf-8')),delimiter='\t')
def setup():
    for k,v in FILES.items():
        fetch(transfile(k),'https://www.voynich.nu/data/'+k,v)
    fetch(MAP,MAPURL,MAPSHA)
def photographs(pages=None):
    setup()
    with zipfile.ZipFile(MAP) as z:
        src={d['image']:d for d in table(z,'pages')}
    for tag in pages or SHEETS:
        d=src[tag];url=d['iiif_image']
        if not re.fullmatch(r'https://collections.library.yale.edu/iiif/2/[0-9]+/full/full/0/default.jpg',url):raise ValueError(url)
        p=fetch(DATA/'raw'/(tag+'.jpg'),url,d['sha256'],20000000)
        print(tag,p.stat().st_size,'SHA256 matched',flush=True)
if __name__=='__main__':photographs()
