#!/usr/bin/env python3
"""Separate Hebrew corpus parser and exact signature input for the fixed optimization."""
from bisect import bisect_left
from collections import Counter,defaultdict,deque
from html.parser import HTMLParser
import itertools
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
from mechanical import rows,K49,K50,BASE,sumhash

books=['Genesis','Exodus','Leviticus','Numbers','Deuteronomy']
inputfile={k:('hsearch5.json' if k=='Exodus' else f'han-{k}.json') for k in books}
finals=dict(zip('ךםןףץ','כמנפצ'))
def he(x):
    return re.findall('[א-ת]+',x)

class Text(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True)
        self.text=[];self.feed(s);self.close()
    def handle_data(self,t):self.text.append(t)

def pure(s):
    return ''.join(finals.get(c,c)for c in unicodedata.normalize('NFC',''.join(Text(s).text))
                   if not unicodedata.category(c).startswith('M'))

def parts(s):
    idx=0;paren=[];out=[[]];where=[];underflow=0
    for match in re.finditer(r'[א-ת]+|[()]',s):
        token=match[0]
        if token in '()':
            if out[-1]:out.append([])
            if token=='(':
                idx+=1;paren.append(idx)
            elif not paren:underflow+=1
            else:paren.pop()
        else:
            if not paren:out[-1].append(token)
            where.append((token,tuple(paren)))
    return [tuple(t)for t in out if t],where,len(paren)+underflow

def corpus(inputs,old):
    h={};raw={};clean={};detail={};bad=[]
    for book in books:
        p=inputs/inputfile[book]
        blob=p.read_bytes();f=json.loads(blob);j=f['versions'][0];t=j['text']
        k='M:'+p.name
        assert j['license']=='CC0' and j['language']=='he' and j['versionTitle']=='Sefaria Vocalized Edition'
        assert f['ref']=='Ramban on '+book
        assert sumhash(json.dumps(t,ensure_ascii=False,separators=(',',':')))==old[k]['hash_hebrew_json']
        h[book]=[sumhash(blob),len(t)]
        for n,chap in enumerate(t,1):
            for m,verse in enumerate(chap,1):
                for l,s in enumerate(verse,1):
                    addr=(book,n,m,l)
                    line=pure(s)
                    keep,token,err=parts(line)
                    if not token: continue
                    if err:bad.append(addr)
                    detail[addr]=token
                    raw[addr]=tuple(w for w,_ in token)
                    for x,kp in enumerate(keep,1):clean[addr+(x,)]=kp
    assert not bad
    return raw,clean,detail,h

def pairs(rows):
    return [p for a in rows for p in zip(a,a[1:])]

def body(pub,seq,reverse):
    all=[]
    for n in seq:
        for r,w in enumerate(rows(pub,n),1):
            t=(w[::-1]if reverse else w).split()
            all.append((n,r,tuple(t)))
    assert len(all)==72
    return all

def sig(a):
    ix=defaultdict(list)
    for i,c in enumerate(''.join(a)):
        ix[c].append(i)
    return tuple(map(len,a)),tuple(sorted(tuple(v)for v in ix.values()))

def scored(lines,train):
    train2=set(pairs(train.values()))
    train3={t for row in train.values() for t in zip(row,row[1:],row[2:])}
    hits=[(n,r,i) for n,r,a in lines for i,t in enumerate(zip(a,a[1:]),1)if t in train2]
    triples=sum(t in train3 for n,r,a in lines for t in zip(a,a[1:],a[2:]))
    return {'word_count':sum(len(a) for n,r,a in lines),'pair_hits':hits,
        'pair_denominator':sum(max(0,len(a)-1)for n,r,a in lines),
        'triple_num_den':[triples,sum(max(0,len(a)-2)for n,r,a in lines)]}

def witness_input(lines,train,held):
    truth=set(pairs(train.values()))
    idx=defaultdict(set)
    for two in truth:idx[sig(two)].add(''.join(two))
    avail=Counter(tuple(map(len,t))for t in pairs(held.values()))
    m=[];lost=[];no_map=0;ntrial=nrow=0
    out=['566 22']
    for n,r,a in lines:
        for pair in zip(a,a[1:]):
            length,pattern=sig(pair);joined=''.join(pair)
            x=[K49.index(c)+1 for c in joined]
            alpha=sorted(set(x))
            selected=int(avail[length]>0);avail[length]-=selected
            y=set()
            for led in idx[length,pattern]:
                mapping=dict(zip(x,led))
                y.add(tuple(BASE.index(mapping[c])+1 for c in alpha))
            ntrial+=len(y)
            if y:nrow+=1
            if not selected:
                lost.append(len(m)+1)
                no_map+=not y
            out.append(' '.join(map(str,[len(m),selected,len(alpha),len(y)]+alpha)))
            out.extend(' '.join(map(str,c))for c in sorted(y))
            m.append((pair, selected))
    assert len(m)==566
    return ('\n'.join(out)+'\n').encode(),m,dict(witnesses=ntrial,n_possible=nrow,selected=566-len(lost),dropped=lost,dropped_without_witness=no_map)

