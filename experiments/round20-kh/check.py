"""Independent arithmetic and conservative reader-disagreement checks; not a refit."""
from khdata import *
import json
from collections import Counter
from PIL import Image
def verify(root):
    get(root)
    t=json.load(open('transfer.json'))
    a=article(root)
    d=chart.copy()
    for g in ['s','r','in','m']:d[g]='?'
    controls={}
    # Check the same-place lexical anchor as printed: #8 rather than #7 in the author list.
    assert a['f78r'][27][7]=='ezezkoz'
    assert a['f78r'][4][2:4]==['debrki']*2 and a['f78r'][4][5:7]==['dobrki']*2
    # Check source pages for the value attached to that anchor.
    doc=fitz.open(root/'o2.pdf')
    assert 'with refusal, negatively' in txt(doc,10)
    assert 'without strength, weak' in txt(doc,30)
    for code in codes:
        s=rows(root,'f78r',code)
        assert all(split(s[4][1])[k]=='qokedy' for k in [2,3,5,6])
        assert s[27][0]==30 and split(s[27][1])[6]=='ololdal'
        v=rows(root,'f58r',code)
        obs=split(v[17][1])
        assert obs[3]=='cholaiin' and a['f58r'][17][3:5]==['aez','om']
        assert ''.join(decode(w,chart) for w in obs)==''.join(a['f58r'][17])
        for section,face,limits in [('training','f78r',(0,10)),('later','f78r',(10,41)),('transfer','f58r',(0,41))]:
            n,m=limits; x=rows(root,face,code)[n:m]; y=a[face][n:m]
            c=Counter()
            for (_,raw),line in zip(x,y):
                w=split(raw)
                for i,answer in enumerate(line):
                    observed=w[i] if i<len(w) else '?'
                    pred=decode(observed,chart)
                    safe=decode(observed,d)
                    c['targets']+=1
                    if '?' not in safe:
                        c['literal_available_without_r_s_in_m']+=1
                        c['literal_correct_without_r_s_in_m']+=int(safe==answer)
                    if '?' not in pred and pred==answer:
                        c['literal']+=1
                        if 'm' in observed:c['literal_including_m']+=1
            assert c['literal']==t['rows'][section][code]['literal:v2']['at_index']
            assert c['targets']==t['rows'][section][code]['literal:v2']['words']
            controls.setdefault(code,{})[section]=dict(c)
    print(controls['IT2a'],controls['ZL3b']['transfer'])
    extra=json.load(open('anchor.json'))
    assert len(extra['inverses'])==19
    for src in ['E','L','KH_f58r','KH_f78r']+[c+'_'+s for c in codes for s in ('f78r','f58r','otherP0')]:
        p=extra['primary'][src]
        assert p['exact']==sum(map(len,p['per_form'].values()))
        assert p['exact']==(82 if src=='E' else 70 if src=='L' else 0)
        assert p['n_substrings']==sum(map(len,p['unspaced_substrings'].values()))
    # 1545 facsimile: classed as a manual check, not used to choose which continuations to retain.
    path=root/'e.pdf'
    if not path.exists() and '--facsimile' in sys.argv:
        b=subprocess.check_output(['curl','-fsSL','--max-time','180','--retry','2',
                                  'https://www.euskaltzaindia.eus/dok/iker_jagon_tegiak/76749.pdf'])
        assert hashlib.sha256(b).hexdigest()=='39fcb29125c0445c421816a6f6678033f450d137649426bb01482d8fbd88140c'
        path.write_bytes(b)
    if path.exists():
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='39fcb29125c0445c421816a6f6678033f450d137649426bb01482d8fbd88140c'
        assert len(fitz.open(path))==481
        print('Optional facsimile verified: inspect p.64 (first line of the second stanza).')
    assert Image.open(root/'f78r.jpg').size==(2793,3761)
    assert Image.open(root/'f58r.jpg').size==(2793,3749)
    Path('checks.json').write_text(json.dumps(controls,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
if __name__=='__main__':verify(Path(sys.argv[1]))
