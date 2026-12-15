"""Optional acquisition of pinned public editions and source coordinates outside this directory.
Python 3.11+, curl. No code from external archives is run; one .js file is pure JSON.
"""
from pathlib import Path
from hashlib import sha256
import subprocess,sys,io,zipfile,json,re
from pair import IVTFF,VT,HERE,check
def retrieve(url,limit):
    return subprocess.check_output(['curl','-fsSL','--retry','1','--max-time','220','--proto','=https','--max-filesize',str(limit),url])
def load(p,h,source):
    if not p.is_file():
        p.parent.mkdir(parents=True,exist_ok=True)
        data=source()
        if sha256(data).hexdigest()!=h:raise ValueError(f'Unexpected checksum for {p.name}')
        with p.open('xb') as f:f.write(data)
    print('OK',check(p,h).name,flush=True)
def main(d,images):
    d=d.resolve();assert not d.is_relative_to(HERE)
    for k,h in {**IVTFF,'VT0e-n.txt':VT}.items():
        load(d/k,h,lambda:retrieve('https://www.voynich.nu/data/'+k,1200000))
    if not images:return
    j=json.loads((HERE/'positions.json').read_text())
    load(d/'glyph.zip',j['map_sha256'],lambda:retrieve('https://ryanallen.com/voynich/glyph-map/glyph-map.zip',180000000))
    def boxes():
        rev='956a7c4fc39981f4d116fa3f4edfccce6d065571'
        with zipfile.ZipFile(io.BytesIO(retrieve('https://codeload.github.com/lrozanova/voynich-units/zip/'+rev,45000000)))as z:
            if z.comment.decode()!=rev:raise ValueError('Unexpected source revision')
            name,=[s for s in z.namelist()if s.endswith('/voynichese_boxes/f68r1.js')]
            if z.getinfo(name).file_size>3000000:raise ValueError('Unexpected coordinates size')
            return z.read(name)
    load(d/'f68r1.js',j['star']['input_sha256'],boxes)
    for k,a in j['sources'].items():
        url=a['iiif_image']
        assert re.fullmatch(r'f[\d+rvf-]+(?:part)?',k)and re.fullmatch(r'https://collections\.library\.yale\.edu/iiif/2/[0-9]+/full/full/0/default\.jpg',url)
        load(d/'raw'/(k+'.jpg'),a['sha256'],lambda:retrieve(url,20000000))
if __name__=='__main__':main(Path(sys.argv[1]),'--images'in sys.argv)
