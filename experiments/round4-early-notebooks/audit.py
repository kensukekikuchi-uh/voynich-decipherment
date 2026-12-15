"""Recheck catalogue work-to-manifestation links and four public image hashes; no originals distributed."""
from pathlib import Path
import json,hashlib,subprocess,sys,urllib.parse
from concurrent.futures import ThreadPoolExecutor
h=lambda blob:hashlib.sha256(blob).hexdigest()
def query(kind,ids):
 q=' OR '.join('uuid:"'+x+'"' for x in ids)
 return 'https://emlo.bodleian.ox.ac.uk/solr/'+kind+'/select?q='+urllib.parse.quote(q,safe='')+'&wt=json'
def collect(url):
 return subprocess.check_output(['curl','-fsSL','--max-time','90','--max-filesize','2500000','--proto','=https','--retry','2',url])
def project(works,instances):
 dct={d['uuid']:d for d in instances}
 pairs=[]
 for w in works:
  if not any(v in w['uuid'] for v in WORKS):continue
  ids=[s.rsplit('/',1)[1] for s in w['frbr_Manifestation-manifestation']]
  matches=[k for k in ids if k in dct];assert len(matches)==1
  k=matches[0];m=dct[k]
  assert w['uuid'] in [s.rsplit('/',1)[1]for s in m['frbr_Work-work']]
  pairs.append({'work':w['uuid'],'date':w['started_date_sort'][:10],'object':k,'shelf':m['dcterms_identifier-shelf_'].removeprefix('shelf_'),'catalog_opened':m.get('ox_opened'),'number_of_objects':len(ids)})
  if w['uuid']==WORKS[-1]:
   assert w['mail_destination-indef_inferred'] is True
   assert w['dcterms_language']=='Latin' and w['author_sort'].startswith('Marci') and w['recipient_sort'].startswith('Kircher')
 return sorted(pairs,key=lambda z:z['date'])
WORKS=['27eb93a0-3032-4aed-9210-431f20a19fe5','3fb5057c-c98e-4a66-aee4-bf93b77f5c99','391b5865-3727-472d-8ea0-8f76dd9fd15a','5cd1b05b-b6c9-459f-9a74-91c92b3b993d','63553deb-7c9d-451c-bac6-7844cdba7bc2']
def main():
 base=Path(__file__).resolve().parent; md=(base/'README.md').read_text()
 doc=json.loads((base/'catalog.json').read_text())
 assert WORKS==[p['work']for p in doc['pairs']]
 assert [p['date']for p in doc['pairs']]==['1638-12-25','1639-01-08','1639-03-12','1639-04-27','1640-09-12']
 for p in doc['pairs']:
  assert '/work/'+p['work'] in md and '/manifestation/'+p['object'] in md
 assert all(x in md for x in doc['images'])
 print('5 matched works, manuscript references and links; 4 linked images.')
 if len(sys.argv)==1:return
 assert sys.argv[1:] == ['online']
 with ThreadPoolExecutor(max_workers=3)as ex:
  w,m,*s=ex.map(collect,[query('works',WORKS),query('manifestations',[p['object']for p in doc['pairs']]),*doc['images']])
 got=project(*[json.loads(b)['response']['docs']for b in [w,m]])
 assert got==doc['pairs'],got
 for url,b in zip(doc['images'],s):
  assert h(b)==doc['images'][url],url
 print('Public metadata projection + 4 image SHA-256 checks pass.')
if __name__=='__main__':main()
