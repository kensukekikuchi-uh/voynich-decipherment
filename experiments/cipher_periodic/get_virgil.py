"""Fetch the text-only XML input for the positive Latin control. Does not execute it."""
from pathlib import Path
import hashlib
import urllib.request
p=Path(__file__).resolve().with_name('aeneid.xml')
url='https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/dff9551c66d1c180442809f09a27fecf39ec0689/data/phi0690/phi003/phi0690.phi003.perseus-lat2.xml'
if p.exists():data=p.read_bytes()
else:
    with urllib.request.urlopen(url,timeout=90) as f:data=f.read()
if hashlib.sha256(data).hexdigest()!='91a1882ad5c348c86120f5af374d38f2e35a18c044e077323ebb5aaa885dd09b':
    raise SystemExit('Wrong input digest; do not use this file')
if not p.exists():p.write_bytes(data)
print('OK',p.name)

