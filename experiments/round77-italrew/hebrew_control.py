#!/usr/bin/env python3
from pathlib import Path
from collections import Counter
from hashlib import sha256
import re,sys,unicodedata,zipfile,json
from xml.etree import ElementTree as ET
LOCK='607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'
b=Path(sys.argv[1]); assert sha256(b.read_bytes()).hexdigest()==LOCK
target={'Gen.2.2':{'השביעי'},'Exod.20.10':{'השביעי'},'Prov.24.16':{'שבע'},'Gen.10.7':{'שבא'}}
tags=lambda s:s.rsplit('}',1)[-1]
normal=lambda s:''.join(k for k in s if 'א'<=k<='ת')
out={}
with zipfile.ZipFile(b)as z:
  for f in z.namelist():
    if f.split('/')[-1] not in {'Gen.xml','Exod.xml','Prov.xml'} or '/wlc/' not in f:continue
    doc=ET.fromstring(z.read(f))
    for e in doc.iter():
      if tags(e.tag)!='verse':continue
      v=e.attrib.get('osisID')
      if v not in target:continue
      out[v]=[]
      n=0
      for k in e:
        if tags(k.tag)!='w':continue
        n+=1
        text=''.join(k.itertext());st=normal(text)
        if st in target[v]:
          out[v].append([n,text,st,k.attrib.get('lemma'),k.attrib.get('morph')])
assert set(out)==set(target) and all(out.values())
print(json.dumps(dict(source_sha256=LOCK,forms=out),sort_keys=True,ensure_ascii=False,indent=2))
