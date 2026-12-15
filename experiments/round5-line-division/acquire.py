from textprep import *
from fetch import CORPORA
import hashlib,subprocess,tarfile
def main(D):
    D.mkdir(exist_ok=True,parents=True)
    for f in ['ZL3b-n.txt','IT2a-n.txt','ReF.tgz']:
        if f=='ReF.tgz'and all((D/a).exists()for a in GERMAN):continue
        url,h=CORPORA[f] if f=='ReF.tgz' else ('https://www.voynich.nu/data/'+f,IVTFF[f])
        p=D/f
        if not p.exists():
            p2=D/(f+'.part')
            subprocess.run(['curl','--retry','1','-fsSL','--max-time','600','-o',str(p2),url],check=True)
            check(p2,h).rename(p)
        check(p,h)
        if f=='ReF.tgz':
            with tarfile.open(p,'r|gz')as z:
                for t in z:
                    name=Path(t.name).name
                    if name not in GERMAN or not t.isfile()or (D/name).exists():continue
                    data=z.extractfile(t).read()
                    if hashlib.sha256(data).hexdigest()==GERMAN[name]:
                        with (D/name).open('xb')as g:g.write(data)
    for a,h in GERMAN.items():check(D/a,h)
if __name__=='__main__':main(Path(sys.argv[1]))
