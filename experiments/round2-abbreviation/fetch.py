"""Download only publicly released research editions, with pinned SHA256 checks."""
from pathlib import Path
import urllib.request,shutil,tarfile,sys,os
from prepare import check,sha
CORPORA={
 'ReF.tgz':('https://zenodo.org/api/records/5793616/files/ReF-v1.0.2.tar.gz/content','288a478d02de5796d14faa0b669879dc6bf67c47e2d7ee261815e15120b99f0e'),
 'French.zip':('https://zenodo.org/api/records/18280802/files/data.zip/content','ab2a8a36aaad5c11ffaf3722c1eb6b3c23cb378a4a48ccf599710c2f3260b575'),
 'PPEA-F-text.xml':('https://piers.chass.ncsu.edu/xml/F/text','e93dde703c208fa4890c4d6295f9418bf4176d30edba190f014584071d3ab9e7'),
 'PPEA-L-text.xml':('https://piers.chass.ncsu.edu/xml/L/text','040290528274286604802242d9a4b5bc95832265b9104a0b669c2bf1dbd6a827'),
 'Cambridge.xml':('https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/MS-ADD-09308/','343c744096d36e190175c951c6cfee6a16bf01feb65ace57960c661be2bcd320'),
}
IVTFF={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'}
GERMAN={'F120.xml':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
 'F001.xml':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
 'F167.xml':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563',
 'F292.xml':'0210231ec110bc66593f0817fadf746c8925075c413036ca6eca249b4c0d1b49'}
def verify(D):
    for f,h in GERMAN.items():check(D/f,h)
    for f,(_,h) in CORPORA.items():
        if f!='ReF.tgz':check(D/f,h)
if __name__=='__main__':
    D=Path(sys.argv[1]);D.mkdir(exist_ok=True,parents=True)
    for f,(url,h) in {**CORPORA,**{k:("https://www.voynich.nu/data/"+k,h)for k,h in IVTFF.items()}}.items():
        p=D/f
        if not p.exists():
            req=urllib.request.Request(url,headers={'User-Agent':'MS408Research/1.0 (public transcription comparison)','Accept':'*/*'})
            with urllib.request.urlopen(req,timeout=450) as r,p.with_suffix('.part').open('wb') as w:shutil.copyfileobj(r,w)
            check(p.with_suffix('.part'),h).rename(p)
        print('OK:',check(p,h))
    with tarfile.open(D/'ReF.tgz','r|gz') as a:
        for x in a:
            f=Path(x.name).name
            if f not in GERMAN or not x.isfile():continue
            b=a.extractfile(x).read()
            if sha(b)!=GERMAN[f]:continue
            if not (D/f).exists():(D/f).write_bytes(b)
            print('OK:',check(D/f,GERMAN[f]))
    verify(D)
