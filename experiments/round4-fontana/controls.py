"""Build dedicated controls (Latin diplomatic scripts, not modern Latin). Output to cache only."""
import os, hashlib, json, zipfile, urllib.request, xml.etree.ElementTree as E
from pathlib import Path
d=Path(os.environ.get('VOY_MARG_DATA','cache'))
d.mkdir(parents=True,exist_ok=True)
def get(fn,v):
 p=d/fn
 if p.exists():data=p.read_bytes()
 elif fn.startswith('vienna') and os.environ.get('HTR_ZIP'):
  with zipfile.ZipFile(os.environ['HTR_ZIP']) as z:
   data=z.read(next(n for n in z.namelist() if n.endswith('/'+v['path'])))
 else:
  with urllib.request.urlopen(v['url'],timeout=75) as f:data=f.read()
 if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=v['sha1']: raise ValueError(fn)
 if not p.exists():p.write_bytes(data)
 return E.fromstring(data)
def read(root,phil):
 if phil:
  main={t.get('ID') for t in root.findall('.//{*}OtherTag') if t.get('LABEL')=='MainZone'}
  # Remove isolated folio numbers even when marked MainZone, along with marginalia.
  return [' '.join(s.get('CONTENT','') for s in l.findall('.//{*}String')) for b in root.findall('.//{*}TextBlock') if b.get('TAGREFS') in main and len(b.findall('.//{*}TextLine'))>=4 for l in b.findall('.//{*}TextLine')]
 # Keep substantial blocks in reading order supplied by XML, retaining spelling.
 return [t.text or '' for b in root.findall('.//{*}TextRegion') if b.get('type')!='marginalia' and len(b.findall('./{*}TextLine'))>=4 for t in b.findall('./{*}TextLine/{*}TextEquiv/{*}Unicode')]
if __name__=='__main__':
 index=json.loads(Path('witnesses.json').read_text())
 stat={}
 for kind in ['phil','vienna']:
  pages={v['path']:read(get(fn,v),kind=='phil') for fn,v in index.items() if fn.startswith(kind)}
  (d/(kind+'-lines.json')).write_text(json.dumps(dict(sorted(pages.items())),ensure_ascii=False,indent=2)+'\n')
  for k,t in sorted(pages.items()):
   stat[k]=[len(t),sum(len(l.split()) for l in t)]
  print(kind,len(pages),sum(len(pg) for pg in pages.values()),sum(len(l.split()) for pg in pages.values() for l in pg))
 Path('control_counts.json').write_text(json.dumps(stat,indent=2,sort_keys=True)+'\n')
