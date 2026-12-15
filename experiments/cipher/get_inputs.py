"""Fetch exact pinned analytical inputs and stop on any content drift. Does not execute fetched code."""
import urllib.request, ssl, hashlib, json, sys, shutil
from pathlib import Path
def check(body,signature,path):
    if hashlib.sha256(body).hexdigest()!=signature:raise SystemExit('Digest mismatch: '+str(path))
if __name__=='__main__':
    mode='verify' if '--verify' in sys.argv else 'all'
    for name,record in json.loads(Path('inputs.json').read_text()).items():
        path=Path(name); sibling=Path('..')/name
        if mode=='verify' and name not in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt','RF1b-er.txt','references/naibbe_tables.csv'):continue
        if path.exists():body=path.read_bytes()
        elif sibling.is_file() and hashlib.sha256(sibling.read_bytes()).hexdigest()==record['sha256']:body=sibling.read_bytes()
        else:
            request=urllib.request.Request(record['url'],headers={'User-Agent':'Python historical-text methods replication'})
            with urllib.request.urlopen(request,timeout=90) as response:body=response.read()
        check(body,record['sha256'],path)
        if not path.exists():
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_bytes(body)
        print('OK',path)

