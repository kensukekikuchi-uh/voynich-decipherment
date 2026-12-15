"""Byte-pinned public sources. No scans needed to recompute the topological result."""
from pathlib import Path
import hashlib,subprocess,sys
from layout import BASE
z='ZL3b-n.txt'
PIN={
 z:'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 '1006194-full.jpg':'0518312a566ee713a46c9887d8b8b9d7141d14095e360661789c1dad9b5c0d1c',
 '1006195-full.jpg':'4799e8ebd8d968ea28dae919cfb86065566662b4e77c8b429d12e3e6e685638b',
 '1006196-full.jpg':'4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5',
 '1006197-full.jpg':'06d33798cd4f901771b9869078d3f29f7e7ef5a490a9abc6dd09f3a3adec867f',
 '1006228-m.jpg':'ddb3649dd198e0498fe1b912cb9e2a2c0539ee526e0d068c0d5207ea871681b0',
 '1006229-m.jpg':'35150d94d86fb94c9c28f3eff7e88c67a0ec02b9b09e936a8190d3b7536a0076',
 '1006230-m.jpg':'2b82c49a17d40a8fb1490c65620d94da700ce10bceba860a10c233e12ca4ab3c',
 '1006231-full.jpg':'4b08afeee514691b0a511099ca299aed544d6fd1782b7dee8df163dfc06354ed',
 'schema09.gif':'3d44599883b1d6ee150f00341b1d703ad8854b1fe0735de3db63e779b933d52c',
 'schema14.gif':'e52ae9e938dad2c039af22c7cdbecc11132e569b1953fe09482c20d7c2b3b47d'}
def url(name):
    if name==z:return 'https://www.voynich.nu/data/'+name
    if name.startswith('schema'):return 'https://www.voynich.nu/q'+name[6:8]+'/'+name
    return 'https://collections.library.yale.edu/iiif/2/'+name[:7]+'/full/'+('full' if name.endswith('-full.jpg') else '875,')+'/0/default.jpg'
def path(name,fetch=False):
    p=next((base/name for base in [BASE/'inputs',BASE,BASE.parent] if (base/name).is_file()),BASE/'inputs'/name)
    if fetch and not p.is_file():
        raw=subprocess.check_output(['curl','-fsSL','--max-time','120','--retry','2',url(name)])
        if hashlib.sha256(raw).hexdigest()!=PIN[name]:raise ValueError('Changed remote input '+name)
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as f:f.write(raw)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=PIN[name]:raise ValueError('Changed local input '+name)
    return p
if __name__=='__main__':
    for key in PIN:
        if '--manifest' in sys.argv:print(PIN[key],url(key))
        elif '--all' in sys.argv or key==z or key.startswith('100619'):
            path(key,'--fetch' in sys.argv)
            print('OK',key)
