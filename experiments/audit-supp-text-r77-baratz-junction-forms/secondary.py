#!/usr/bin/env python3
"""Post-primary diagnostics prompted by source documentation and the verified scope match."""
import argparse, collections, itertools, zipfile
from hashlib import sha256
from pathlib import Path
from independent import NAMES, BODY, GAPNAME, FOCAL, lines, adj, scan, token_cells, clean, write

ZO={'ZL':('sandhi1/PREREG.md','754b0f265a7af1f1fcd08e3000cddf9293ff51342bcc1278f87419dd23860869'),
    'original':('sandhi1/RESULT.md','214ed657f2cc3b40031427653f56fd4f22d6a7a045a177fbab5d9c4225cfff88'),
    'wdiv1':('wdiv1/RESULT.md','093df6eadac625942bbb8eceb5df3da9aa62f6a503598e6746d791bb37f78c08'),
    'facts2':('facts2/RESULT.md','53f52566933e576b0322b120a82c17f01cdca42cd711f2f12293edc511424fe2')}
ARCH={
    'voynich_rounds_evidence.zip':'c3940605ea85845887b87bb822ceacd07ff6ec43172281d64b7312d72a02404d',
    'voynich_tables.zip':'d23edf42d002ffc7155e755461d6b750e3c637d4b12a9a6e5b99fcbb32b1be14'}
def manifests(p):
    for v,h in ARCH.items():
        q=p/v
        assert sha256(q.read_bytes()).hexdigest()==h,v
        with zipfile.ZipFile(q) as z:
            for n in z.namelist():
                if '/sandhi1/' in n and not n.endswith('/'):
                    yield v,n,sha256(z.read(n)).hexdigest(),z.getinfo(n).file_size,'inventory-only'
            if v.endswith('_evidence.zip'):
                for name,(n,h0) in ZO.items():
                    real='voynich_rounds/'+n
                    d=z.read(real)
                    assert sha256(d).hexdigest()==h0,name
                    yield v,real,h0,len(d),'publication actually read'
                m='voynich_rounds/und1/PREREG.md'
                d=z.read(m)
                assert 'paragraph loci (P*)' in d.decode()
                yield v,m,sha256(d).hexdigest(),len(d),'declared loader ancestry'

def coverage(rows):
    hs=[]
    for version,rr in rows.items():
        for L in ('A','B'):
            a=[x for x in rr if x.lang==L and x.typ.startswith('P')]
            for subset,types in [('strict',BODY),('strict+Pt',BODY|{'Pt'}),('strict+Pb',BODY|{'Pb'}),('P*',BODY|{'Pt','Pb'})]:
                ss=[r for r in a if r.typ in types]
                keep=lambda r,solve: [w for w,*_ in token_cells(scan(r.raw,regularize=solve))]
                # For counting coverage use separate iterators, in case a normalization changes the number of cells.
                cs=[w for r in ss for w in keep(r,False)];ds=[w for r in ss for w in keep(r,True)]
                hs.append((version,L,subset,len({r.page for r in ss}),len(ss),len(cs),len(ds),
                           sum(clean(x) for x in cs),sum(clean(x) for x in ds),
                           sum('<%>' in r.raw for r in ss),sum('<$>' in r.raw for r in ss)))
    return hs

def heads(rows):
    for version,rr in rows.items():
        for scope,types in [('strict',BODY),('P*',BODY|{'Pt','Pb'})]:
            for L in ('A','B'):
                w=[token_cells(scan(x.raw))[0][0] for x in rr if x.lang==L and x.typ in types and x.loc not in '=~'
                   and token_cells(scan(x.raw))]
                yield version,L,scope,len(w),sum(clean(x) for x in w),w.count('aiin'),w.count('daiin')

