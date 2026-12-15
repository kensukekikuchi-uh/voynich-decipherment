"""Publication fingerprint check only. No MS 408 text is read."""
from pathlib import Path
import json,re,string,math,sys,itertools,hashlib
from collections import Counter
a=dict(zip(range(1,9),"AIJQY BRK CGSL DMT EHN UVWX OZ FP".split()))
b={**a,6:"UVW",7:"XZ"}
# Two manual readings from Sedláček print, p.32 (left) and Šubrtová p.54, n.256
families=[("Jindřich V.",1453,1456,1456),("Wok II./Vok II.",1459,1459,1459),("Petr IV.",1462,1462,1462),("Oldřich III.",1471,1471,1471)]
if len(sys.argv)==2:
    import lxml.html,subprocess
    src=Path(sys.argv[1])
    def doc(i):return lxml.html.fromstring((src/f'z{i}.html').read_text()).xpath('//article')[0].xpath('.//p')
    def p(i,j):return ' '.join(doc(i)[j].text_content().split())
    assert [int(re.search('14[0-9][0-9]',p(6,i)).group())for i in range(6,10)] == [v[1]for v in families]
    assert all(word in p(6,i) for i,word in enumerate(['Jindřich V.', 'Wok II.', 'Petr IV.', 'Oldřich III.'],6))
    assert all(x in p(5,10)for x in ('Fqcce','Pisse','81335'))
    assert 'otco otccq' in p(14,202) and 'otco otsca' in p(14,203)
    for (i,j),groups in [((0,5),a),((5,7),b)]:
        cap=''.join(re.findall('[1-8A-Z]',p(i,j)))
        assert all(str(d)+s in cap for d,s in groups.items())
    s=' '.join(subprocess.check_output(['pdftotext','-f','62','-l','62',str(src/'dates.pdf'),'-'],stderr=subprocess.DEVNULL).decode().split())
    assert all(d in s for d in ('25. 6. 1456','18. 7. 1459','17. 1. 1462','17. 1. 1471'))
    for row in Path('sources.sha256').read_text().splitlines():
        h,f=row.split()
        assert hashlib.sha256((src/f).read_bytes()).hexdigest()==h
def test(groups):
    h={c:str(d)for d,letters in groups.items()for c in letters}
    assert len(h)==sum(map(len,groups.values()))
    def code(s):return ''.join(h.get(c,'?')for c in s.upper())
    cases=[]
    for src,tgt in [('Fqcce','Pisse'),('otco otccq','otco otsca')]:
        x,y=code(src.replace(' ','')),code(tgt.replace(' ',''))
        poss='?'not in x+y and x==y
        ways=math.prod(len(groups[int(d)])for d in x)if '?'not in x else None
        if ways:
            # Independent finite Cartesian-product check. No dictionary, no meanings.
            candidates=list(itertools.product(*(groups[int(d)]for d in x)))
            assert ways==len(candidates)and(tuple(tgt.replace(' ','').upper())in candidates)==poss
        cases.append(dict(case=src,admitted_as_group_equivalence=poss,code=x,source_assignment_count=ways))
    return dict(groups=groups,unassigned=sorted(set(string.ascii_uppercase)-set(h)),cases=cases,
                year_outside_single_digit_alphabet=[v[1] for v in families if not set(str(v[1]))<=set(h.values())])
print(json.dumps(dict(rows=families,mismatched=[f[0]for f in families if len(set(f[1:]))>1],
                    sept2025=test(a),oct2025=test(b)),ensure_ascii=False,indent=2))
