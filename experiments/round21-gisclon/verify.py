"""Inputs and audit of outcomes. python verify.py with optional external source directories."""
import sys,hashlib,json,re
from pathlib import Path
from alphabet import sha,R,K
from itertools import product
source={
'21031442':'8f7dea7b9bc9f059b823eb7d1d552037d3784a29995dff2477516a0653c46243',
'21214925':'b7c8a4fd0b0c32a1936e27da4460b2e6c8c998956dd8c2ad662f6561518ebb47',
'21215257':'5009f630dd907d036d0998645950b7f784739c9c7e1cfeaa395e96d978b41202'}
prior={'locations.py':'7720fb66de9872c9f954cf19c9937687378f433626d28a7ef5caa4e17ec4f144','table.py':'3e78cba477e6fecedecfeb9541274dd539629903122ac0a76d54f634f71c2c2c','latin.py':'691a54aec2f7aa8e2abed2e0a4bb5b7f87cd37438eaf898b72327db46b7ddbeb'}
pictures={
 '1006114.jpg':'0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88',
 '1006078.jpg':'826533a0760798acf5a4caa01ac29fe95eb1ed13a9fb26ac82900a8aea11d53f',
 '1006085.jpg':'c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40',
 'bsb61.jpg':'6a6b7607ac185a1a71480fea747836465dcec51689eaa88d45a33623c08094da',
 'bsb76.jpg':'f8721297d0a412297dea0d963176eded386ca34eb077ac8f02f37eca53460835'}
def read(f):return json.loads(Path(f+'.json').read_text())
def run(dirs):
 assert sha(Path('PLAN.md').read_bytes())==Path('LOCK').read_text().split()[0]
 for name,s in prior.items():assert sha((R/'round20-bhati'/name).read_bytes())==s
 if dirs:
  def locate(fn):return next(Path(d)/fn for d in dirs if (Path(d)/fn).is_file())
  for n,checksum in source.items():
   b=json.loads(locate(n+'.json').read_bytes())['data']['attributes']
   assert b['doi']=='10.5281/zenodo.'+n
   assert sha(b['descriptions'][0]['description'].encode())==checksum
  for f,h in pictures.items():assert sha(locate(f).read_bytes())==h,f
 d=read('alphabet');fl=d['florio']
 # Independent direct Cartesian enumeration (no segmentation search).
 assert set(d['calibration']['full']['kodalchy']['all'])=={k+o+'taur'+y for k,o,y in product(K['k'],K['o'],K['y'])}
 assert set(d['calibration']['full']['kydainy']['all'])=={k+y+'tar'+z for k,y,z in product(K['k'],K['y'],K['y'])}
 assert d['calibration']['full']['kodalchy']['matching']==['centaurium']and not d['calibration']['full']['kydainy']['matching']
 assert d['calibration']['skeleton']['kydainy']['matching']==['cantaran']
 for c in ['purslane','mallow']:
  for name,row in fl['gloss_rows'][c]:
   assert not re.match('^[cq]n?r',re.sub('[aeiouy]','',name))
   assert not re.match('^[cq]en?r',name)
 x,y=read('position'),read('runs')
 for ed in x:
  for seq in ['shor.ckhy.chol','chan.saiin']:
   a=x[ed]['herbal'][seq]['split'];b=y[ed]['split'][seq]
   assert a['line']==b['row'] and a['line']['ordered']==1 and b['run']['ordered']==0
   assert a['line']['ordered_in']==['f2r.7' if seq.startswith('shor') else 'f2r.12']
   if seq.startswith('chan'):assert set(a['face']['adjacent_in'])==set(['f2r','f21r'])
 for mode in ('print','print_dehyphen'):
  t=[v[mode]for v in read('parallel').values()]
  assert sum(a['ordered_adjacent']for a in t)==sum(a['planted_recovered']for a in t)==44
  assert sum(a['same_pb_lb']for a in t)==41
  assert sum(a['opposite_adjacent']for a in t)==0
 print('verified; external files',len(source)+len(pictures) if dirs else 'not requested')
if __name__=='__main__':run(sys.argv[1:])
