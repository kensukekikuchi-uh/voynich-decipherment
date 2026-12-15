"""Zandbergen 2026 M2 word boundaries and a separately declared lossy reduction inspired by his verbose-alphabet example."""
from cipher import *
source["RFeR"]="RF1b-er.txt"
REPL=str.maketrans({'g':'y','j':'d','x':'s','v':'a','z':'ch','u':'an','b':'y'})
def manuscript():
    return [(p,i,t,[w.translate(REPL) for w in ws]) for p,i,t,ws in read('RFeR','joined')]
@lru_cache(None)
def blocks(w):
    start=0;out=[]
    for i,(x,y) in enumerate(zip(w,w[1:])):
        if x in 'lmnr' or (x=='i' and y not in 'ilmnr') or (x in 'oay' and y not in 'ilmnrktfp' and x+y!='oe'):
            out.append(w[start:i+1]);start=i+1
    return tuple(out+[w[start:]])
def block_rows(rows):
    return [(p,i,t,[x for w in ws for x in blocks(w)]) for p,i,t,ws in rows]
def block_stats():
    rows=manuscript()
    c=C.Counter(w for p,i,t,ws in rows for w in ws if w!='?')
    assert len(c)==8510 and sum(c.values())==37760
    counts=C.Counter();types=C.Counter();bs=C.Counter()
    for w,n in c.items():
        v=blocks(w);counts[len(v)]+=n;types[len(v)]+=1
        for b in v:bs[b]+=n
    assert dict(counts)=={1:26747,2:9725,3:1174,4:106,5:8}
    assert dict(types)=={1:3280,2:4109,3:1007,4:106,5:8}
    assert len(bs)==4003 and sum(bs.values())==50183
    return dict(readable_words=sum(c.values()),types=len(c),word_counts_by_block_size=dict(counts),
                type_counts_by_block_size=dict(types),block_count=sum(bs.values()),block_types=len(bs),
                top=bs.most_common(24),excluded=sum(w=='?' for p,i,t,ws in rows for w in ws))
# Our own explicit reduction. All M2 word boundaries above are calibrated; this *interpretation* is not claimed to be unique.
core=('d','ch','k','s','che','t','ke','kee','she','sh','te','tee','chee','shee','teee','keee','q')
fin=('a0','a1','a2','a3','a4','o')
BASE=core+fin
assert len(BASE)==23
@lru_cache(None)
def reduce_block(b,keep_o=True,keep_q=True):
    if b=='?':return ('?',)
    # Preserve ch, sh; unescaped c and h are circle and tail respectively.
    s=b.replace('ch','C').replace('sh','S').replace('c','o').replace('h','e')
    s=s.replace('oe','C').replace('se','S')
    s=re.sub('[oay]([ktpf])',r'\1',s)
    s=re.sub('[pf]e','S',s)
    s=s.replace('p','s').replace('f','s')
    if not keep_q:s=s.replace('q','C')
    out=[]
    for z in re.findall(r'[CSktsdq]e*|[oay]?i*[lnrm]|[oay]?i+|[oay]|.',s):
        if z[0] in 'CSktsdq':
            k=z.replace('C','ch').replace('S','sh')
            if k not in core:k='?'
            out.append(k)
        elif z in 'oay':out.append('o' if keep_o and z=='o' else 'a0')
        elif z[-1] in 'ilnrm':
            if z[-1]=='l' and 'i' in z:
                out.extend(('a'+str(min(4,z.count('i'))),'a4'))
            else:
                n=4 if z[-1]=='l' else z.count('i')+(z[-1]!='i')
                out.append('a'+str(min(4,n)))
        else:out.append('?')
    return tuple(out)
def reduce_word(w,keep_o=True,keep_q=True):
    return [c for b in blocks(w) for c in reduce_block(b,keep_o,keep_q)]
def token(w,ko,kq):
    seq=reduce_word(w,ko,kq)
    if '?' in seq:return '?'
    return ''.join(ALPH[BASE.index(c)] for c in seq)
def expanded(rows,ko,kq):
    return [(p,i,t,[token(w,ko,kq)for w in ws]) for p,i,t,ws in rows]
if __name__=='__main__':
    x=block_stats(); print(x)
    for ko,kq in itertools.product([False,True],repeat=2):
        c=C.Counter(s for p,i,t,ws in manuscript() for w in ws for s in reduce_word(w,ko,kq))
        print(ko,kq,c)
        x['counts_'+str(int(ko))+str(int(kq))]=c
    write('m2_counts.json',x)

