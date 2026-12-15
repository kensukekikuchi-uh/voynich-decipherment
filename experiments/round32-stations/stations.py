"""R32: terms under an unaltered decoder, not a translation. CPython 3.11+.
Retain all ambiguous units as '?' before target and adjacency checks. No
calling source scripts or interpreting annotations as executable code."""
from pathlib import Path
from collections import Counter,defaultdict
import os,re,json,zipfile,sqlite3,hashlib,itertools,math
from key import key
src=Path(os.environ['VOY_MARG_DATA'])
iv=Path(os.environ.get('VOY_IVTFF',str(src)))
K,T,A='kuda','tusa','acena'
wanted={K,T,A}
scopes='f67r1 f67r2 f69v f70r1 f73v f102v2'.split()
sha=lambda s:hashlib.sha256(s).hexdigest()
normal=lambda t:t if re.fullmatch('[a-z]+',t) else '?'
def history(z):
    rows={}
    for line in z.read('data/voynich_eva_transcription.txt').decode('latin1').splitlines():
        if not line.startswith('<f') or ';H>'not in line:continue
        loc,t=line.split(';H>',1)
        k=tuple(loc[1:].split('.'))
        assert len(k)==3 and k not in rows,k
        # H ! is an alignment pad, * is unreadable, not an automatic deletion.
        t=re.sub(r'\{[^}]*\}', '', t.strip()).replace('!','').strip('-=.')
        rows[k]=[normal(x) for x in re.split(r'[.\-=]+',t)] if t else []
    return rows
def ivt(p,split=False):
    rows={}
    for line in (iv/p).read_bytes().decode('latin1').splitlines():
        if not line.startswith('<f'):continue
        m=re.match(r'^<(f\d+[rv]\d*)\.(\w+),(.\w\w)>\s*(.*)',line)
        if not m:continue
        f,n,a,v=m.groups()
        v=re.sub(r'<[^>]*>','',v.replace('<->','.')).replace('{','').replace('}','').strip('.')
        if split:v=v.replace(',','.')
        # Unknown variants keep one unavailable place. Do not pick a branch.
        v=re.sub(r'\[[^\]]*\]','?',v)
        k=(f,a,n)
        assert k not in rows,k
        rows[k]=[normal(x) for x in v.split('.')] if v else []
    return rows
def database(raw):
    db=sqlite3.connect(':memory:');db.deserialize(raw)
    db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
    q="""SELECT folio,paragraph,line_no,position,token_id,eva,decoded_v17,coalesce(decoded_v20,decoded_v17,decoded_v15,'')
     FROM tokens ORDER BY folio,line_no,position,token_id"""
    R=list(db.execute(q));db.close()
    return R
def dbrows(R,col,merge=False):
    D=defaultdict(list)
    for r in R:D[(r[0],'*' if merge else r[1],str(r[2]))].append(r[col] or '?')
    return D
def apply(D,F):
    return {k:[F(w) if w!='?' else '?' for w in row] for k,row in D.items()}
def indexes(s,pat):
    n=len(pat)
    return [j for j in range(len(s)-n+1) if s[j:j+n]==pat]
def digest(rows,decoded,sample):
    out={}
    for f in [None]+scopes:
        S={k:t for k,t in decoded.items() if f==None or k[0]==f}
        cnt=Counter(w for t in S.values() for w in t)
        loc={w:[] for w in sorted(wanted)}
        pairs={a:[] for a in ('KT','TK','sample','section_begin','same_unit')}
        for k,t in S.items():
            ident='.'.join(k)
            if f:
                for i,w in enumerate(t):
                    if w in loc:loc[w].append([ident,i,rows[k][i]])
            for a,p in [('KT',[K,T]),('TK',[T,K]),('sample',sample)]:
                for i in indexes(t,p):pairs[a].append([ident,i])
            if T in t and K in t:pairs['same_unit'].append(ident)
            if t[:2]==[T,K]:pairs['section_begin'].append(ident)
        result={'units':len(S),'slots':sum(cnt.values()),'counts':{w:cnt[w] for w in sorted(wanted)},
                'both':{a:len(p) for a,p in pairs.items()}}
        if f:
            result['where']=loc;result['pair_locations']=pairs
        else:result['all_exact_samples']=pairs['sample']
        out[f or 'all']=result
    return out
def ordered_match(t,seq):
    # Maximal exact order without substitutions; diagnostic never counted as full match.
    D=[[0]*(len(seq)+1) for _ in range(len(t)+1)]
    for i,a in enumerate(t):
        for j,b in enumerate(seq):D[i+1][j+1]=1+D[i][j] if a==b else max(D[i][j+1],D[i+1][j])
    return D[-1][-1]
def sample_test(D,s):
    rows={}
    for k,t in D.items():
        if k[0]!='f70r1' or (k[2]!='1' and k[2]!='13'):continue
        rows['.'.join(k)]={'slots':len(t),'whole':s==t,'contained_start0':indexes(t,s),
            'same_indexes1':[i+1 for i,(a,b) in enumerate(zip(t,s)) if a==b],
            'pair_start1':[i+1 for i in indexes(t,[K,T])],
            'common_order_no_replacement':ordered_match(t,s)}
    return rows
