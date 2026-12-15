"""One post-coding check of stained ink, Yale f102v1. Does not modify original visual coding."""
from cat import C,fetch,json,Path
from PIL import Image
d=json.loads((C/'Yale408.json').read_text())['items'][181]
base=d['items'][0]['items'][0]['body']['service'][0]['@id']
r=fetch("V181_detail.jpg",base+"/340,210,475,2470/full/0/default.jpg")
if r:
 a=Image.open(C/r["file"])
 r.update(ref=d['id'],dimensions=a.size)
 Path('postcheck.json').write_text(json.dumps(r,indent=2)+'\n')
 a.thumbnail((425,1240))
 a.save(C/'V181_detail_screen.jpg',quality=96)
