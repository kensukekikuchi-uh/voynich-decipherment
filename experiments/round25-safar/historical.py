"""Descriptive calibration only: is a literal command tied to ¶ in any uniform way?"""
import zipfile, re, collections, json, os, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
archive=Path(os.environ.get('VM_ALC',R.parent/'voy_marginal/m26alc.zip'))
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
def strip(s,join=False):
 b=s[s.index('<body'):]
 t=re.sub(r'<note\b.*?</note>|<corr\b.*?</corr>','',b,flags=re.S)
 if join:t=re.sub(r'[-‐]?\s*<lb\b[^>]*break="no"[^>]*/>\s*','',t)
 return re.sub(r'<[^>]+>','',t)
def stats(t):
 Z={}
 for target,rg in [('explicit',r'(?i)\brecipe\b'),('symbol','℞'),('other_r_initial',r'(?i)\br(?!ecipe\b)\w+')]:
  prev=[t[max(0,m.start()-100):m.start()].strip()[-1:]for m in re.finditer(rg,t)]
  Z[target]={'n':len(prev),'pilcrow':prev.count('¶'),'dot':prev.count('.'),'other':sum(p not in ['¶','.']for p in prev)}
 return Z
out={}
with zipfile.ZipFile(archive)as z:
 for name in ('Ps-Galen_MedExpert','Rhaz_Medicinarum','Avic_Canon','Rhaz_Continens'):
  key='alcorpus_0.4.0/'+name+'_la.xml';src=z.read(key)
  q=src.decode('utf8')
  out[name]=dict(source=key,sha256=hashlib.sha256(src).hexdigest(),literal=stats(strip(q)),dewrap=stats(strip(q,True)))
print(json.dumps(out,indent=1,ensure_ascii=False))
