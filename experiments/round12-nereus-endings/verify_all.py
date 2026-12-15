"""Verify in a copy, from exact previous release + public frozen inputs.
Optional --fetch downloads *data only* to local directories; external source
is parsed for literal constants, not run.
"""
from pathlib import Path
from hashlib import sha256
from urllib.parse import quote
import os,sys,subprocess,csv
base=Path(__file__).resolve().parent
os.chdir(base)
key=Path(os.environ.get('NEREUS_CODE',base.parent/'round12-nereus-decoder')).resolve()
root=Path(os.environ.get('VM_ROOT',base/'inputs')).resolve()
os.environ['VM_ROOT']=str(root)
cache=Path(os.environ.get('NEREUS_DATA',base/'raw')).resolve()
os.environ['NEREUS_DATA']=str(cache)
url='https://zenodo.org/records/21028499/files/'
def get(f,loc,digest):
 if not f.exists():
  if '--fetch' not in sys.argv:raise FileNotFoundError(str(f))
  b=subprocess.check_output(['curl','--proto','=https','--proto-redir','=https','-fsSL','--max-time','90',loc])
  assert sha256(b).hexdigest()==digest,f
  f.parent.mkdir(exist_ok=True,parents=True)
  f.write_bytes(b)
 assert sha256(f.read_bytes()).hexdigest()==digest,f
def fetch():
 assert sha256((key/'SHA256SUMS').read_bytes()).hexdigest()=='9678b5e3988707531fa16906f8cbc97d1ec7a0659bf46ae5281795d2f85fca28'
 for s in (key/'SHA256SUMS').read_text().splitlines():
  h,f=s.split('  ')
  assert sha256((key/f).read_bytes()).hexdigest()==h
 get(root/'structure/IT2a-n.txt','https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
 for n,o,d in [
     ('VM Full Decoder.csv','decoded.csv','92f9a987b5db8b5f28f532527faa9dc60f241cc2ff520331b1823f34d16a0d53'),
     ('greek_check_stats_bi.py','stats-unexecuted.txt','eb311a7487b89314899d693751bb247347adabe0668c13e002f32384353db2e4'),
     ('legal_endings.txt','legal_endings.txt','6766045f79cc30bd60200b752edd6a7fdd876a87af7e3db1627042d04a37b342')]:
  get(cache/o,url+quote(n)+'?download=1',d)
 from Greek_controls import ROOT,FILES
 for k,(rel,off,digest) in FILES.items():get(base/(k+'.md'),ROOT+rel,digest)
 # Current works manifest can change when unrelated books are added.
 # Verification requires four immutable individual-book SHA256s and
 # the fixed offsets, never the latest non-static index.
 if Path('manifest.csv').exists():
  md=Path('manifest.csv').read_bytes()
  assert sha256(md).hexdigest()=='05a5835a89c1ef731613da6af9a15cc2678b85656d1ec7a2b0ef32beaa3f07d4'
  for row in csv.DictReader(md.decode().splitlines()):
   if row['eul_wid'] in FILES:
    rel,off,digest=FILES[row['eul_wid']]
    assert rel==row['grc_md'] and off==int(row['grc_md_text_offset'])
if __name__=='__main__':
 fetch()
 from support import save
 from mechanism import stats
 from Greek_controls import greek_controls
 from permutations import simulate
 from why import test
 save('bounds.json',stats())
 save('Greek-controls.json',greek_controls())
 save('permutations.json',simulate())
 save('why.json',test())

