"""Independent verification of static files and extracted public text if the Getty HTML changed."""
from pathlib import Path
from audit import root,json,read_sheet,hashlib
from prospect import heldout
def check():
 for nm,record in json.loads(Path('inputs.json').read_text()).items():
  file=root/nm
  if hashlib.sha256(file.read_bytes()).hexdigest()==record['sha256']:continue
  if nm.startswith('m42get') and nm.endswith('.html'):
   texts=dict(read_sheet(file));loc=file.stem[6:];n=int(loc[:-1]);start=117 if n<=126 else 196
   hist=json.loads(Path('counts.json').read_text())['historical']
   for lang in ['nahuatl','spanish']:
    seen=hashlib.sha256(texts[lang].encode()).hexdigest() if lang in texts else None
    assert seen==hist[f'{start}.{lang}']['sha256'].get(loc),nm
  elif nm.startswith('m42x') and nm.endswith('.html'):
   pos=file.stem[4:];grp='127' if int(pos[:-1])<=136 else '206'
   data=heldout(file); observed=hashlib.sha256(data.encode()).hexdigest() if data else None
   assert observed==json.loads(Path('prospect.json').read_text())[grp]['sheet_digests'].get(pos),nm
  else:raise ValueError(nm+': changed')
  print(nm,'wrapper changed; required text fields identical')
 print('Verified all extracted sources')
if __name__=='__main__':check()
