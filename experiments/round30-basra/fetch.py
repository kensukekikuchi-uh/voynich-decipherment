"""Download the frozen public reference files, no author code execution.
If used, set VOY_IVTFF to the same location as VOY_MARG_DATA.
"""
import hashlib, os, sys, urllib.request
from pathlib import Path
if __name__=='__main__':
    base=Path(os.environ['VOY_MARG_DATA'])
    for row in Path('sources.txt').read_text().splitlines():
        kind,name,h,url=row.split()
        if kind=='visual' and '--visual' not in sys.argv:continue
        target=(Path(os.environ.get('VOY_IVTFF',str(base))) if kind=='ivtff' else base)/name
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            with urllib.request.urlopen(url,timeout=180) as response:
                data=response.read()
            if hashlib.sha256(data).hexdigest()!=h:raise ValueError('Version mismatch, file not saved: '+name)
            with target.open('xb') as out:out.write(data)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=h:raise ValueError('Local hash mismatch: '+name)
        print('ok',name)
