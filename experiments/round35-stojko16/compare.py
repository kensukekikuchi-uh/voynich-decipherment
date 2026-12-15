"""Retrieve the quoted page and test fixed recurring sign sequences, never interpret them as plaintext."""
import os,sys
from pathlib import Path
HERE=Path('.').resolve()
OLD=Path(os.environ.get('ST34',HERE.parent/'round34-stojko')).resolve()
sys.path.insert(0,str(OLD))
from check import *
from consonants import read
def provenance():
    for l in Path('LOCK').read_text().splitlines():
        h,f=l.split()
        p=DATA/Path(f).name if 'lstrong' in f else OLD/Path(f).name if 'round34-' in f else Path(f)
        assert sha(p)==h,f
    for l in (OLD/'SHA256SUMS').read_text().splitlines():
        h,n=l.split()
        assert sha(OLD/n)==h,n
    # check the earlier data hashes; avoid writing into prior directory
    for l in (OLD/'LOCK').read_text().splitlines():
        h,n=l.split(); q=DATA/Path(n).name if n.startswith('../')else R/n if n in sources else OLD/n
        assert sha(q)==h,n
def book(fn):
    dom=lxml.html.fromstring((DATA/fn).read_bytes())
    seq=[s for s in dom.xpath('//text()') if re.match(r'^\s*[1-9][0-9]?\.',s)]
    assert [int(s.strip().split('.')[0])for s in seq]==list(range(1,len(seq)+1))
    return [' '.join(s.split('.',1)[1].split())for s in seq]
def loc(seq,needle):
    return [i+1 for i,t in enumerate(seq)if needle.lower()in t.lower()]
def target():
    q=book('zcrit.html');e=book('v-translated-2.html')
    assert len(q)==7 and len(e)==12
    assert loc(q,'Суст')==[5] and loc(q,'Око Боже')==[3]
    assert loc(e,'Sust')==[5,8] and loc(e,'Eye of God')==[3,8,11]
    assert e[7].index('Sust')<e[7].index('Eye of God')
    return [cy(s)for s in q]
def pages(f,loose=False):
    ret=collections.defaultdict(list)
    for line in (R/f).read_text('latin1').splitlines():
        m=re.match(r'^<(f\d+[rv]\d*)\.([^>,]+),.P0>\s*(.*)',line)
        if m:
            p,ix,b=m.groups()
            b=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',b)
            b=re.sub(r'<[^>]*>|@\d+;','',b) if loose else re.sub(r'<[^>]*>|@\d+;','|',b)
            b=re.sub(r'[^a-z]',''if loose else '|',b)
            ret[p].append((ix,b))
    return dict(ret)
def box(b):
    return [b.count('yt'),b.count('daii'),int(bool(re.search('yt.*daii',b)))]
def rowtest(B,sim=None):
    # marker A at rows 5,8; B in 3,8,11. Both row 8, order A before B
    def hits(aonly,both,b1,b2):
        A,Both,P,Q=[B[i]for i in (aonly,both,b1,b2)]
        flags=list(map(bool,[P[1],A[0],Both[0],Both[1],Q[1]]))
        return sum(flags),bool(Both[2]),flags
    good=(4,7,2,10) if sim is None else sim
    if len(B)<12:return {'eligible':False,'rows':len(B),'known_hits_before_cutoff':[int(B[i][j]>0) if i<len(B)else None for i,j in [(2,1),(4,0),(7,0),(7,1),(10,1)]]}
    n,order,flags=hits(*good)
    return {'eligible':True,'rows':len(B),'hits':flags,'n':n,'order':order,'pass':n==5 and order,'counts':B[:12]}
def exact(B):
    if len(B)<12:return None
    hist=collections.Counter()
    N=range(12)
    for a,ab in itertools.permutations(N,2):
        for b,c in itertools.combinations([ix for ix in N if ix not in (a,ab)],2):
            n=rowtest(B,(a,ab,b,c))
            hist[(n['n'],n['order'])]+=1
    assert sum(hist.values())==5940
    return {'permutations':5940,'all_and_order':hist[(5,True)],'breakdown':{str(k):v for k,v in sorted(hist.items())}}
def markers(f,loose):
    page=pages(f,loose);B={p:[box(q) for _,q in rr]for p,rr in page.items()}
    c=B['f5v'];assert len(c)==6
    plant=rowtest(c+c,(2,0,3,4));assert plant['pass']
    out={'f5v_presence_and_counts':c,'plant':plant,'other_passes':[],'eligible':0}
    for p,T in B.items():
        scored=rowtest(T)
        if scored['eligible']:
            out['eligible']+=1
            if scored['pass'] and p not in ('f15v','f16v'):out['other_passes'].append(p)
        if p in ('f15v','f16v'):
            out[p]=dict(rowtest(T),permutation=exact(T),row_ids=[ix for ix,s in page[p]][:12])
    return out
def projection(f,t):
    rows=transcrit(f)[0]
    eligible={p:rr for p,rr in rows.items()if len(rr)>=7}
    target_seq=''.join(t);func=metric(target_seq)
    distance=sorted((func(''.join(r[1]for r in rr[:7])),p)for p,rr in eligible.items())
    out={'eligible':len(eligible),'best':distance[:6],'ties_at_best':[p for d,p in distance if d==distance[0][0]]}
    for p in ('f15v','f16v'):
        q=rows[p];xs=[v for ix,v in q[:7]];src=''.join(xs)
        if len(q)<7:out[p]={'rows':len(q)};continue
        d=ref(src,target_seq);assert (d,p)in distance
        out[p]={'rows':len(q),'seven':xs,'n':len(src),'d':d,'rank':1+sum(x<d for x,z in distance),'ties':sum(x==d for x,z in distance),'equal_rows':sum(x==y for x,y in zip(xs,t)),'line_d':[ref(x,y)for x,y in zip(xs,t)]}
    return out
def main():
    provenance();t=target()
    I=read()[0]
    return {'projected':t,'n':len(''.join(t)),'calibration_consonants':[[dark(row).count('ССТ'),dark(row).count('КБЖ')]for row in I],
            'projection':{f:projection(f,t)for f in sources},'primary':{f:markers(f,False)for f in sources},'across_gaps':{f:markers(f,True)for f in sources}}
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))
