"""Fit the published worked puzzle, not a mapping from MS 408 to Turkish.
Individual EVA indexing of examples from Hauger 2022 page 2, header/colour into column.
I=initial, M=medial, F=final, X=outer, W=outer numeral; gray carriers dropped as indicated.
"""
from pathlib import Path
import sys,hashlib,json,re
from collections import Counter
PIN={'disk-cont.pdf':'654448cfc36cee6c0bd881b7f6b155c252678270926a4a0d6660700dc7217c4b',
'f66r.jpg':'47d6a239bb7dbdc8d5e1a2238f2e10cf533d8abb409338017761bd3aed0a7554',
'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'VT0e-n.txt':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',
'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'}
def check(root):
    for k,d in PIN.items():assert hashlib.sha256((root/k).read_bytes()).hexdigest()==d,k
# Table written in Latin demonstration alphabet. Underscore = encoded space.
glyphs={'I':'o y r s ch che sh she ol k t ckh cth ar al l d',
        'F':'daiin ar ain al air aiin ol or dain o d l s r dair os dy',
        'M':'o ee k ch t d che cth ckh ol te sh al she ar ke s',
        'X':'ts ksh tee te tain taiin tal kch tar ty tche kol to kos tor tair tsh'}
# M11 and M16 differ by a left loop. Both project identically.
letters={'I':list('_AEİRNLKDIOMUTSBY'),
         'F':list('UTSBY_AEİR NOKDILM'.replace(' ','')),
         'M':list('DIOMUTSBY_AEİRNLK'),
         'X':list('ÛQÜVŞGZÇHCĞPÖFJÂÎ'),'W':'% # 1 2 3 4 5 6 7 8 9 0 00 000 - + $'.split()}
# Column numbers 1 based, each item in the same order as each blank; colour scraped independently.
SAMPLE=[
'I2 M14 F2 F15 X10 I7 M12 W3 I2 M16 F16 F6 X9 I13 M4 I2 F11 F6',
'I16 M12 M2 I6 X6 I15 F6 F7 I5 M12 F6 I16 M3 F10 I6 F6 X14 I5 M12 F8 I1',
'I2 F11 I9 M10 F8 X2 I13 F7 I7 F6 I10 F11 M10',
'I9 M2 X6 I6 F9 I14 F5 M10 F7 I6 M1 F6 I5 F15 X6 X9 I14 F3']
def dashes(pdf):
    import fitz, numpy as np
    d=fitz.open(pdf)
    pix=d[1].get_pixmap(matrix=fitz.Matrix(4,4),alpha=False)
    a=np.frombuffer(pix.samples,dtype='uint8').reshape(pix.height,pix.width,3).astype('int16')
    palette={'I':[(255,197,0),(255,192,0)],'F':[(0,255,0)],'M':[(0,0,174)],'X':[(221,111,0)],'W':[(192,0,0)]}
    out=[]
    for v in [430,486,534,583]:
        band=a[(v-2)*4:(v+2)*4,80*4:536*4]
        groups=[]
        for key,p in palette.items():
            on=np.logical_or.reduce([(np.abs(band-rgb).max(axis=-1)<4).sum(axis=0)>=2 for rgb in p])
            edge=np.flatnonzero(np.diff(np.r_[0,on,0]))
            groups.extend((int(lo),key) for lo,hi in zip(edge[::2],edge[1::2]) if 29<=hi-lo<=62)
        out.append(''.join(t[1] for t in sorted(groups)))
    return out
def project(st):
    # Two conservative classes, in order. Ignore all punctuation and low arcs.
    return ''.join('A' if i in 'dkt' else 'B' for i in st if i in 'dktlrnh')
def count(st):
    x=project(st)
    return len(x)-x.count('AB')
def fit(root):
    check(root)
    assert all(len(x)==17 for x in letters.values())
    g={k:z.split() for k,z in glyphs.items()};g['W']=g['X']
    assert all(len(x)==17 for x in g.values())
    assert all(project(item) in ['','A','B','AB'] for x in g.values() for item in x)
    col=dashes(root/'disk-cont.pdf')
    # As marked in grey boxes: from outer to medial.
    highlights=['ts','o','daiin','o']
    assert [g[c][0] for c in 'XIFM']==highlights
    puzzle=[]
    for n,row in enumerate(SAMPLE):
        ix=[(t[0],int(t[1:])-1) for t in row.split()]
        colors=''.join(k for k,i in ix)
        assert colors==col[n],(colors,col[n])
        stems=[g[k][i] for k,i in ix]
        letters_out=''.join(letters[k][i] for k,i in ix)
        puzzle.append(dict(n=len(ix),blank_colors=col[n],letters=letters_out,
                           protected_projection=project(''.join(stems)),lower=count(''.join(stems))))
    solved=''.join(t['letters'] for t in puzzle)
    # UDHR art. 1, punctuation and heading layout not modelled. Dotted I retained until here.
    expected='ARTICLE1ALL_HUMAN_BEINGS_ARE_BORN_FREE_AND_EQUAL_IN_DIGNITY_AND_RIGHTS'
    assert solved.replace('İ','I')==expected,(solved,expected)
    assert all(x['n']>=x['lower'] for x in puzzle)
    # P. 3 explicitly mentions an end-position f and a start-position f.
    nats={}
    for fn in PIN:
        if not fn.endswith('.txt'):continue
        q=(root/fn).read_text('latin1')
        z={int(i):w for i,w in re.findall(r'^<f66r\.(7|8),.L0>\s*(.+)$',q,re.M)}
        assert z[7].strip()=='salf' and z[8].strip()=='fary',z
        nats[fn]=['nonreset-final-f (allowed reset in stress test)','reset-initial-f']
    out=dict(puzzle=puzzle,boxed_setting_columns=[1,1,1,1],columns_checked=sum(len(x) for x in g.values()),puzzle_n=len(solved),
             exact_vs_ascii=solved==expected,dotted_I_at=[i+1 for i,c in enumerate(solved) if c=='İ'],
             ascii_comparison=solved.replace('İ','I')==expected,p3_examples=nats)
    print(out)
    Path('calibration.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':fit(Path(sys.argv[1]))
