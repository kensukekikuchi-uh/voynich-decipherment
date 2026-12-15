from catalog import C,fetch,json,Path
from concurrent.futures import ThreadPoolExecutor
def get(a):
 q=fetch('https://openaccess-api.clevelandart.org/api/artworks/'+a,a+'.json')
 if not q:return
 j=json.loads((C/q['name']).read_text())
 print(a,j.get('message'),flush=True)
 d=j.get('data')
 if d and isinstance(d,dict):
  print(a,d['accession_number'],d.get("inscriptions"),d.get('images',{}).get('web'),flush=True)
  return q
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  a=[q for q in pool.map(get,['1941.550','1965.553','1954.258','1953.287','1945.28']) if q]
 Path('cma.json').write_text(json.dumps(a,indent=2)+'\n')
