"""A small analogue judgment task, conditional on the same native whole word.
The real paper supplies no independent known text for calibration.
"""
from pathlib import Path
import hashlib,sys,json
M=Path(__file__).resolve().parent
sys.path.insert(0,str(M.parent/'round13-hoffmann-loci'))
from check import *
S=dict(zip('1#FHKMma84cfheoks y9'.replace(' ',''),'s i b dw ng w æ m a p l g e t r n d u h'.split(),strict=True))
def sound(v):
    return ''.join(S[t] for t in v)
def packet(inp):
    V=lines(Path(inp)/'IT2a-n.txt')
    def enc(ss):return ''.join(glyphs(x)or '?'for x in ss.replace('|','.').split('.') if x)
    data=[]
    for face,ls in V.items():
        for p in group(ls):
            for i,(loc,_,s)in enumerate(p):
                if 'qokchor'not in words(s):continue
                z='.'.join(clean(x[2])for x in p)
                assert z.count('qokchor')==1
                a,b=z.split('qokchor',1)
                atom=enc(a)[-15:]+'4oh1oy'+enc(b)[:7]
                data.append([loc,atom,sound(atom)])
    assert len(data)==11
    inv={v:k for k,v in S.items()}
    calibrate='inthedalethemen'+'presru'+'thesite'
    atom=''.join(inv[c] for c in calibrate)
    assert atom[15:-7]=='4oh1oy'
    data.append(['calibration',atom,sound(atom)])
    assert all(len(a)==28 and b.count('presru')==1 for _,a,b in data)
    order=lambda x:hashlib.sha256(('ms408-13-f16.1:'+x[1]).encode()).hexdigest()
    return [[chr(65+i)]+t for i,t in enumerate(sorted(data,key=order))]
if __name__=='__main__':
    print(json.dumps(packet(sys.argv[1]),indent=1,ensure_ascii=False))

