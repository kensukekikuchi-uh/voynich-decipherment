"""Recompute 5 small result files. Photos/text references verified only if present unless --all is set."""
from pathlib import Path
import sys,subprocess,hashlib,json,os
D=Path(os.environ['VOY_MARG_DATA'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for nm,v in json.load(open('sources.json')).items():
 if not (D/nm).is_file() and nm not in ('m43repo.zip','m26alc.zip','m4496.jpg') and '--all' not in sys.argv:continue
 assert sha(D/nm)==v['sha256'],nm
for line in Path('dependency.sha256').read_text().splitlines():
 h,p=line.split();assert sha(Path(p))==h,p
for name in ('candidate','passage','history','reproduce','image_gaps'):
 check=subprocess.check_output([sys.executable,'-B',name+'.py'])
 assert check==Path(name+'.json').read_bytes(),name
 print(name,hashlib.sha256(check).hexdigest(),flush=True)
p=json.load(open('passage.json'));r=json.load(open('reproduce.json'));g=json.load(open('history.json'))
assert p['main']['exact']=={'f90r1':['achillea'],'f96v':['ruta']}
assert not p['strict_affix']['exact'] and not p['flat_freq']['exact']
assert r['names']==22 and r['author_permutation_ge']==.0943
assert len(g['form_sources'])==2 and g['drop_edges']['qa']==0
assert g['drop_decode']['exact']==g['local_decode']['exact']=={'f96v':['ruta']}
for k in ('Abeng_SimplMed','Avic_Canon'):assert g[k]['substitute']['exact']=={'f96v':['ruta']}
assert all(u['unspecified_prefix'] and u['unspecified_suffix']for u in r['candidates'] if u['decoded']=='ruta')
print('reconstructed named output only; no translation established')
