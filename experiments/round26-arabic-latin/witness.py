"""Verifies image identity, registered prediction, and modern edition locations.
The recorded blind transcription is input from an independent AI, not OCR.
"""
from check import *
from plates import report
import PIL.Image as Im
def wit():
    ar,at,ah,ap=lines(src('ar')[2],False)
    la,lt,lh,lp=lines(src('la')[2],True)
    # LOCK4, a subset of the larger passage for comparison (not a new expansion).
    pred=(H/'WITNESS.md').read_text().split('literal prediction being checked is ')[1].split(', retaining')[0].replace(' + ',' ')
    assert ar[259:262]==['232vb29','233ra7','233ra31']
    pos=words(norm(at[260:261]))
    i=pos.index('طلى')
    assert ' '.join(pos[i:i+6])==pred
    la3=words(lt[la.index('233ra20')])
    assert [la3[n] for n in [2,4,7]]==['liniatur','succo','oleo']
    # blind reader's six lexical units (reading 10 groups, only #4-9 retained)
    prior='طلى بعصارة عنب الثعلب بدهن ورد'
    ret=[]
    for n,zone in [(118,[75,1240,965,1599]),(119,[380,185,1260,501])]:
        f=D/f'm26ljs355-{n}.jpg'
        ret.append(dict(n=n,url=f'https://archive.org/download/ljs355/page/n{n}.jpg',
                        px=Im.open(f).size,crop_xyxy=zone,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    return dict(source='UPenn, Oversize LJS 355; book III, fann VII; IA n119 row 4',
                edition_ar=ap[260],edition_la='233ra20',ia=ret,
                word_offset_excluding_separators=sum(w!='▧' for w in words(norm(at[:260]))),
                witness=prior,locked=pred,unadjusted_verbal_agreement=prior==pred,
                cautions='AI image-only reader saw no prediction. Dots on taa marbuta and 3rd/4th words unclear; letters provisionally read, not a pixel-exact result. A comparison locus in the Canon only.',
                latin_1507=next(v for v in report() if v['n']==493))
if __name__=='__main__':print(json.dumps(wit(),indent=2,ensure_ascii=False))
