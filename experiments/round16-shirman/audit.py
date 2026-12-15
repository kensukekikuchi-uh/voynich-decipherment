"""Ancillary file validation, sensitivity and unit tests; not a new decipherment."""
from pathlib import Path
from itertools import product
from collections import Counter
import json, re, sys
import key, fetch, source

def exhaustive_match(src,tgt,m):
    # A simple independent brute force on fully covered sample words.
    units=key.units(src)
    return any(''.join(t)==tgt for t in product(*(m[g] for g in units)))

def audit(p):
    fetch.run(p)
    doc=(p/'shir.html').read_text()
    e,_=key.load_map(doc)
    audit={}
    words=source.examples(doc)[2][0].split()
    for file in sorted(p.glob('*.txt')):
        if file.name not in fetch.MANIFEST:continue
        for layer in ('H','F','U') if file.name.startswith('LSI') else [None]:
            d=source.parse(file,layer)
            v=[s for k,s in d.items() if k.startswith('f88r.')]
            rows=[source.variants(s) for s in v]
            if rows:
                assert len(rows)==31 or layer=='F'
                possibilities={''.join(z) for z in product(*rows)}
                audit[file.name+(':'+layer if layer else '')]={'loci':len(v),'variants':len(possibilities),
                    'queries_on_all_rows_no_separators':[sum(w in txt for txt in possibilities)
                                                        for w in [*words,''.join(words)]]}
    db=source.parse(p/'ZL3a-n.txt',None)
    assert not any(';Y>' in line for line in (p/'ZL3a-n.txt').read_bytes().decode('latin1').splitlines())
    assert db['f1r.21']=='otol.daiiin'
    assert any('ytoain' in q for q in source.variants(source.parse(p/'LSI_ivtff_0d.txt','U')['f2r.14']))
    for x,y in [*[(u,v) for a,b in source.examples(doc) for u,v in zip(a.split(),b.split())],
                ('daiin','et'),('daiin','etin'),('qok','conoc'),('chey','et'),('ch','et')]:
        if set(key.units(x))<=e.keys():
            assert exhaustive_match(x,y,e)==(key.score(x,y,e)['status']=='path')
    ans=source.probe(doc,db)
    assert [z['joined_at_id'] for z in ans['tables'].values()]==[27,9,0]
    a=ans['tables']['12.2']
    assert (a['same_serial_f2r'],a['same_serial_f2r_anchor'],a['anchor'])==(14,11,11)
    assert [z['continuous'] for z in ans['examples']]==[[],['f1v.5'],[]]
    assert all(x['joined']==['f2r.'+str(x['i'])] for x in ans['observations']['12.2'] if x['anchor'])
    solar=key.check_solar(db)
    assert all(not d['dot'] and not d['comma'] for d in solar.values())
    assert solar['stars']['substring']==[('f68r2.27','shol')]
    target=source.conjunction(doc)['comma_split']['occurrences']
    counts=Counter((r['sec'],r['i']) for r in target)
    assert all(counts[r['sec'],r['i']]==r['et_count'] for r in target)
    cmp={'all':len(source.project(doc)),'daiin_lines':len(counts),'daiin_total':len(target),
         'et_lines':sum(bool(re.search(r'\bet\b',latin.lower())) for *_,latin in source.project(doc))}
    assert key.score('daiin','et',e)['status']=='blocked'
    assert key.score('daiin','etin',e)['status']=='path'
    assert key.score('cthores','stores',e)['status']=='unknown_needed'
    Path('audit.json').write_text(json.dumps({'f88r_continued':audit,'within_tables':cmp},sort_keys=True,indent=2)+'\n')
    print(audit['ZL3a-n.txt'],cmp)
if __name__=='__main__':
    audit(Path(sys.argv[1]))