def length_positive(seq,held,train):
    stack=defaultdict(deque)
    for p in pairs(held.values()):stack[tuple(map(len,p))].append(p)
    ref=set(pairs(train.values()))
    taken=hits=0
    for pair,available in seq:
        k=tuple(map(len,pair))
        assert bool(stack[k])==bool(available)
        if not available:continue
        hits+=stack[k].popleft()in ref;taken+=1
    return [hits,taken]

def row_positive(seq,held,train):
    aa=list(held.values())
    N=len(aa)
    circ=aa+aa
    ref=set(pairs(train.values()))
    lens=[len(x) for _,_,x in seq]
    bin={n:[i for i,t in enumerate(circ)if len(t)>=n] for n in set(lens)}
    score={}
    for n in set(lens):
        score[n]={i:sum(p in ref for p in zip(circ[i][:n-1],circ[i][1:n]))for i in bin[n]}
    result=[]
    for start in range(N):
        i=start;s=0
        for n in lens:
            a=bin[n];j=bisect_left(a,i);i=a[j]+1
            assert i<=start+N
            s+=score[n][i-1]
        result.append(s)
    return {'first':result[0],'min':min(result),'max':max(result),'starting_spans':N,
            'numerator_566_twopairs':sum(n-1 for n in lens)}

def independent_maxcheck(fn,k,eligible,ref,seq):
    d=dict(zip(K49,(BASE[i-1] for i in k['witness'])))
    assert set(d)==set(d.values())==set(K49)
    lookup=lambda t:tuple(''.join(d[c]for c in w)for w in t)
    score=[i for i,(a,_) in enumerate(seq,1) if lookup(a) in ref]
    assert [a[0]for a in k['witness_matches']]==score and len(score)==k['best']
    assert [sum(row[n]*math.factorial(row[0]) for row in k['proof_partitions'])for n in (2,3)]==[k['n_below'],k['n_optimal']]
    parts=k['proof_partitions']
    for m,visits,below,tied in parts[1:]:
        assert (visits-below-tied)*m==parts[m-1][1]
    assert k['n_below']+k['n_optimal']==math.factorial(22)
    return dict(independent_witness_score=len(score),optimal_keys=k['n_optimal'],visited_nodes=sum(x[1] for x in parts),complete_total=math.factorial(22))

def main(pub,held,old,work):
    orig=json.loads((old/'SOURCES.json').read_text())
    saved=json.loads((old/'optima.json').read_text())
    bm=json.loads((old/'witnesses.json').read_text())
    raw,clean,det,inputs=corpus(held,orig)
    voc={mode:sum(len(x)for k,x in z.items()if k[0]!='Deuteronomy')for mode,z in [('all',raw),('clean',clean)]}
    report=dict(files=inputs,training_words=voc,held_words=sum(len(x)for k,x in raw.items()if k[0]=='Deuteronomy'),cases={},location_witnesses={})
    origrows={}
    for mode,z in ('all',raw),('clean',clean):
        train={k:x for k,x in z.items()if k[0]!='Deuteronomy'}
        test={k:x for k,x in z.items()if k[0]=='Deuteronomy'}
        ref=set(pairs(train.values()))
        for rev in (False,True):
            tag=mode+('rev'if rev else 'raw')
            left,right=body(pub,[25,26],rev),body(pub,[28,27],rev)
            out,m,meta=witness_input(left,train,test)
            assert sumhash(out)==bm[tag]['sha256']
            (work/('fresh-'+tag+'.txt')).write_bytes(out)
            a,b=scored(left,train),scored(right,train)
            L={(r,i)if n==25 else (100+r,i)for n,r,i in a['pair_hits']}
            R={(r,i)if n==28 else (100+r,i)for n,r,i in b['pair_hits']}
            report['cases'][tag]=dict(original_R49=a,original_R50=b,overlap_hit_starts=len(L&R),candidate_input_sha=sumhash(out),
                locator_input=meta,positive_whole_rows=row_positive(left,test,train),positive_same_word_lengths=length_positive(m,test,train),
                **independent_maxcheck(tag,saved['cases'][tag],meta,ref,m))
            if tag=='allraw':
                for row,hit in [(left,a),(right,b)]:
                    D={(n,i):v for n,i,v in row}
                    for n,r,i in hit['pair_hits']:
                        t=D[n,r][i-1:i+1]
                        origrows[t]=[]
    for address,T in det.items():
        if address[0]=='Deuteronomy':continue
        for i,((w,a),(v,b)) in enumerate(zip(T,T[1:]),1):
            if (w,v) in origrows:origrows[w,v].append([*address,i,list(a),list(b),bool(a and a==b)])
    for pair,q in origrows.items():
        report['location_witnesses'][' '.join(pair)]=q
        assert all(x[-1] for x in q)
    assert sorted(len(z)for z in origrows.values())==[1,5,18]
    (work/'CORPUS-AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print('corpus counts',voc,'held',report['held_words'])
    for k,t in report['cases'].items():
        print(k,len(t['original_R49']['pair_hits']),len(t['original_R50']['pair_hits']),t['independent_witness_score'],t['optimal_keys'],t['positive_whole_rows'],t['positive_same_word_lengths'])
    print('parentheses actual',[(k,len(z))for k,z in report['location_witnesses'].items()])
if __name__=='__main__': main(*map(Path,sys.argv[1:5]))
