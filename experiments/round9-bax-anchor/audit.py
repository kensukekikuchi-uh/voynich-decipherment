"""Independent raw-line checks and fixed photograph identity checks. No write or download."""
from pathlib import Path
import re,hashlib,json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round5-face-repeat'))
import triples
def read(k):return json.loads((D/(k+'.json')).read_text())
def audit():
 o=read('measure')
 s=triples.source('ZL3b-n.txt').read_text('latin1').splitlines()
 h={r[1:r.index('>')]for r in s if r.startswith('<f')and' $I=H 'in r and' $H=1'in r and ','not in r.split('>')[0]}
 assert sorted(h)==o['sample'] and len(h)==95
 for ed,r in o['editions'].items():
  source=triples.source(ed).read_text('latin1').splitlines()
  lines={t.split(',')[0][1:]:t.split('>',1)[1].strip()for t in source if t.startswith('<f')and re.match(r'^<f[0-9]+[rv][0-9]*\.[0-9]+,.P0>',t)}
  assert (r['targets']['f3v']['any'][0][1],r['targets']['f3v']['any'][1][1])==(1,6)
  wanted=r'(?:9?hoam)'if ed.startswith('GC')else r'(?:y?koaiin)'
  hits=[]
  for loc,t in lines.items():
   pg=loc.split('.')[0]
   if pg not in h:continue
   v=re.sub(r'<![^>]*>|<%>|<\$>','',t)
   for m in re.finditer('(?:^|[.]|<->)('+wanted+')(?=[.]|<->|$)',v):
    hits.append((loc,m[1]))
  want=[(p,w)for p,_,w in r['targets']['f3v']['any']+r['background']['occurrences']]
  assert sorted(hits)==sorted(want),(ed,hits)
  assert all(not a['any']for pg,a in r['targets'].items()if pg!='f3v')
 assert o['editions']['ZL3b-n.txt']['targets']['f10v']['opening'] is None
 assert o['local']['background']['other_rows']['examples']['prefixed_y']==[['f51v.3','tchody']]
 a=read('fig20')
 for block,key in [(a['left'],'P89'),(a['right'],'L359'),(read('origin'),'L93')]:
  score={n:u['correlation']for n,u in block['results'].items()}
  assert max(score,key=score.get)==key and score[key] > 2*max(v for k,v in score.items()if k!=key)
 assert '2801pg40q' in a['princeton']['Identifier'][0] and a['princeton']['Date']==['1700-1767']
 assert a['left']['results']['P89']['folio_label']=='f. 42a'
 print('OK: two published images and institutional sample, raw exact hits, alternative editions, ambiguous f10v, local repetition.')
if __name__=='__main__':audit()
