"""Run offline summary checks by default. --rerun retrieves no data unless --fetch is set."""
from pathlib import Path
import hashlib,os,sys,tempfile,shutil,subprocess,json,argparse
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
here=Path(__file__).resolve().parent
commit='464b486e17d968c306d2b84c57fe71d1233be459'
repo='https://raw.githubusercontent.com/denoflore/ZFD/'+commit+'/'
sources={'comp.md':repo+'docs/CROATIAN_MEDICAL_COMPARANDA.md','METHODOLOGY.md':repo+'METHODOLOGY.md',
 'batch.txt':repo+'transcription/scripts/batch_transcribe.py','decoder.txt':repo+'06_Pipelines/zfd_decoder_v2.py',
 'karlobag.pdf':'https://hrcak.srce.hr/en/file/135982','study.pdf':'https://hrcak.srce.hr/file/470862'}
def obtain(p,url,digest,fetch):
 p=Path(p)
 if not p.exists():
  if not fetch:raise FileNotFoundError(str(p)+' absent. Pass --fetch if desired')
  p.parent.mkdir(exist_ok=True,parents=True)
  with tempfile.NamedTemporaryFile(dir=p.parent)as tmp:
   subprocess.run(['curl','--proto','=https','--max-time','180','--retry','2','-fsSL',url,'-o',tmp.name],check=True)
   assert sha(tmp.name)==digest,(url,sha(tmp.name))
   with p.open('xb')as fp:shutil.copyfileobj(tmp,fp)
 assert sha(p)==digest,p
 return p.resolve()
def repeat(args):
 with tempfile.TemporaryDirectory(prefix='history-audit-')as td0:
  td=Path(td0)
  for f in ('gate.py','transfer.py','power.py','audit.py','LOCK','PLAN.md'):shutil.copyfile(here/f,td/f)
  for line in (here/'LOCK').read_text().splitlines():
   h,n=line.split(None,1)
   if n in sources:shutil.copyfile(obtain(args.cache/n,sources[n],h,args.fetch),td/n)
  env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
  for k,file,url,h in [('LSI','LSI_ivtff_0d.txt',repo+'02_Transcriptions/LSI_ivtff_0d.txt','3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa'),
                     ('EYE','Spano.pdf','https://upload.wikimedia.org/wikipedia/commons/c/cb/Volgarizzamento_del_Trattato_della_cura_degli_occhi_di_Pietro_Spano_-_codice_Laurenziano_citato_dagli_accademici_della_Crusca_ora_per_la_prima_volta_stampato_%28IA_b24872945%29.pdf','a04f0ca60f2b9070ea2f3ed6953e90f461d8569c9a8e2cccdc72dba322a73450')]:
   env[k]=str(obtain(os.environ.get(k,args.cache/file),url,h,args.fetch))
  root=Path(os.environ.get('VM_ROOT',here.parent))
  for f,h in [('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
     ('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')]:
   p=root/f
   src=obtain(p if p.exists() and sha(p)==h else args.cache/f,'https://www.voynich.nu/data/'+p.name,h,args.fetch)
   (td/f).parent.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(src,td/f)
  env['VM_ROOT']=str(td)
  for f,result in [('gate.py','gate.json'),('audit.py',None),('transfer.py','test.json'),('power.py','power.json')]:
   subprocess.run([sys.executable,'-B',f],cwd=td,check=True,env=env,stdout=subprocess.DEVNULL)
   if result:assert sha(td/result)==sha(here/result),result
   print(f,'pass')
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--fetch',action='store_true');p.add_argument('--rerun',action='store_true');p.add_argument('--cache',type=Path,default=Path('inputs'))
 a=p.parse_args()
 for l in (here/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1);assert sha(here/n)==h,n
 d=json.loads((here/'test.json').read_text())
 g=json.loads((here/'gate.json').read_text())
 b=json.loads((here/'power.json').read_text())
 assert all(s['pass_gate']and s['pages']['135']['score']==7 and s['other_best']==2 and s['reverse']==1 and s['tail']==8 for s in g.values())
 assert d['LSI']['n']==37911
 for e in ['LSI','LSI+44a','IT','ZL']:
  assert d[e]['modes']['recipe_CRO']['one']['best']==0
  for m,r in d[e]['modes'].items():
   assert r['one']['bilingual']['pairs']==0 and r['exact']['best']==0 and r['one']['best']<=1
   assert not r['one']['gate_candidates'] and len(r['any_unknown_one']['gate_candidates'])==2
 for k,r in b.items():assert r['fixture']['soft']['role_score']==(8 if k=='ZL'else 7)
 print('Local checksum and summary checks pass')
 if a.rerun:repeat(a)
if __name__=='__main__':main()

