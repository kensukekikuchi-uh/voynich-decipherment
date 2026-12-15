from pathlib import Path
import os,re,subprocess,sys,hashlib,json,urllib.parse
D=Path(__file__).resolve().parent
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
sys.path.insert(0,str(D.parent/'round5-face-repeat'))
import triples
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def freeze():
 for path,expected in [('chart.json','3040bbba251449c99bb17a290e5d422420a4508b0774e2ba5cade4d6950b2e40'),
 ('PLAN.md','e608d2915500575e0e8109869db8ace0ffa77806e826ba4ed94a8647ecf5f97c'),
 ('ADDENDUM.md','17b9d56a65d8d1269c4f40918d9c8a9f94bee77b4154f031a194695d88425eb9')]:
  assert sha(D/path)==expected,path
def get(k):
 r=json.loads((D/'inputs.json').read_text())[k];p=C/k
 assert Path(k).name==k and k.startswith('jt')
 assert r['url'].startswith(('https://blogger.googleusercontent.com/img/','https://raw.githubusercontent.com/DanChitwood/DeLaCruzBadiano1552/','https://upload.wikimedia.org/wikipedia/commons/','https://icm.sre.gob.mx/espana/images/'))
 if not p.exists() and '--fetch'in sys.argv:
  C.mkdir(parents=True,exist_ok=True)
  b=subprocess.check_output(['curl','-fsSL','--max-filesize',str(r['bytes']+1024),'--max-time','200','--retry','1',r['url']])
  assert hashlib.sha256(b).hexdigest()==r['sha256'],k
  with p.open('xb')as f:f.write(b)
 assert sha(p)==r['sha256'],k
 return p
def save(out,fn):
 s=json.dumps(out,sort_keys=True,indent=1,ensure_ascii=False)+'\n';p=D/fn
 if '--make'in sys.argv:p.write_text(s)
 else:assert p.read_text()==s,fn
if __name__=='__main__':
 freeze()
 for k in json.loads((D/'inputs.json').read_text()):print(k,sha(get(k))[:11])
 for e in ['ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt']:print(e,sha(triples.source(e))[:12])
