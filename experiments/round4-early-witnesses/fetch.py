"""Download only the 4 APUG images needed for numerical checks, with hashes.
Other catalog links are for consultation at their originating institutions.
"""
from pathlib import Path
import hashlib,json,subprocess,sys
D=Path(sys.argv[1])
D.mkdir(parents=True,exist_ok=True)
L=json.loads(Path(__file__).with_name('sources.json').read_text())['sources']
for f,z in L.items():
    if not z['required_for_photometry']:continue
    p=D/f
    assert p.parent==D and z['url'].startswith('https://archimede.imss.fi.it/kircher/557/large/')
    b=p.read_bytes() if p.exists() else subprocess.check_output(['curl','-fsSL','--proto','=https','--max-time','120','--max-filesize','400000',z['url']])
    if hashlib.sha256(b).hexdigest()!=z['sha256']:
        raise RuntimeError(f'{f}: source changed, inspect before calculating')
    if not p.exists():
        with p.open('xb')as out:out.write(b)
    print(f,'OK')
