"""Read back five measured spaces and the two linked empirical examples."""
from core import *
from punctuation import ET,E,GER,ck
def checkphoto():
    raw=gzip.decompress((R/'round3-physical-edges'/'slots.json.gz').read_bytes())
    assert digest(raw)=='2d7b9f35b7c5e82ae1066b9c9ffa70dbd49fe747df498599b4cc68a14dc2aa7b'
    rows={(z[4],z[5]):z for z in json.loads(raw)['slots']if z[7]=='wide'and z[3]=='f104v'}
    srcs=(R/'ZL3b-n.txt',R/'structure'/'IT2a-n.txt',R/'structure'/'RF1b-e.txt',R/'structure'/'VT0e-n.txt')
    lock(srcs[-1],'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426')
    out={}
    for n,lo,hi,box,sha in [(11,7,8,'1550,735,702,165','4654865fdd2eb94d18d724020e5b9606e4e2a86a3d70573eddfa0e4bc472252d'),
                            (20,8,8,'1500,1382,702,165','0cbd81441e5c47bea911ef29d487873dadf62296c54329c397b6b570611fcf56')]:
        lock(D/f'f104v{n}.jpg',sha)
        names=[]
        for p in srcs:
            row,=[s for s in p.read_text('latin1').splitlines()if s.startswith(f'<f104v.{n},+P0>')]
            t=re.sub(r'<[^>]*>','',row).strip().split('.')
            assert t[lo-1:hi]==['qokol']*(hi-lo+1)and t[lo-2]!='qokol'and t[hi]!='qokol'
            names.append(p.name)
        gaps=[]
        for k in range(lo-1,hi+1):
            a=rows[n,k];assert a[14]==a[15]==1
            h,d,g,q,r,i,j,l,x,y=a[-1];assert d>=.7 and min(g,q,r)>=.75 and i==j==l==0
            gaps.append(dict(after1=k,h=h,px=round(g*h),min_px=round(min(g,q,r)*h),max_px=round(max(g,q,r)*h)))
        out[str(n)]=dict(page='f104v',word='qokol',location=[lo,hi],sources=names,gaps=gaps,
                 public_image='https://collections.library.yale.edu/iiif/2/1006257/'+box+'/full/0/default.jpg',sha256=sha)
    return out
def observed():
    rep=json.loads(gzip.decompress((D/'mark_sites.json.gz').read_bytes()))
    terms={};hist={}
    for n in GER:
        doc=ET.parse(ck(E/(n+'.xml'),GER[n]))
        targets={w.get('id'):w for w in doc.iter('tok_anno')}
        z=Counter()
        for a in rep[n]:
            if a['kind']!='no_mark'or not a['exact']:continue
            left,right=[targets[a[k].split('@')[0]]for k in('left','right')]
            z['pairs']+=1
            for attr in('lemma','pos'):
                vals=[w.find(attr)for w in(left,right)]
                vals=[v.get('tag')for v in vals if v is not None]
                if len(vals)==2:
                    z['both_'+attr]+=1
                    z['different_'+attr]+=int(vals[0]!=vals[1])
        hist[n]=dict(z)
        if n=='F001':
            u,v,w=[targets[f't{i}_m1']for i in (1452,1453,1454)]
            assert u.get('utf')==v.get('utf')=='daz'and w.get('utf')=='hírn'
            expected=[('dasz','KOUS'),('der','DDART')]
            assert [(k.find('lemma').get('tag'),k.find('pos').get('tag'))for k in (u,v)]==expected
            assert doc.find("layoutinfo/line[@id='l286']").get('name')=='40'
            terms[n]=dict(loc='10va.40',line_id='l286',tok_anno=['t1452_m1','t1453_m1'],tags=expected)
        if n=='F120':
            ids=[f't{i}'for i in(1381,1382,1383)]
            ww=[u for u in doc.iter('token')if u.get('id')in ids]
            assert len(ww)==3 and all(w.find('tok_dipl').get('utf')=='o/'for w in ww)
            terms[n]=dict(loc='56r',line_id='l232',tokens=ids,marks='o/'*3)
    return dict(anchors=terms,raw_exact_no_mark=hist)
def historical():
    # A BSB image anchor and a post-test didactic example. Neither modifies the duration fit.
    sha='d4828f89257527c9cfa05ede36e2a84861af1b7ff6c4751d4c4dceae248e285d'
    lock(D/'cgm38-10va40.jpg',sha)
    bsb=dict(manifest='https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00043227/manifest',
        image='https://api.digitale-sammlungen.de/iiif/image/v2/bsb00043227_00026/385,2260,734,177/full/0/default.jpg',
        sha256=sha,attribution='München, Bayerische Staatsbibliothek, Cgm 38, f. 10va, line 40, Public Domain Mark 1.0')
    from simulation import canonical
    # The text is normalized, not a claim about the Chant's note spacing.
    words=('sanctus',)*3
    # Page f52r here is a dummy for the Line interface's internal line-mask function;
    # actual catalogue reference fol. 052, no face required for the computation.
    template=Line('f52r',1,'Other','?',words,('.','.'))
    short,d,_=scan(template);assert d==(3,)and short.words==('sanctus',)
    seq,alias,expected,n=canonical([template],iter(words))
    assert n==2 and len(set(seq[0].words))==2 and seq[0].words[0]==seq[0].words[-1]
    raw=inflate(seq[0],[2,1,2]);q,d2,_=scan(raw)
    assert d2==(2,1,2)and tuple(alias[a]for a in q.words)==words
    return dict(F001=bsb,documented_liturgical_contrast=dict(
        source='https://cantusdatabase.org/chant/321408/',locator='PL-Kkar Ms. 4, folio 052, seq. 2',
        normalized_initial_tokens=words,naive_length_without_d=len(short.words),
        demonstration_only='Both A and B encode same word. Duration A=2 and B=1. Not readings of Voynich.',
        base='ABA',expanded='AABAA',recovered=[alias[a]for a in q.words]))
if __name__=='__main__':
    d=dict(voynich=checkphoto(),editions=observed(),followup=historical())
    write('images.json',d)
    print(d['editions'])

