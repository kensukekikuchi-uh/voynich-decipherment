"""Synthetic positive and negative controls with actual normalized ReF document words.
All training sources are disjoint from the evaluation ones. No new plaintext in the report.
"""
from codec import *
def corpus():
    sys.path.insert(0,str(ROOT/'round2-abbreviation'))
    assert sha((ROOT/'round2-abbreviation'/'prepare.py').read_bytes())=='906dfc24286f9e35470d18acc1a195492d2c227a3bd8b056bbc0c7e11053d674'
    from prepare import germ_word,pages,ET
    names={'O':'F120','M':'F292','T':'F167'}
    dig={'F120':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
         'F167':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563',
         'F292':'0210231ec110bc66593f0817fadf746c8925075c413036ca6eca249b4c0d1b49'}
    texts={}
    for section,k in names.items():
        p=Path(os.environ['VM_EDITION'])/(k+'.xml');assert sha(p.read_bytes())==dig[k]
        root=ET.parse(p);tm=pages(root);seq=[]
        for e in root.iter('token'):
            a,b=tm[e.get('id')]
            if k=='F120'and {a[0],b[0]}&{'055','056'}:continue
            for w in e.findall('tok_anno'):
                if k=='F120'and w.get('utf').lower()in('o','c\u0301'):continue
                raw=germ_word(w)
                if raw:seq.append(raw[1])
        texts[section]=seq
    return texts
REN=str.maketrans('doey','odye')
def frames(lines):
    ref=corpus();it={k:iter(v)for k,v in ref.items()}
    # Retain the exact mask of transcriptional uncertainty and figure interruptions.
    out=[]
    for row in lines:
        src=[next(it[row.block])for _ in row.words]
        tokens=[w.translate(REN)if original else ''for w,original in zip(src,row.words)]
        assert all((not x)or x.translate(REN)==w for x,w in zip(tokens,src))
        out.append(replace(row,words=tuple(tokens)))
    return out
def plant(lines,seed,rule):
    rng=random.Random(seed);enc=[];expected=[];checks=Counter()
    for l in lines:
        row=[]
        for i,w in enumerate(l.words):
            if not(i and w and l.words[i-1]and l.marks[i-1]=='.'):
                row.append(w);continue
            a=row[-1][-1];assert a==l.words[i-1][-1]
            bit=None
            if w.startswith('o'):
                # d/e in the original script are renamed o/y: a fixed involution.
                q=.75 if a=='y'else .25
                if rule=='first':
                    q=(.9 if a=='y'else .7)if w[1:2]=='y'else(.45 if a=='y'else .08)
                if rule=='second':
                    q=(.9 if a=='y'else .7)if w[2:3]=='r'else(.45 if a=='y'else .08)
                bit=int(rng.random()<q)
                expected.append((l.page,l.no,i+1,w,bit))
            code=encode(w,bit)
            assert decode(code)==(w,bit) and w[-1]==code[-1]
            assert decode(code)[0].translate(REN)==w.translate(REN)
            checks[l.block]+=1;row.append(code)
        enc.append(replace(l,words=tuple(row)))
    obs,info=entries(enc)
    assert expected==[(r.page,r.no,r.j,r.base,r.bit)for r in obs]
    return obs,info,dict(checks)
if __name__=='__main__':
    base=frames(read('ZL'));a,b,c=plant(base,799283,'context')
    print('eligible',{k:v['eligible']for k,v in b.items()},'reconstructed',c)