def arrange(H,modes,versions):
    ref=[H[('f69v','L',str(i))] for i in range(1,29)]
    expected=[r.split('|')[2].strip().replace('**','').split()[0] for r in versions[451:473]]
    seq=[int(r.split('|')[1].strip()[1:]) for r in versions[451:473]]
    assert seq==list(range(1,19))+[21,22,23,28]
    idxk=[i for i,a in zip(seq,expected) if a==K]
    assert idxk==[5,8,12,21,22,23]
    D={}
    for name,(r,d) in modes.items():
        if name.endswith('merged'):continue
        if name.startswith(('H','db')):
            loc=[('f69v','L',str(i)) for i in range(1,29)]
            matching={}
        else:
            order=[next(k for k in r if k[0]=='f69v' and k[2]==str(i)) for i in range(4,32)]
            assert all(k[1].endswith('Ri') for k in order)
            tests={}
            for direction in [1,-1]:
                for start in range(28):
                    rank=tuple(order[(start+j*direction)%28]for j in range(28))
                    fixed=[i+1 for i,(k,f) in enumerate(zip(rank,ref)) if f==r[k] and '?'not in f]
                    tests[direction,start+4]=(len(fixed),fixed,rank)
            high=max(a[0]for a in tests.values())
            winners=[list(k)for k,a in tests.items() if a[0]==high]
            c,ix,loc=tests[1,7]
            both=[i for i in idxk if ((i-2)%28)+1 in ix and i%28+1 in ix]
            matching={'max_match_count_out_of_28':high,'argmax_direction_and_first_locus':winners,'second':sorted([a[0]for a in tests.values()])[-2],
                'frozen_CW_first7_exact_count':c,'frozen_exact_H_numbers1':ix,'target_with_both_neighbors_exact':both}
        D[name]={'match_H':matching,'exact_single_surface_of_22':[i for i,v in zip(seq,expected) if d[loc[i-1]]==[v]],
                 'ordinal_kuda':[i+1 for i,k in enumerate(loc) if d[k]==[K]],
                 'ordinal_has_kuda':[i+1 for i,k in enumerate(loc) if K in d[k]],
                 'targets':{i:['.'.join(loc[i-1]),r[loc[i-1]],d[loc[i-1]]] for i in idxk}}
    return D
def gaps():
    def pattern(a):return [y-x for x,y in zip(a,a[1:]+(28+a[0],))]
    ref=pattern((5,8,12,21,22,23))
    tally=Counter()
    for comb in itertools.combinations(range(28),6):
        g=pattern(comb);tally['n']+=1
        tally['all_between3and5']+=int(min(g)>=3 and max(g)<=5)
        tally['all4']+=int(g.count(4)==6)
        tally['n4_'+str(g.count(4))]+=1
        tally['at_least_observed_four_steps']+=int(g.count(4)>=ref.count(4))
        tally['no_closer_than_observed_to_4_squared']+=int(sum((i-4)**2 for i in g)>=sum((i-4)**2 for i in ref))
        tally['smallest_le_observed']+=int(min(g)<=min(ref));tally['largest_ge_observed']+=int(max(g)>=max(ref))
        tally['at_least_three_consecutive']+=int(any(x==y==1 for x,y in zip(g,g[1:]+g[:1])))
    assert tally['n']==math.comb(28,6)
    return ref,tally
def main():
    z2=zipfile.ZipFile(src/'m30kb2.zip');z4=zipfile.ZipFile(src/'m30kb4.zip');z6=zipfile.ZipFile(src/'m30supp6.zip')
    vs=z6.read('supplementary/COSMO_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
    p7=(src/'m30paper7.md').read_text().splitlines();sample=p7[740].strip('"').split(' | ')
    assert len(sample)==13 and sample[10:12]==[K,T]
    F=key(z2); H=history(z2);R=database(z4.read('translation/voynich_v20_corpus.db'))
    modes={'H':(H,apply(H,F))}
    for merge in [False,True]:
        base=dbrows(R,5,merge)
        for nm,col in [('db17',6),('db20',7)]:modes[nm+('_merged'if merge else'')]=(base,dbrows(R,col,merge))
    for path in ('ZL3b-n.txt','structure/IT2a-n.txt','structure/VT0e-n.txt','structure/RF1b-e.txt'):
        for split in [False,True]:
            u=ivt(path,split)
            modes[Path(path).name[:2]+('_split' if split else '')]=(u,apply(u,F))
    window={}
    for f in ('f102v2','f70r1'):
        window[f]=[r[1:] for r in R if r[0]==f and r[2]==1 and (r[3]<=1 or r[6] in wanted or r[7] in wanted or r[6]=='ch-kuda')]
    result={'sample_sha256':sha(p7[740].encode()),'index0_if_not_indicated':True,'first_positions_and_targets_in_numeric_line1':window,
            'gap_check':gaps(),'wheel':arrange(H,modes,vs),'sample':{},'occurrence':{}}
    for n,(base,decoded) in modes.items():
        result['sample'][n]=sample_test(decoded,sample)
        result['occurrence'][n]=digest(base,decoded,sample)
        print(n,'wheel:',len(result['wheel'].get(n,{}).get('exact_single_surface_of_22',[])),'n,KT,TK,all samples',
              result['occurrence'][n]['all']['slots'],result['occurrence'][n]['all']['both'])
    Path('stations.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