def projected_turn(rows):
    rv=[]
    for v,rr in rows.items():
        edges,_=adj(rr,BODY)
        rv += [(v, (x.l.page,x.l.n,x.r.n), x.a,x.b) for x in edges if x.l.lang=='B' and x.sep=='turn']
    def graph(rr):
        left,right={},{}
        for i,t in enumerate(rr):
            left[t.page,t.n]=t
            if i:
                p=rr[i-1]
                if (t.page==p.page and t.n==p.n+1 and p.lang==t.lang=='B' and
                    t.typ in BODY and p.typ in BODY and p.para>0 and p.para==t.para and
                    '<%>' not in t.raw and '<$>' not in p.raw):
                    right[t.page,p.n,t.n]=True
        return right
    z,it=graph(rows['ZL']),graph(rows['IT'])
    out=[]
    for v in rows:
        for p,filter_ in [('R77_raw',None),('ZL_marked',z),('IT_marked',it),('ZL_and_IT_marked',z.keys()&it.keys())]:
            pool=[(f,n1,n2,a,b) for u,(f,n1,n2),a,b in rv if u==v and (filter_ is None or (f,n1,n2) in filter_)]
            k1=[x for x in pool if x[3]=='ol' and x[4].startswith('k')]
            k2=[x for x in pool if x[3]=='or' and x[4].startswith('k')]
            s1=[x for x in pool if x[3].endswith('s') and x[4]=='aiin']
            s2=[x for x in pool if x[3].endswith('s') and x[4]=='daiin']
            out.append((v,p,len(pool),len(k1),len(k2),len(s1),len(s2),
                        ';'.join(f'{f}.{n1}>{n2}:{a}|{b}' for f,n1,n2,a,b in k1+k2+s1+s2)))
    return out

def s_edges(rows,allowPb,regular,draw):
    out={}
    for q in rows:
        if q.lang!='B' or q.typ not in (BODY|{'Pt'}|({'Pb'} if allowPb else set())):continue
        cells=token_cells(scan(q.raw,regularize=regular))
        for i,((a,_,t),(b,_,_)) in enumerate(zip(cells,cells[1:]),1):
            if t not in ('.',',') and not (draw and t=='^'):continue
            if clean(a) and a.endswith('s') and b in ('aiin','daiin'):
                out[q.page,q.n,i]=(q.typ,GAPNAME[t],a,b)
    return out

def recovery_trace(rows):
    scope={}
    for pb,norm,draw in itertools.product((0,1),repeat=3):
        scope[pb,norm,draw]=s_edges(rows,pb,norm,draw)
    orig,cf=scope[0,0,0],scope[1,1,1]
    cc=[]
    for pos in sorted(orig.keys() | cf.keys()):
        x,y=orig.get(pos),cf.get(pos)
        if x==y:continue
        type_,mark,aa,bb=(y or x)
        details=[]
        if y and not x:
            if type_=='Pb':details.append('include_Pb')
            if pos not in scope[1,0,1]:details.append('resolve_brackets_or_ligature')
            if mark=='drawing': details.append('allow_drawing_gap')
        elif x and not y: details.append('lost_after_normalization')
        else: details.append('format_or_shapes_normalized_at_existing_edge')
        cc.append((*pos,type_,mark,aa,bb,int(x is not None),int(y is not None),';'.join(details)))
    return cc

def main():
    p=argparse.ArgumentParser()
    p.add_argument('repo',type=Path);p.add_argument('source_archives',type=Path);p.add_argument('out',type=Path)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    rr={v:lines(args.repo/n,h) for v,(n,h) in NAMES.items()}
    write(args.out/'archive-audit.tsv','archive path sha256 bytes status',manifests(args.source_archives))
    write(args.out/'locus-coverage.tsv','version L kept data_pages loci groups groups_resolved basic_known basic_known_resolved paragraph_starts paragraph_ends',coverage(rr))
    write(args.out/'head-counts.tsv','version L scope candidates clean_heads aiin daiin',heads(rr))
    write(args.out/'paragraph-projection.tsv','version rule n ol_k or_k s_aiin s_daiin exceptions',projected_turn(rr))
    write(args.out/'exact-count-change.tsv','page locus pair_index kind boundary left right strict_in expanded_in change',recovery_trace(rr['ZL']))

if __name__=='__main__':
    main()
