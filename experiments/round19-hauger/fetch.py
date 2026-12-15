"""Check public Yale/IVTFF/PDF witnesses. No scripts from external sources are used."""
from pathlib import Path
from calibrate import PIN
import argparse,hashlib,subprocess
CHECK={**PIN,'f75r.jpg':'6fd33917722a97ef0c93f905885963332645c1a1c81f60f03a165b12007a7fc3',
       'f111r.jpg':'12ea5325dcdc68d0ea9480bb369d1d95b4dc3accd1ff0d9b84beea8827cfdf31'}
URL={'disk-cont.pdf':'https://www.voynich.ninja/attachment.php?aid=6503',
    **{k:'https://www.voynich.nu/data/'+k for k in PIN if k.endswith('.txt')},
    **{k+'.jpg':'https://collections.library.yale.edu/iiif/2/'+v+'/full/full/0/default.jpg'
       for k,v in [('f66r','1006192'),('f75r','1006208'),('f111r','1006266')]}}
def fetch(root,download=False):
    for name,h in CHECK.items():
        f=root/name
        if not f.exists() and download:
            b=subprocess.check_output(['curl','-fsSL','--max-time','240','--retry','2',URL[name]])
            if hashlib.sha256(b).hexdigest()!=h:raise ValueError('revision? '+name)
            root.mkdir(exist_ok=True,parents=True)
            f.write_bytes(b)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError(name)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('data',type=Path);ap.add_argument('--download',action='store_true')
    args=ap.parse_args()
    fetch(args.data,args.download)
    print('7 inputs verified.')
