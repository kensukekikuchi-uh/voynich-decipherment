"""Offline checks by default. --fetch obtains only pinned public documents, never executes them."""
from pathlib import Path
import os,shutil,tempfile,subprocess,sys,hashlib,json,argparse
here=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_dir(root):
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,n=line.split(None,1);assert sha(root/n)==h,n
 print('Bundle: checksums pass')
def internal():
 a=json.loads((here/'native.json').read_text())
 b=json.loads((here/'lex.json').read_text())
 assert a['archive_counts']==a['independently_rendered']==[18039,37024] and a['gloss_confidence_discrepancy_count']==0
 assert a['eye_all']==1000 and a['eye_direct']==889
 assert [a[q]['distinct_sequences']for q in ('direct_reverse','observed_reverse')]==[128,384]
 assert all(c['rule']=='direct' for c in a['ordered_slots']) and len(a['ordered_slots'])==9
 assert [v['prefer_same']for v in a['blind']]==[12,12]
 assert [v['exact_certain']for v in a['blind']]==[12,10]
 assert [v['whole_exact_locations']for v in a['ivtff'].values()]==[[30],[30],[]]
 assert [len(v['equal_slots'])for v in a['ivtff'].values()]==[9,9,7]
 for method,n,nocc in [('tesseract',12640,303),('embedded',12656,295),('flat',12652,300)]:
  secs=list(b[method].values())
  assert len(secs)==3
  assert sum(sum(n for p,n in s['pages'].items()if int(p)not in (54,78))for s in secs)==n
  assert sum(s['counts']['occhi']+s['counts']['occhio']for s in secs)==nocc
  assert not any(s['diagnostics']for s in secs)
  assert all(not s['counts'][w]for s in secs for w in 'occhigione occhigion accede acceede sciede chiede occhiar occhial'.split())
 print('Internal counts and checks: pass (not a re-download)')
def get(path,url,digest,fetch=False):
 path=Path(path)
 if not path.exists():
  if not fetch:raise FileNotFoundError(str(path)+' missing; use --fetch or prepare a cache')
  path.parent.mkdir(exist_ok=True,parents=True)
  with tempfile.NamedTemporaryFile(dir=path.parent) as f:
   subprocess.run(['curl','--proto','=https','--max-time','180','--retry','2','-fLsS',url,'-o',f.name],check=True)
   assert sha(f.name) in digest,(url,sha(f.name))
   with path.open("xb")as out:shutil.copyfileobj(f, out)
 assert sha(path)in digest,(url,sha(path))
 return path.resolve()
def run(cache,mode,fetch):
 import native
 env=dict(os.environ)
 vmroot=Path(env.get("VM_ROOT",here.parent)).resolve()
 with tempfile.TemporaryDirectory(prefix='vlegels-audit-')as td:
  td=Path(td)
  def run_py(script,results):
   subprocess.run([sys.executable,'-B',str(here/script)],env=env,cwd=td,check=True,stdout=subprocess.DEVNULL)
   for r in results:assert sha(td/r)==sha(here/r),(r,sha(td/r))
   print(script,'exact files:',results)
  if mode in ('native','all'):
   archive=get(cache/'vlegels.zip','https://codeload.github.com/leonvlegels/Voynich/zip/'+native.commit,
             ['0369743e072f64818397445b3eb8d3ca5535926a94395a89308f6abd4251919e','cbdaf2989b177ba0b59a9ef65c60590216cc42ef8cd07f2e63023cfc0cbe9b66'],fetch)
   shutil.copyfile(archive,td/'vlegels.zip')
   for file,digest in native.editions.items():
    p=vmroot/file
    source=get(p if p.exists()and sha(p)==digest else cache/'editions'/file,'https://www.voynich.nu/data/'+p.name,[digest],fetch)
    (td/'editions'/file).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(source,td/'editions'/file)
   env['VM_ROOT']=str(td/'editions')
   for r in ('blind.json','panel.json'):shutil.copyfile(here/r,td/r)
   run_py('native.py',['native.json'])
  if mode in ('panel','all'):
   pic=get(Path(env.get('PAGE',cache/'f77v.jpg')),'https://collections.library.yale.edu/iiif/2/1006213/full/full/0/default.jpg',
         ['e2e2f629753bfe6a9c111d8157ac63cfc4524966cbf367ddaaffece07cffdab2'],fetch)
   env['PAGE']=str(pic)
   run_py('panel.py',['panel.json','tokens.png'])
  if mode in ('eye','all'):
   doc=get(cache/'Spano.pdf','https://upload.wikimedia.org/wikipedia/commons/c/cb/Volgarizzamento_del_Trattato_della_cura_degli_occhi_di_Pietro_Spano_-_codice_Laurenziano_citato_dagli_accademici_della_Crusca_ora_per_la_prima_volta_stampato_%28IA_b24872945%29.pdf',['a04f0ca60f2b9070ea2f3ed6953e90f461d8569c9a8e2cccdc72dba322a73450'],fetch)
   model=get(cache/'ocr/ita.traineddata','https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/ita.traineddata',
        ['b8f89e1e785118dac4d51ae042c029a64edb5c3ee42ef73027a6d412748d8827'],fetch)
   shutil.copyfile(doc,td/'Spano.pdf');(td/'ocr').mkdir();shutil.copyfile(model,td/'ocr/ita.traineddata')
   run_py('ocr.py',[]);run_py('lex.py',['lex.json'])
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--repeat',choices=['native','panel','eye','all'])
 parser.add_argument('--fetch',action='store_true')
 parser.add_argument('--cache',type=Path,default=Path.cwd()/'inputs')
 args=parser.parse_args()
 check_dir(here);internal()
 if args.repeat:run(args.cache.resolve(),args.repeat,args.fetch)

