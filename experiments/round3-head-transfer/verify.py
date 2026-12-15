"""Offline tally checks. --inputs DIRECTORY also checks every EVA donor by explicit enumeration."""
from collections import Counter,defaultdict
from math import comb,isclose,prod
from pathlib import Path
import json,sys,string
ROOT=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Run without -O')
read=lambda name:json.loads((ROOT/name).read_text())
base=read('results.json');audit=read('audit.json')
def tally(seq,x,ppea=False):
    votes=Counter()
    for r in seq:
        choices=set(r['hits'])if ppea else {i[0]for i in r['hits']}
        q=next(iter(choices))if len(choices)==1 else None
        assert q==r['vote']
        if q is not None:votes[q]+=1
    assert x['n']==len(seq) and votes==x['votes']and sum(votes.values())==x['voted']
    assert votes[x['choice']]==x['success']
def tail(n,p,k):return sum(comb(n,j)*(p**j)*((1-p)**(n-j))for j in range(k,n+1))
for k,n,s in [('F',380,131),('L',498,171)]:
    for key in ['fit','test']:
        d=base[k][key];tally(d['records'],d['observed'],True)
    assert d['observed']['n']==n and d['observed']['votes']['']==s
for k,n in [('body',32),('head',35)]:
    q=audit['F120']['comparison'][k];tally(q['records'],q['score'])
    assert q['score']['n']==43 and q['score']['votes']=={'i':n}
for f in ['ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt']:
    for h in ['p','t']:
        d=base[f][h];training=d['fit']['observed'];expected=(training['winners']or[None])[0]
        for label,x in d.items():
            tally(x['records'],x['observed']);assert x['observed']['choice']==expected
            tally([r['control']for r in x['records']if'control'in r],x['known_delete_control'])
        power=audit['power'][f+' '+h];probs=[]
        for label,b in power['phases'].items():
            ctrl=d[label]['known_delete_control'];rate=ctrl['success']/ctrl['n']
            assert rate==b['assumed']
            val=tail(b['n'],rate,b['minimum']);assert isclose(val,b['reach_count'])
            probs.append(val)
        assert isclose(prod(probs),power['both_at_assumed_rate'])
assert len(audit['search'])==24
for key,q in audit['search'].items():
    prm=q['permutation'];s=q['summary'];f,h,section,position=key.split()
    assert prm['max_votes']==max(s['votes'].values(),default=0)
    assert prm['bonferroni_24']==min(1,24*prm['p_max'])==1.
    if position=='body':assert s==base[f][h]['test' if section=='Q20'else 'otherB_test']['observed']
    else:tally(q['records'],s)
assert isclose(audit['power']['ZL3b-n.txt p']['both_at_assumed_rate'],.11994727642794349)
assert [x['id']for x in base['ZL3b-n.txt']['p']['test']['records']if x['hits']]==['f105r.24']
assert [x['id']for x in base['ZL3b-n.txt']['t']['test']['records']if x['hits']]==['f112r.11','f112v.11','f114v.11']
print('Tallies checked: 24 adjusted tests, matched control reaches count targets about 12%; not a decipherment.')
if len(sys.argv)>1:
    assert sys.argv[1]=='--inputs'
    from probe import load,IVTFF,assign,vms
    D=Path(sys.argv[2]);v=vms(D/'ZL3b-n.txt')[0]
    for f in IVTFF:
        rows=load(D,f)
        # Raw, direct dictionary keyed by the complete pair. Independent of the masked inversion in probe.py.
        pool={'head':defaultdict(list),'body':defaultdict(list)}
        for k,vset in [('Q20_all','Q20'),('otherB','otherB')]:
            fit,_,_=assign(v[k],vset)
            allowed={a.key for a in v[vset]if len(a.words)>=15}
            for r in fit:
                head=rows.get(r.key,())
                if r.key in allowed and len(head)>=2 and all(head[:2]):
                    pool['head'][head[:2]].append((r.key,1,r.groups[0]))
                for loc in dict.fromkeys(r.lines):
                    a=rows.get(loc,())
                    for i in range(1,len(a)-1):
                        if all(a[i:i+2]):pool['body'][a[i:i+2]].append((loc,i+1,r.groups[0]))
        checked=0
        def lookup(r,pos,ctx):
            out=[]
            for char in ['']+list(string.ascii_lowercase):
                for loc,j,g in pool[pos].get((char+ctx[0],ctx[1]),[]):
                    if g!=r['group']:out.append([char,loc,j])
            assert sorted(out)==r['hits']
        for h in ['p','t']:
            for k in ['fit','test','otherB_test']:
                for r in base[f][h][k]['records']:
                    a,b=rows[r['id']][:2];assert a[0]==h
                    lookup(r,'body',(a[1:],b));checked+=1
                    if 'control'in r:
                        item=r['control'];l,i=item['source'];ctx=rows[l][i-1:i+1]
                        lookup(item,'body',ctx);checked+=1
            for k in ['Q20','otherB']:
                for r in audit['search'][f+' '+h+' '+k+' head']['records']:
                    a,b=rows[r['id']][:2];lookup(r,'head',(a[1:],b));checked+=1
        print(f,'all 27 edits checked against unmasked pairs for',checked,'queries')
