"""Native IIIF details. Regions are searched using miniatures only, before drawing any conclusion about visibility."""
import json
from concurrent.futures import ThreadPoolExecutor
from acquire import fetch,Path,D
REGIONS={'32v':[(3750,1300,740,1000),(1780,1230,730,850),(3750,2250,740,760)],'49r':[(210,3340,1000,980),(210,4200,1000,600),(3690,3300,750,870)],'107v':[(1720,650,840,850),(2360,710,1000,1000),(1790,1300,770,800)],'114v':[(3950,2100,990,1000),(5600,2200,420,880),(1780,2190,830,900)]}
def main():
 u={c['label'][2:]:c['images'][0]['resource']['service']['@id'] for c in json.loads((D/'dur.json').read_text())['sequences'][0]['canvases']}
 todo={f'D{f}_{i}.jpg':u[f]+'/'+','.join(map(str,box))+'/full/0/default.jpg' for f,regions in REGIONS.items() for i,box in enumerate(regions)}
 data={}
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures={k:pool.submit(fetch,(k,v)) for k,v in todo.items()}
  for name,job in futures.items():
   try:
    p,data[name]=job.result()
    print(name,data[name]['size'])
   except Exception as e:print(name,str(e)[:160])
 out=json.dumps(data,indent=2,sort_keys=True)+'\n';p=Path('durham-details.json')
 if p.exists():assert p.read_text()==out
 else:p.write_text(out)
if __name__=='__main__':main()
