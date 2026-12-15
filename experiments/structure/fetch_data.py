#!/usr/bin/env python3
"""Retrieve the four public IVTFF files, checking fixed digests before writing.
Existing nonidentical files are never overwritten. Optional Latin and box data are
retrieved by positional.ensuredata() when running positional.py or inverse.py."""
from structure import FILES,HASHES
import hashlib,subprocess
def main():
    for name,path in FILES.items():
        if path.exists():
            if HASHES[name]!=hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError(f'Unexpected local file; move it aside first: {path.name}')
            print('verified:',path.name)
            continue
        url='https://www.voynich.nu/data/'+path.name
        data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',url])
        if HASHES[name]!=hashlib.sha256(data).hexdigest():
            raise ValueError(f'Published version has changed, not saved: {url}')
        with path.open('xb') as stream:stream.write(data)
        print('saved:',path.name)
if __name__=='__main__':main()
