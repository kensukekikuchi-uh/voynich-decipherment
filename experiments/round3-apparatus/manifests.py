from cat import *
def one(key):
 a=json.loads((C/f'MS{key}.json').read_text())
 url=next(o["url"] for item in a['items'] for o in item['locations'] if o['type']=='DigitalLocation')
 m=fetch(f'MS{key}_iiif.json',url)
 if not m:return
 d=json.loads((C/m['file']).read_text())
 m['ms']=key
 q=d['sequences'][0]['canvases'] if 'sequences' in d else d['items']
 print(key,len(q),[k['label'] for k in q[:6]],flush=True)
 return m
if __name__=='__main__':
 with ThreadPoolExecutor(2) as p: res=[i for i in p.map(one,catalogs) if i]
 path='https://collections.library.yale.edu/manifests/2002046'
 m=fetch('Yale408.json',path);res.append(m)
 Path("manifests.json").write_text(json.dumps(res,indent=2)+'\n')
