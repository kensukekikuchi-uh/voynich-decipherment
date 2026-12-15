"""Derive block identities from published source columns and independent EVA readings from raw data. No row editing or case folding."""
from pathlib import Path
import re,gzip,hashlib,collections,random,json
from collections import Counter,defaultdict
import fitz
ROOT=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(Path(x).read_bytes()).hexdigest()
assert sha(ROOT/'PLAN.md')=='434382e89b20ab0de9ec91c7af75d0224c3875ba1ed54d4c165c2f7e4596760b'
BOOKS={'f1r':('D','train',37,'e6d1d2fbb54e2d7a602457c33bb9dc240a851740cc395be9cc6cffa0720457de'),
 'f7v':('E','test7v',38,'4391a4999f5d0dc8bb5f9dbda49535a21606d9c29a9375a73f5fbe8c8b79d0c1'),
 'f102r':('F','test102',30,'80fb34c7dd18d40a65829d907fdaf4ec9cebba0e9c63f2b01d734d611bbc63ff'),
 'f68r':('G','test68',30,'ad0ac0f5ce6a086a2a50e52d292540e10983f695feaeced061df8b175c479e8a')}
IV={'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'ZL3b-n':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'RF1b-er':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'}
def books(p):
    d={}
    for face,(letter,fn,n,h) in BOOKS.items():
        doc=Path(p)/(fn+'.pdf');assert sha(doc)==h
        blocks={}
        with fitz.open(doc) as f:
            for pi,page in enumerate(f):
                ts=page.find_tables().tables
                assert len(ts)==1 and ts[0].col_count==4
                table=ts[0].extract()
                if not pi:
                    assert f'folio {face} ' in table[0][0] and table[0][0].startswith('Appendix '+letter)
                    assert table[1][:2]==['Block','EVA (raw text)']
                    table=table[2:]
                for num,raw,literal,poem in table:
                    assert int(num)==len(blocks)+1
                    w=tuple(raw.split());assert all(x.isascii() and x.isalpha() for x in w),(face,num,w)
                    blocks[int(num)]=(w,literal,pi+1)
        assert len(blocks)==n
        d[face]=blocks
    return d
def iv(data,name):
    path=Path(data)/(name+'.txt');assert sha(path)==IV[name]
    for raw in path.read_text('latin1').splitlines():
        m=re.match(r'^<(f[^.,> ]+\.[^,> ]+),[^>]+>\s*(.*?)\s*$',raw)
        if not m:continue
        loc,s=m.groups()
        s=re.sub(r'<![^>]*>|<[%$]>|<@[^>]*>','',s)
        s=re.sub(r'\[[^]]*\]|\{[^}]*\}','?',s).replace('<->','|')
        yield loc.split('.')[0], loc, s
def stolfi(data):
    fn=Path(data)/'text16e6.evt.gz'
    assert sha(fn)=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
    for line in gzip.decompress(fn.read_bytes()).decode('latin1').splitlines():
        m=re.match(r'^<([^ >;]+);H>\s*(.*?)\s*$',line)
        if not m:continue
        loc,s=m.groups()
        s=re.sub(r'\{[^}]*\}','',s).replace('!','')
        s=re.sub(r'[-=]$','',s).replace('-','|').replace('=','|')
        assert ' ' not in s, (loc,s)
        yield loc.split('.')[0],loc,s
def faceof(panel):
    return re.sub('(?<=[rv])[0-9]+$','',panel)
def hard(s):
    return tuple(z if re.fullmatch('[a-z]+',z) else '#' for z in s.split('.'))
def tolerant(s):
    return tuple(z if re.fullmatch('[a-z]+',z) else '#' for z in s.split('|') for z in z.split('.') if z)
def rawjoined(s):
    return re.sub(r'[^a-z]','#',s.replace('.','').replace(',','').replace('|',''))
def subseqs(w,n):
    for start in range(len(w)-n+1):
        k=w[start:start+n]
        if '#' not in k: yield k
def side_windows(lines,sizes):
    wins=defaultdict(list)
    for panel,loc,s in lines:
        target=faceof(panel)
        if target not in BOOKS:continue
        for n in sizes:
            for w in subseqs(hard(s),n):wins[target,n].append(w)
    return wins
def deck(data,ivt,out):
    d=books(data);sizes=range(3,19)
    controls={k:side_windows(iv(ivt,k),sizes) for k in list(IV)[:2]}
    seed=random.Random(58315011)
    rows=[];selected=Counter()
    for f,bs in d.items():
        if f=='f1r':continue
        for i,(w,_,_) in bs.items():
            assert 3<=len(w)<=18
            rows.append((f,w,'published',i))
            e=list(IV)[i%2]; n=len(w)
            while n>=3 and not controls[e].get((f,n)):n-=1
            assert n>=3
            cw=seed.choice(controls[e][f,n])
            rows.append((f,cw,'positive_'+e,i))
            shuffle=list(cw)
            for _ in range(20):
                seed.shuffle(shuffle)
                if tuple(shuffle)!=cw:break
            rows.append((f,tuple(shuffle),'shuffled',i))
    seed.shuffle(rows)
    inputs=['id\tface\tsequence'];truth=['id\tclass\tblock']
    for j,(face,w,k,i) in enumerate(rows):
        inputs.append(f'v{j:03d}\t{face}\t'+'.'.join(w))
        truth.append(f'v{j:03d}\t{k}\t{i}')
    for file,r in [('candidate.tsv',inputs),('answer.tsv',truth)]:
        path=Path(out)/file
        path.write_text('\n'.join(r)+'\n')
        print(file,len(r)-1,sha(path))
if __name__=='__main__':
    import sys
    data,ivt,out=sys.argv[1:]
    print('H rows',len(list(stolfi(data))))
    deck(data,ivt,out)
