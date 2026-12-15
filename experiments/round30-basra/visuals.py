"""Optional: locally view diagnostic crops after python fetch.py --visual.
Pillow and PyMuPDF are optional; no OCR is treated as photographic ground truth.
Renders are outside this discussion package. Do not redistribute without checking rights.
"""
from audit import inputs,src
from PIL import Image
import fitz
if __name__=='__main__':
    inputs({'visual'})
    folder=src/'inspections'
    folder.mkdir(exist_ok=True)
    for name,region in [('f113r',(160,90,1480,308)),('f112v',(557,2960,1500,3170)),('f75r',(400,2999,2110,3160))]:
        with Image.open(src/(name+'.jpg')) as image:
            image.crop(region).save(folder/(name+'.png'))
    doc=fitz.open(src/'m30bm.pdf')
    assert len(doc)==314
    for page,region in [(188,(40,293,515,340)),(188,(34,55,522,382)),(253,(25,256,516,348)),(255,(18,69,539,563))]:
        p=doc[page-1]
        p.get_pixmap(clip=fitz.Rect(*region),matrix=fitz.Matrix(3,3)).save(str(folder/('bm-'+str(page)+'-'+str(region[1])+'.png')))
