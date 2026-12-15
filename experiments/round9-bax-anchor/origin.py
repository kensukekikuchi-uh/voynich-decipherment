"""Link the UBL Special Collections picture to a second original page."""
from compare import *
B='https://www.leidenspecialcollectionsblog.nl/articles/greek-learning-in-the-arab-world-the-materia-medica-of-dioscorides'
I='https://www.leidenspecialcollectionsblog.nl/images/uploads/UBLOHS_Or_289_f44a_600.jpg'
def work():
 q=grab('UBL-44a.jpg',I);assert sha(q)=='368d0e86e2d15dddf7ab4a4ac836af96b7714bc5c4421bb4fe70f8e0883689de'
 o=proofset(I,Image.open(q),0,['L92','L93','L94'])
 o['library_page']=B;o['sha256']=sha(q);o['library_folio']='Or. 289 f. 44a'
 raw=[93,95,349,351,353,355,357,359,361,363,365]
 o['pencil_numbers']=[dict(pdf_page=k,modern_number=(k-5)//2,**plate(f'L{k}')[1])for k in raw]
 # Existing numbers visually read directly from the full-page photographs, not typeset page numbers.
 if '--preview'in sys.argv:
  im=Image.new('RGB',(900,145*((len(raw)+3)//4)),(255,255,255));d=ImageDraw.Draw(im)
  for i,k in enumerate(raw):
   p=plate(f'L{k}')[0];image=Image.open(p)
   x=i%4*225;y=i//4*145
   im.paste(image.crop((0,0,220,120)),(x,y+20));d.text((x+6,y+2),f'PDF p. {k}',fill='black')
  im.save(C/'bax-pencils.png')
 save(o,'origin.json');print('f44a ->', {a:r['correlation']for a,r in o['results'].items()})
if __name__=='__main__':work()
