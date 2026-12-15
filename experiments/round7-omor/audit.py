"""Run python -B audit.py folder-containing-transcriptions to verify editorial matches/counts."""
from predict import *
import csv
import zipfile,io
from collections import Counter
from pathlib import Path
import json,sys
rf='RF1b-er.txt'
def editions(data):
    keys=list(files)+[rf]
    files[rf]='eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'
    return {f:read(data,f) for f in keys}
CASES=[('32','f77r.5','dchdy','two labels on opposite sides of a painted pipe'),
       ('36','f23v.1','ol','published as 19 left; illustration matches f23v'),
       ('45','fRos.45','dy','rotated 180 degrees on display; no transcription stop between'),
       ('M5','f53r.5','cfhy','paragraph text'),
       ('M9','f53r.9','chol','paragraph text')]
sides={'f2v':(3,8),'f3r':(4,20),'f3v':(5,14),'f4r':(6,13),'f6r':(10,14)}
def audit(data):
    txt=editions(data);D={}
    for f,lines in txt.items():
        raw={};nslots=Counter()
        for case,locus,suf,msg in CASES:
            if locus not in lines:
                assert f=='IT2a-n.txt' and locus=='fRos.45'
                nslots.update(['unavailable']);continue
            line=lines[locus][1];unit=count(line,'otol')
            assert all(count(line,k)==(0,0) for k in ['okol','otor'])
            pair=count(line,'otol',suf);separate=(locus=='f77r.5' and line=='otol' and lines['f77r.6'][1]==suf)
            assert unit==(int(locus!='fRos.45'),1)
            assert sum(pair)==2 if locus in ('f23v.1','f53r.5','f53r.9') else (sum(pair)==1 and locus=='fRos.45') or separate
            raw[case]=dict(locus=locus,next=suf,word_exact=unit[0],word_raw=unit[1],phrase_exact=pair[0],
                          phrase_raw=pair[1],two_labels=separate,comment=msg)
            nslots.update(['available'])
        if f!=rf:
            hold={l:s for l,(_,s) in lines.items() if l.split('.')[0] in sides}
            assert Counter(l.split('.')[0] for l in hold)==Counter({s:n for s,(k,n) in sides.items()})
            assert all(not count(s,k)[0] for s in hold.values() for k in keys)
            positives={k:[l for l,s in hold.items() if count(s,k)[1]] for k in keys}
            assert positives=={'otol':['f3r.18','f6r.2'],'okol':['f3r.5','f3r.16','f3r.20'],'otor':[]}
            D[f]=dict(available=nslots,advertised=raw,body_lines=len(hold),embedded_only=positives)
        else:D[f]=dict(available=nslots,advertised=raw,check_f3r16_qokal='.qokal.' in lines['f3r.16'][1])
    # CSV contains human coding only, not a transcript or a machine-derived gloss source.
    annotations=list(csv.DictReader(Path('author.tsv').read_text().splitlines(),delimiter='\t'))
    assert Counter((x['locus'].split('.')[0],x['paper']) for x in annotations)==Counter({(s,str(n)):m for s,(n,m) in sides.items()})
    assert Counter(x['locus'] for x in annotations)==Counter({l:1 for l in hold})
    assert all(x['exact_omor']=='0' for x in annotations)
    assert [x['locus'] for x in annotations if x['expanded_context']=='internal_morph']==['f3r.18','f6r.2']
    Path('audit.json').write_text(json.dumps(D,indent=2)+'\n')
if __name__=='__main__':audit(sys.argv[1])
