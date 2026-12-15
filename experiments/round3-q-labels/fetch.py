"""Optional pinned inputs, cached outside this directory. Never execute fetched code."""
import argparse,io,zipfile,hashlib,os,re,subprocess
from identify import ROOT,SRC,sha
from pathlib import Path
REV='956a7c4fc39981f4d116fa3f4edfccce6d065571'
ZURL='https://codeload.github.com/lrozanova/voynich-units/zip/'
def download(url,maxsize):
    return subprocess.check_output(['curl','-fsSL','--retry','1','--max-time','180','--proto','=https',
                                    '--max-filesize',str(maxsize),url])
def materialize(p,h,get):
    if not p.is_file():
        p.parent.mkdir(parents=True,exist_ok=True)
        b=get()
        if sha(b)!=h:raise ValueError(f'Unexpected digest at {p.name}: {sha(b)}')
        with p.open('xb')as f:f.write(b)
    if sha(p.read_bytes())!=h:raise ValueError(f'Existing {p.name} has unexpected digest')
    print(p.name,'OK',flush=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--text-only',action='store_true')
    parser.add_argument('--box-zip',type=Path,help='Existing archive with the pinned Voynich-Units revision')
    a=parser.parse_args()
    if 'VM_ROOT' not in os.environ:raise ValueError('Set VM_ROOT to an external data folder')
    for f,h in SRC.values():
        materialize(ROOT/f,h,lambda:download('https://www.voynich.nu/data/'+Path(f).name,1200000))
    if a.text_only:return
    from map import GLYPH,VT,Y,VT_DIGEST,readmap
    materialize(GLYPH,'d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e',
           lambda:download('https://ryanallen.com/voynich/glyph-map/glyph-map.zip',180000000))
    photo,_=readmap(VT_DIGEST)
    z=None
    if any(not (VT/(p+'.js')).is_file()for p in VT_DIGEST):
        z=zipfile.ZipFile(a.box_zip if a.box_zip else io.BytesIO(download(ZURL+REV,45000000)))
        if z.comment.decode('ascii')!=REV:raise ValueError('Wrong box metadata revision')
    for page,h in VT_DIGEST.items():
        dst=VT/(page+'.js')
        def box():
            [name]=[n for n in z.namelist()if n.endswith('/voynichese_boxes/'+dst.name)]
            if z.getinfo(name).file_size>4000000:raise ValueError('Unexpected box file')
            return z.read(name)
        materialize(dst,h,box)
        url=photo[page]['iiif_image']
        if not re.fullmatch(r'https://collections\.library\.yale\.edu/iiif/2/[0-9]+/full/full/0/default\.jpg',url):raise ValueError(url)
        materialize(Y/(page+'.jpg'),photo[page]['sha256'],lambda:download(url,20000000))
if __name__=='__main__':main()
