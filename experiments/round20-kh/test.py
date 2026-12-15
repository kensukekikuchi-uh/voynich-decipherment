"""Nonoptimizing transfer of p.41 key with locked v1, swap and spelling checks. All ranks are 1-based."""
import collections,hashlib,json,sys
from pathlib import Path
from khdata import *
def lev(x,y,subs=1):
    p=list(range(len(y)+1))
    for i,a in enumerate(x):
        q=[i+1]
        for j,b in enumerate(y):
            q.append(min(p[j]+(0 if a==b else subs),p[j+1]+1,q[j]+1))
        p=q
    return p[-1]
def lcs(x,y):
    return (len(x)+len(y)-lev(x,y,2))//2
def report(pred,tgt):
    x=''.join(pred);y=''.join(tgt)
    return dict(words=len(tgt),predicted_words=len(pred),equal_words_len=int(len(tgt)==len(pred)),
                at_index=sum(a==b and '?' not in a for a,b in zip(pred,tgt)),
                ordered=lcs(pred,tgt),complete_line=int(pred==tgt and '?' not in x),
                complete_no_spaces=int(x==y and '?' not in x),
                undetermined=x.count('?'),levenshtein=lev(x,y),
                max_characters=max(len(x),len(y)))
def run(article_data,root,face,code,subset,mode='literal',kv='v2',detailed=False):
    material=rows(root,face,code)
    printed=article_data[face]
    assert len(material)==len(printed)==41
    assert [k for k,_ in material]==list(range(3 if face=='f78r' else 1,44 if face=='f78r' else 42))
    d=key(kv)
    relax=mode=='relaxed'
    per=[];pp=[];tt=[]
    for j in subset:
        loc,raw=material[j-1]
        w=split(raw,mode)
        x=normalized([decode(s,d) for s in w],relax)
        y=normalized(printed[j-1],relax)
        # No successful answer may contain a placeholder emitted by the conversion.
        assert not any('?' in k and k in y for k in x)
        z=report(x,y)
        if detailed:
            z['equal_indices']=[i for i,(a,b) in enumerate(zip(x,y),1) if a==b]
            z['article_number']=j;z['locus']=loc
            z['sha_predicted']=hashlib.sha256(' '.join(x).encode()).hexdigest()
            z['sha_printed']=hashlib.sha256(' '.join(y).encode()).hexdigest()
        per.append(z);pp.append(x);tt.append(y)
    sums={k:sum(z[k] for z in per) for k in report([],[])}
    if detailed:
        sums['lines']=per
        roll=[sum(sum(v==w for v,w in zip(x,t)) for x,t in zip(pp,tt[j:]+tt[:j])) for j in range(1,len(tt))]
        sums['wrong_row_ordinal_matches']=roll
        first=article_data['f78r'][:10]
        trained=set(w for r in first for w in r)
        chosen=[(b,x[i] if i<len(x) else None) for x,y in zip(pp,tt) for i,b in enumerate(y) if b not in trained]
        sums['absent_as_output_in_first_ten']={'total':len(chosen),'matched':sum(a==b for a,b in chosen),
              'types':len(set(k for k,_ in chosen)),'ever_matched_types':len(set(a for a,b in chosen if a==b))}
    return sums
def seed(root):
    q={}
    d=key()
    assert decode('ololdal',d)=='ezezkoz' and decode('ol',d)=='ez'
    for c in codes:
        out=q[c]={}
        for w in ['ololdal','ol']:
            ls=[]
            for i,s in rows(root,'f78r',c):
                p=split(s)
                for k,word in enumerate(p,1):
                    if word==w:ls.append((i,k))
            out[w]={'isolated':ls,'unspaced_loci':[i for i,s in rows(root,'f78r',c) if w in ''.join(split(s,'join'))]}
    return q
def main(root,training=False):
    get(root)
    author=article(root)
    assert author['v1_a']==author['f78r'][:14]
    fixed={'training':('f78r',range(1,11))}
    if not training:fixed.update({'later':('f78r',range(11,42)),'transfer':('f58r',range(1,42))})
    result={'rows':{},'seed':seed(root),'unchanged_v1_opening_14':True}
    for name,(face,subset) in fixed.items():
        r=result['rows'][name]={}
        for c in codes:
            cond=[('literal',k) for k in ['v2','v1','RS','KT','AO','m-ts']]+[(m,'v2')for m in ['dot','join','relaxed']]
            t=r[c]={m+':'+k:run(author,root,face,c,subset,m,k,m=='literal' and k=='v2') for m,k in cond}
            z=t['literal:v2']
            print(name,c,z['at_index'],z['words'],z['ordered'],z['complete_line'],z['complete_no_spaces'],z['equal_words_len'],
                  'v1,RS,KT,AO,ts,split,join,relax:',[v['at_index'] for v in list(t.values())[1:]],
                  'rotmax',max(z['wrong_row_ordinal_matches']),'unknown',z['undetermined'],
                  'literal IDs',[a['article_number'] for a in z['lines'] if a['complete_line']])
    f=Path('training.json' if training else 'transfer.json')
    f.write_text(json.dumps(result,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]),'--train' in sys.argv)
