from stations import *
def embeddings(t,s):
    dp=[1]+[0]*len(s)
    for v in t:
        for j in range(len(s),0,-1):
            if s[j-1]==v:dp[j]+=dp[j-1]
    return dp[-1]
def circular(r,s):
    if len(r)<len(s):return 0
    return sum(len(indexes(q+q[:len(s)-1],s))for q in (r,r[::-1]))
def main():
    z2=zipfile.ZipFile(src/'m30kb2.zip');F=key(z2)
    R=database(zipfile.ZipFile(src/'m30kb4.zip').read('translation/voynich_v20_corpus.db'))
    s=(src/'m30paper7.md').read_text().splitlines()[740].strip('"').split(' | ')
    unit=[r for r in R if r[0]=='f70r1' and r[2]==1]
    assert len(unit)==20 and len(s)==13
    groups=[list(g) for _,g in itertools.groupby(unit,key=lambda r:r[3])]
    out={'sorted_by':'position, token_id; sample indices 1-based; position 0-based','n_groups':len(groups)}
    for c in [6,7]:
        vals=[r[c]for r in unit]
        checks=list(q for q in itertools.combinations(range(len(unit)),len(s)) if [vals[i]for i in q]==s)
        assert len(checks)==embeddings(vals,s)
        q={};out['V17' if c==6 else 'coalesced20']=q
        q['n_fixed_order_embeddings']=len(checks)
        q['matches']=[{'selected1':[i+1 for i in ix],'skipped1':[i+1 for i in range(20) if i not in ix],
                       'paragraph_position_id':[[unit[i][1],unit[i][3],unit[i][4]] for i in ix]}for ix in checks]
        strands=[list(itertools.permutations(g)) for g in groups]
        tie_sequences=[[u[c]for v in a for u in v]for a in itertools.product(*strands)]
        q['tied_order_counts_number_of_embeddings']=dict(sorted(Counter(embeddings(t,s)for t in tie_sequences).items()))
        q['tied_order_circular_contiguous']=sum(circular(t,s)for t in tie_sequences)
        q['tied_order_linear_contiguous']=sum(len(indexes(t,s))for t in tie_sequences)
        q['raw_single_anywhere_circular']=[loc for loc,t in dbrows(R,c).items()if circular(t,s)]
        q['raw_single_anywhere_inorder_with_deletions']=[loc for loc,t in dbrows(R,c).items() if len(t)>=len(s) and embeddings(t,s)]
        q['by_section']={}
        for f in [K,T,A]:
            q['by_section'][f]=dict(Counter(r[0]for r in R if r[c]==f))
        q['KT_or_TK']={}
        for merge in (False,True):
            units=dbrows(R,c,merge)
            for nm,pat in [('KT',[K,T]),('TK',[T,K])]:
                records=[]
                for (g,p,n),row in units.items():
                    for at in indexes(row,pat):
                        orig=[r for r in R if r[0]==g and str(r[2])==n and (merge or r[1]==p)]
                        records.append([g,n,at,[list(y[1:6])for y in orig[at:at+2]]])
                q['KT_or_TK'][nm+('_merged'if merge else '')]=records
    order={'H':history(z2)}
    for path in ('ZL3b-n.txt','structure/IT2a-n.txt','structure/VT0e-n.txt','structure/RF1b-e.txt'):
        for split in [False,True]:order[Path(path).name[:2]+('_split' if split else '')]=ivt(path,split)
    z=out['whole_corpus_single_units_sensitivity']={}
    for n,d in order.items():
        rows=apply(d,F)
        z[n]={'n_units':len(rows),'circular':[loc for loc,t in rows.items()if circular(t,s)],
              'inorder_with_deletions':[loc for loc,t in rows.items()if len(t)>=len(s)and embeddings(t,s)],
              'TK':[[loc,j]for loc,t in rows.items()for j in indexes(t,[T,K])],
              'KT':[[loc,j]for loc,t in rows.items()for j in indexes(t,[K,T])]}
    Path('alignment.json').write_text(json.dumps(out,indent=1)+'\n')
    print([(n,out[n]['n_fixed_order_embeddings'],out[n]['tied_order_counts_number_of_embeddings'],out[n]['tied_order_circular_contiguous'])for n in ['V17','coalesced20']])
if __name__=='__main__':main()
