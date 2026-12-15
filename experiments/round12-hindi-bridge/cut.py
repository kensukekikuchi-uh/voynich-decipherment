"""Extract just the five Perso-Arabic lines, plus the separately captioned short line.
2026 article p.15 and p.11, CC BY 4.0, no images in this bundle.
"""
import fitz,hashlib,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw
URL='https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf'
SHA='119df8ec48c34f780d5fc0cbfedb4434505a1e0e324517ab38d893dd21e57c63'
PLACES=[(15,139),(15,272),(15,397),(15,519),(15,639),(11,152)]
def document(file,fetch=False):
    if fetch and not file.exists():
        b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','125',URL])
        assert hashlib.sha256(b).hexdigest()==SHA
        file.parent.mkdir(exist_ok=True,parents=True);file.write_bytes(b)
    assert hashlib.sha256(file.read_bytes()).hexdigest()==SHA
    return fitz.open(file)
def plate(doc,file):
    im=Image.new('RGB',(1488,6*150),'white');d=ImageDraw.Draw(im)
    for j,(page,y) in enumerate(PLACES):
        shot=doc[page-1].get_pixmap(matrix=fitz.Matrix(6,6),clip=fitz.Rect(189,y-1,425,y+12),alpha=False)
        crop=Image.frombytes('RGB',(shot.width,shot.height),shot.samples)
        im.paste(crop,(48,j*150+30));d.text((12,j*150+61),str(j+1).zfill(2),fill='#ae2323')
    im.save(file)
    print(hashlib.sha256(file.read_bytes()).hexdigest())
if __name__=='__main__':plate(document(Path(sys.argv[1]),'--fetch' in sys.argv),Path(sys.argv[2]))
