"""Recheck the single record affected by the f89v2 #59 correction; no transcription data redistributed."""
from pathlib import Path
import sys,hashlib,json
H=Path(__file__).resolve().parent;R=H.parent/'round10-linker';sys.path.insert(0,str(R))
import screen as s
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(x):return json.loads(json.dumps(x))
orig=s.read
def drop(src):
 n,M,B=orig(src); ids=[z[0] for z in M];assert ids.count('f89v2.25')==ids.count('f89v2.27')==1
 expected=1 if src in ('IT','VT') else 0
 rows=[z for z in M if z[0]=='f89v2.26']
 assert len(rows)==expected
 assert all(z[2:4]==['!','f'] and len(z[4])==1 for z in rows)
 return n-expected,[z for z in M if z[0]!='f89v2.26'],B
def diff(a,b):
 d={}
 if a==b:return d
 for k,v in a.items():
  if v==b[k]:continue
  d[k]=diff(v,b[k]) if isinstance(v,dict) else [v,b[k]]
 return d
saved=json.loads((R/'screen.json').read_text())
result={'ext':'https://voynich.nu/q15/index.html','source':s.meta,
'parent':{f:digest(R/f) for f in ['screen.py','screen.json','PLAN-linker.md','transcription_sources.json']},'exceptions':{}}
for src in s.meta:
 s.read=orig;a=norm(s.run(src));assert saved[src]==a
 s.read=drop;b=norm(s.run(src));delta=diff(a,b)
 assert not set(delta)-{'groups','labeled_lines','checks'}
 assert not set(delta.get('checks',{}))-{'all_wide'}
 assert not set(delta.get('checks',{}).get('all_wide',{}))-{'selected','clean','unread','all_slots_by_length','clean_by_length'}
 result['exceptions'][src]=delta
s.read=orig
f=H/'corrected.json';payload=json.dumps(result,indent=2,sort_keys=True)+'\n'
if f.exists():assert payload==f.read_text()
else:f.write_text(payload)
print(digest(f))
