import fitz,hashlib
from pathlib import Path
p=Path('11180632.pdf')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='2855e704178c259740cd9d71471d5c5afe27e03f868e52c55eeca500d489ee34'
c=fitz.open(p)
for f,y0,y1 in [(34,59,423),(34,421,730),(35,59,386)]:
 a=c[f-1]
 out=Path('q'+str(f)+'_'+str(y0)+'.png')
 a.get_pixmap(matrix=fitz.Matrix(5,5),clip=fitz.Rect(257.8,y0,318.4,y1),alpha=False).save(out)
 print(out,hashlib.sha256(out.read_bytes()).hexdigest())
