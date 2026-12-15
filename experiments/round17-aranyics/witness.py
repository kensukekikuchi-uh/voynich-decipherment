"""Post hoc strongest common span; no additions to the RVM key or claim of semantic rightness."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import re,math,json,sys
import joined as J,decode as D,fetch
def min_words(s):
    """Ignore priority as well, thus lower-bound all allowed paths; no drops, every key mandatory."""
    dp=[0];proof=[()]
    for i in range(1,len(s)+1):
        choices=[(dp[i-j]+min(len(v.split()) for v in D.KEY[s[i-j:i]]),proof[i-j]+(s[i-j:i],))
                 for j in (1,2) if i>=j and s[i-j:i] in D.KEY]
        cost,path=min(choices)
        dp.append(cost);proof.append(path)
    assert ''.join(proof[-1])==s
    return dp[-1]
def lexical(s):
    assert not any(k[-1]==s[0] or k[0]==s[-1] for k in D.KEY if len(k)==2)
    tiling=D.greedy(s)
    g=sum(len(D.KEY[x][0].split()) for x in tiling)
    # Greedy path attains a lower bound allowing even unrestricted 1/2 choices.
    assert g==min_words(s)
    return dict(glyphs=len(s),m=s.count('m'),terminators=len(J.direct(s)),first=s[:1],last=s[-1:],
                sha256=sha256(s.encode()).hexdigest(),greedy_words=g,
                minimum_words_without_priority=min_words(s))
def run(P):
    fetch.run(P);D.setup(P)
    editions={t:D.edition(P/t) for t in ('IT2a-n.txt','VT0e-n.txt','ZL3b-n.txt')}
    gap=json.loads((fetch.HERE/'joined.json').read_text())['gaps']['IT+VT+ZL']['paragraph']['longest'][0]
    assert gap['first']=='f77r.13' and gap['last']=='f77r.22'
    allseq={};witness={};sentences={}
    for t,db in editions.items():
        keys=list(db);lines=[f'f77r.{i}' for i in range(13,23)]
        assert keys[keys.index(lines[0]):keys.index(lines[-1])+1]==lines
        assert all(db[k][1]=='P0' and '<%>' not in db[k][2] and '<$>' not in db[k][2] for k in lines)
        # Independently join literal text field, no uncertain slots or marks allowed.
        allseq[t]=[db[k][2].replace('.','').replace(',','') for k in lines]
        assert all(re.fullmatch('[a-z]+',ss) and ss==J.collapsed(db[k][2]) for k,ss in zip(lines,allseq[t]))
        c={k:D.tokens(db[k][2],True) for k in ('f55r.8','f104r.34','f105v.27')}
        witness[t]={k:tuple(w for w in ws if 'x' in w) for k,ws in c.items()}
        assert list(witness[t].values())==[('xar','xaloeees'),('cholxy',),('arxor',)]
        assert not any('x' in g for g in D.KEY)
        row=J.collapsed(db['f3r.6'][2])
        assert row=='ychtaiinchorcthomotaldam'
        paths=D.parses(row)
        assert all('om' in q and q[-1]=='am' for q in paths)
        sentences[t]={'markers_1based_last':J.direct(row),'forced_am_om_all_parses':True,'paths_tokenizations':len(paths)}
    assert len(set(map(tuple,allseq.values())))==1
    lines=next(iter(allseq.values()));s=''.join(lines)
    assert not J.direct(s)
    x=lexical(s)
    most=Counter(s[i:i+7] for i in range(len(s)-6)).most_common(2)
    h=most[0][0]
    assert h=='qokeedy' and most[0][1]>most[1][1]
    assert len(D.parses(h))==1 and D.decode(h)['paths']==1
    evidence=dict(common=x,first_example=sentences,x_checks=witness,repeat_diagnostic=dict(
        length7_most=most,probe=lexical(h),codes=D.greedy(h),
        words=[w for k in D.greedy(h) for w in D.KEY[k][0].split()],
        in_line_count={i:ss.count(h) for i,ss in enumerate(lines,13)},paired={i:ss.count(h+h) for i,ss in enumerate(lines,13)}))
    assert sum(l.count(h) for l in lines)==s.count(h)==11 and s.count(h+h)==1 and h+h in lines[19-13]
    (fetch.HERE/'witness.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
    print(x,most);print(sentences)
if __name__=='__main__':run(Path(sys.argv[1]))
