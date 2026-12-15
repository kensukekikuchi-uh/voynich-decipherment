"""Fetch only missing public IVTFF transcriptions; refuse hash changes and overwrites."""
from ycheck import FILES, HASHES
from hashlib import sha256
from subprocess import check_output
import sys
def run():
    for code,path in FILES.items():
        url = 'https://www.voynich.nu/data/' + path.name
        if '--manifest' in sys.argv:
            print(f'{HASHES[code]}  {url}');continue
        if not path.exists():
            if '--local' in sys.argv:
                raise FileNotFoundError(path)
            data=check_output(['curl','--fail','--silent','--show-error','--location','--max-time','60','--retry','2',url])
            if sha256(data).hexdigest() != HASHES[code]:
                raise ValueError('Remote file differs from pinned source: '+url)
            with path.open('xb') as f: f.write(data)
        if sha256(path.read_bytes()).hexdigest() != HASHES[code]:
            raise ValueError('Local file differs from pinned source: '+str(path))
        print('OK',path.name,flush=True)
if __name__=='__main__':run()
