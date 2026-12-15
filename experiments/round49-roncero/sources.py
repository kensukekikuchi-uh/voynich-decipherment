from sheets import *
import zipfile,re
from lxml import html
C=Path(os.environ["VM_ASC"]); G=Path(os.environ.get("VM_GLYPHS","/tmp/vm-units/glyph.zip"))
trans={"ZL":R/'ZL3b-n.txt',"IT":R/'calendar/IT2a-n.txt',"RF":R/'calendar/RF1b-er.txt'}
files={"paper":C/'49ron.htm',"catalogue":C/'49q20.htm',"margins":M/'margins.json',"heights":M/'lines.json',"glyphs":G,**trans,**{f:P/(f+'.jpg')for f in X}}
def sources():
    u={'paper':'https://www.academia.edu/145399022/EN_Functional_Reconstruction_of_the_Voynich_Manuscript_lc_1_','catalogue':'https://www.voynich.nu/q20/index.html',
       'margins':'../round3-star-geometry/margins.json','heights':'../round3-star-geometry/lines.json',
       'glyphs':'https://ryanallen.com/voynich/glyph-map/glyph-map.zip'}
    u.update({v:'https://www.voynich.nu/data/'+p.name for v,p in trans.items()})
    with zipfile.ZipFile(G) as z:
        for row in z.read('glyph-map/pages.tsv').decode().splitlines()[1:]:
            f,ref,w,h,s,canvas,link=row.split('\t')
            if f in X:
                assert sha(files[f])==s
                assert Image.open(files[f]).size==(int(w),int(h))
                u[f]=link
    assert set(files)==set(u)
    return {k:dict(sha256=sha(p),url=u[k],name=p.name) for k,p in files.items()}
def verify():assert json.loads(Path('SOURCES.json').read_text())==sources()
def article():
    s=html.fromstring(files['paper'].read_text(encoding='utf8')).xpath('//div[@class="plain notranslate"]')[0].text_content()
    assert hashlib.sha256(s.encode()).hexdigest()=='87a5f95555b3cc5f30025d396e00339119b07989fc5584ad44a7319a4305b978'
    u=['']+s.splitlines()
    assert '103r' in u[3167]and '104v' in u[3176] and '104r' in u[3837]and '103r' in u[3855]and '108v' in u[3856]
    seq={'f103r':u[3168].strip().split(),'f104v':u[3177].split('Functional')[0].strip().split()}
    assert list(seq.values())==[['pchol','shol','dy','ok','sheey','daiin'],['pchol','qokeedy','aiin','ok','shol','qo']]
    head=[(i,int(m[1]))for i,t in enumerate(u) if i>5600 and (m:=re.match(r'Recipe No\. (\d+) ',t.strip()))]
    assert [n for _,n in head]==list(range(1,15))
    stars=''.join({'Hollow':'H','Solid':'S','Special':'*'}[u[i+1].strip().lstrip('[').split()[0]]for i,n in head)
    assert stars=='HHSHHSSSS*SSSS'
    return seq,stars
if __name__=='__main__':store('SOURCES.json',sources());verify();print(article())
