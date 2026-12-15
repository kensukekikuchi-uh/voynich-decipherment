"""Recover numbered row positions in the public plain-text extraction, without looking up manuscript data."""
from pathlib import Path
import hashlib, re, os, json
from lxml import html
C=Path(os.getenv("VM_ASC","."))
def sha(x):return hashlib.sha256(x.encode('utf-8')).hexdigest()
def cells(p):return [' '.join(x.split())for x in re.split(r'\n\s*\n',p.strip())]
def dump(a):return json.dumps(a,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def data():
    s=(C/'44og.htm').read_text(encoding='utf8')
    t=html.fromstring(s).xpath("//div[@class='plain notranslate']")[0].text_content()
    sub=t[t.index("Table A:"):]
    assert sha(sub)=='8398c861bfc0b5cef67fbff817b7a4701dcea785f6bb2d04c0889921effa05ef'
    pages=sub.split('\x0c')
    assert len(pages)==27 and not pages[-1]
    pp={i:cells(p) for i,p in enumerate(pages,4)}
    A=[];B=[];Z=[]
    for p in range(4,14):
        dest=A if p<=6 else B
        cs=pp[p]
        for j,n in enumerate(cs):
            if not n.isdigit():continue
            assert len(dest)+1==int(n)
            left,right,rune=cs[j+1:j+4]
            assert all(re.fullmatch('[a-z]+',v) for v in (left,right)),(p,j,left,right)
            rr=rune.replace(' ','').split('/')
            assert all(re.fullmatch(r'[\U00010C00-\U00010C4F]+',r) for r in rr)
            dest.append(dict(id=int(n),page=p,cell=j,left=left,right=right,runes=rr))
    assert len(A)==29 and len(B)==100
    for p in range(15,29):
        cs=pp[p]; ids=sorted([int(v) for v in cs if v.isdigit()])
        fi=[(j,v.split()[-1])for j,v in enumerate(cs) if re.fullmatch(r'(?:lody )?f\d+[rv]\d*',v)]
        assert len(fi)==len(ids)
        for n,(j,folio) in zip(ids,fi):
            assert n==len(Z)+1
            # Physical sequence of folio anchors ordered within page. Some page-extracted column labels are displaced.
            a,b,r=cs[j+1:j+4]; a0,b0,r0=a,b,r
            # The 91st has one at the top of the page and a second copy by the folio;
            # R91 and R96 cells are not securely assigned, so flag both and omit from rune counts.
            if n==91:
                b=pp[27][4];r=pp[27][54];b0=r0=''
                assert b==a
            if n==96:r=pp[27][55];r0=''
            assert re.fullmatch('[a-z ]+',a) and re.fullmatch('[a-z ]+',b)
            assert re.search('[\U00010c00-\U00010c4f]',r)
            # Record both interpretations at page breaks. No change to the first printed block in a0,b0.
            if n==7:
                assert pp[16][6]==pp[16][7]=='soror oty'
                a+=' '+pp[16][6];b+=' '+pp[16][7];r+=' '+pp[16][8]
            if n==53:
                assert pp[22][8]=='lody f28r';b+=' lody'
            if n==68:
                assert pp[24][5]=='toor daor';b+=' '+pp[24][5];r+=' '+pp[24][6]
            if n==83:
                assert pp[26][6]=='g';a+=' g'
            row=dict(id=n,page=p,cell=j,folio=folio,eva=a,glyph=b,runes=r,eva0=a0,glyph0=b0,runes0=r0,
                adjoins_number=cs[j-1]==str(n),cross=n in {7,53,54,68,83,91,96},seen=n in {1,2,3,81,82,83})
            Z.append(row)
    assert len(Z)==100
    return A,B,Z
def tsv(Z):
    return ''.join(f"{z['id']}\t{z['folio']}\t{z['eva']}\t{z['glyph']}\n"for z in Z)
def audit():
    A,B,Z=data()
    print(dump(dict(A=sha(dump(A)),B=sha(dump(B)),C=sha(dump(Z)),count=[len(A),len(B),len(Z)],
        pairs=sha(tsv(Z)),different_letters=[z['id']for z in Z if z['eva'].replace(' ','')!=z['glyph'].replace(' ','')],
        different_spacing_or_letters=[z['id']for z in Z if z['eva']!=z['glyph']],
        offsets_C={z['id']:[z['page'],z['cell'],z['adjoins_number'],z['cross'],sha(dump(z))]for z in Z})),end='')
if __name__=='__main__':audit()
