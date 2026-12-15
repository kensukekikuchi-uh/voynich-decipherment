"""Independent direct string checks; published claims are not additional corpus rows."""
from pathlib import Path
import json,re,sys,hashlib
from collections import Counter
from fetch import fetch
root=Path(sys.argv[1]);fetch(root)
r=json.loads(Path('results.json').read_text())
q={k:t.split() for k,t in re.findall(r'^(f[0-9a-z]+): (.+)$',Path('PLAN.md').read_text(),re.M)}
q['f77v']=q['f77v'][::2][:4]
target=q['f25v']
q['f70v2']=q['f67r1']
out={}
for code,res in r.items():
    x={}
    vv={}
    raw=(root/(code+'-n.txt')).read_text('latin1')
    assert raw.startswith('#=IVTFF')
    for line in raw.splitlines():
        if not line.startswith('<f'):continue
        i,txt=line.split('>',1)
        if '.' not in i:continue
        locus,typ=i[1:].split(',')
        face=locus.split('.')[0]
        # First strict check uses literal unparsed tags as impossibility barriers,
        # only stripping initial and final bracket codes, then split dot fields.
        v=txt.strip().replace('<%>','').replace('<$>','').replace('<->','.')
        vv[locus]=[v,typ[1:],face]
    assert len(vv)==res['n_rows']
    p=r'(?=(?:^|\.)'+re.escape('.'.join(target[:2]))+r'(?:\.|$))'
    starts=Counter()
    for name,(v,t,pg) in vv.items():
        starts[name]+=len(re.findall(p,v))
    occ=res['all']['strict']['occurrences']
    assert Counter({k:n for k,n in starts.items() if n})==Counter(e[0] for e in occ)
    a={'windows':len(occ),'lines':len({e[0] for e in occ}),'n_faces':len({e[0].split('.')[0] for e in occ})}
    for key in ['full','quartet']:
        assert not any(res['all'][key].values())
    for pg in q:
        if pg=='f77v':
            for w in q['f77v']:
                assert not res['f77v_Lt'][w]['possible_anywhere']
                assert not res['f77v_L'][w]['possible_anywhere']
            continue
        assert not res[pg]['joined']['possible_any']
        assert not res[pg]['strict']['exact']
    assert not any(res['f25v']['strict']['components'].values())
    if code=='VT0e':
        # Entire edition has only standard lowercase letters after literal tag removal.
        chars='|'.join(re.sub(r'<[^>]*>|\.','',txt) for txt,t,pg in vv.values())
        assert re.fullmatch('[a-z|]+',chars)
        # Even ignoring *all* boundary types, no 4-gram or 7-gram.
        joined=chars.replace('|','')
        assert ''.join(target[:4]) not in joined and ''.join(target) not in joined
        a['no_space_cross_volume_quartet_count']=joined.count(''.join(target[:4]))
        a['flattened_chars']=len(joined)
        # any lowercase-field dot split in this no-ambiguity edition
        for pg in ('f25v','f58r','f67r1','f70v2'):
            s=''.join(re.sub(r'<[^>]*>|\.','',txt) for txt,t,face in vv.values() if pg==face)
            assert ''.join(q[pg]) not in s*2
        labels=[txt for txt,t,pg in vv.values() if pg=='f77v' and t=='Lt']
        assert len(labels)==6
        assert not any(w in label.replace('.','') for label in labels for w in q['f77v'])
    if code=='IT2a':
        # Factual comparison, separate from the preregistered manuscript checks.
        # Lines identified visually in the later report; compute only primary IVTFF fingerprints.
        fingerprint={}
        for loc,n in [('f25v.'+str(i+1),22523+14*i) for i in range(7)]+[('f77v.'+str(k),46221+14*i) for i,k in enumerate([1,3,5,43,44,2,4]) if k!=43]:
            one=next(x for x in raw.splitlines() if x.startswith('<'+loc+','))
            filled=re.sub('<[^>]+>','',one).strip()
            fingerprint[loc]=dict(reference_line=n,ivtt_tag_stripped_sha256=hashlib.sha256(filled.encode()).hexdigest())
        assert len(fingerprint)==13
        a['manual_crosscheck']=fingerprint
    out[code]=a
names=[{e[0] for e in a['all']['strict']['occurrences']} for a in r.values()]
out['shared_lines']=sorted(set.intersection(*names))
out['union_lines']=sorted(set.union(*names))
Path('checks.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
for k in r:print(k,{a:b for a,b in out[k].items() if a!='manual_crosscheck'})
print('shared',len(out['shared_lines']),'union',len(out['union_lines']))
