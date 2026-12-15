from rank39 import *
import subprocess
VM=Path(os.environ.get('VM_LATIN',BASE))
BOUND={'GC2a':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
       'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
def ivt(edition):
    b=(VM/(edition+'-n.txt')).read_bytes()
    assert digest(b)==BOUND[edition]
    d={}
    for raw in b.decode('latin1').splitlines():
        m=re.match(r'^<f(\d+[rv]\d*\.\d+),.P0>\s+(.+)$',raw)
        if not m:continue
        loc,s=m.groups()
        # Hypothesis is checked at exact coordinates; do not convert alternatives to letters.
        s=s.replace('<->','.')
        s=re.sub(r'<[^<>]*>','',s)
        assert loc not in d
        d[loc]=s
    return d
def forms():
    data={ed:ivt(ed) for ed in BOUND}
    hunks=json.loads((H/'rank.json').read_text())['variants']['original']['imtis']['split']['instances']
    spans={}
    for loc,w,i in hunks:
        if int(re.match('[0-9]+',loc)[0])>57:continue
        obj={'locator':loc,'printed':loc in PLACES,'file_row':i,'v101_index':w}
        for ed,eddata in data.items():
            matched=eddata.get(loc,'')
            word='ok1oe' if ed=='GC2a' else 'otchol'
            hits=lambda line:[j for j,token in enumerate(re.split('[.,]',line),1) if token==word]
            obj[ed]=dict(indices=hits(matched),at_original=w in hits(matched), 
             line_sha=digest(matched.encode()),original_line_available=bool(matched))
        spans[loc]=obj
    for l,w in PLACES.items():
        assert all(spans[l][ed]['at_original'] for ed in BOUND)
    collisions={lab:[l for l,v in spans.items() if not v[lab]['at_original']] for lab in BOUND}
    return dict(diag=collisions,subjects=spans)
def letters():
    p=BASE/'a39_href.pdf'
    assert digest(p.read_bytes())=='b7306f6822a13342de47472a5928ea89cf22a5c82fed9d59b8e541927b8a6608'
    buf=subprocess.check_output(['pdftotext','-layout','-f','44','-l','45',str(p),'-']).decode()
    facts=re.findall(r'(?m)^\s*\S+\s+\d+\.\d+%\s+([a-z])\s+(\d+\.\d+)%',buf)
    for g,(l,r) in PROVENANCE.items():assert facts[r-1][0]==l
    assert facts[7][0]=='n' and facts[9][1]=='5.38' and len(facts)>=20
    return {l:dict(rank=k,percent=float(facts[k-1][1])) for l,k in list(PROVENANCE.values())+[('n',8)]}
def extra():
    l,r=stream()
    q,s=ranks(''.join(x for loc,x in r))
    assert interval(q,'h')==(8,8)
    d={'Latin_selected':letters(),'UVMCross':forms(),
       'non_ASCII_count':sum(v for k,v in q.items() if ord(k)>127),
       'non_ASCII_types':sum(ord(k)>127 for k in q),
       'posthoc_perseus_form':'ohko1oe','inmitis':query(r,'ohko1oe')}
    return d
if __name__=='__main__':print(json.dumps(extra(),indent=1))
