"""Verify the two post-hoc VIVE comparanda from the gallery 1 image."""
from catalog import C,fetch,Path,json
from PIL import Image
urls={"51":"https://vive.cultura.gov.it/_cmscatalog/sites/default/files/styles/img_gallery/public/elemento_gallery/0177bis-b%20A001%20Manifattura%20romana%20o%20alto%20Lazio%2C%20orciolo%20apotecario%2C%20inv.%20TR%2051%2C%20Museo%20di%20Palazzo%20Venezia%2C%20Roma%20005%20copia.jpg.webp?itok=eJ2MfeU8","52":"https://vive.cultura.gov.it/_cmscatalog/sites/default/files/styles/img_gallery/public/elemento_gallery/0177bis-a%20A001%20Manifattura%20romana%20o%20alto%20Lazio%2C%20orciolo%20apotecario%2C%20inv.%20TR%2052%2C%20Museo%20di%20Palazzo%20Venezia%2C%20Roma%20009%20copia.jpg.webp?itok=XPXI4-2N"}
m=[];sheet=Image.new('RGB',(1000,510),'white')
for i,(k,url) in enumerate(urls.items()):
 rec=fetch(url,'TR'+k+'.webp')
 if rec:
  m.append(rec)
  im=Image.open(C/rec['name']);im.thumbnail((490,500))
  sheet.paste(im,(i*500+(500-im.width)//2,0))
sheet.save(C/'vive.jpg',quality=94)
Path('vive_photos.json').write_text(json.dumps(m,indent=2)+'\n')
print(len(m))
