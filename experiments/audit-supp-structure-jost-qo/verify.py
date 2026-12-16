#!/usr/bin/env python3
"""Second reconstruction of post 58's evidence: finite widths and adjacency, not decoding."""
import csv
import hashlib
import itertools as it
from collections import Counter
from fractions import Fraction
from pathlib import Path
import re
import sys
from lxml import html

I,S,F=map(Path,sys.argv[1:4])
digest=lambda b:hashlib.sha256(b).hexdigest()
published=F/'jost79173.html'
raw=published.read_bytes()
assert digest(raw)=='02a9d1c27b8757c8e66f5d190870fe0ce79d647ce3204d52a878699f93f4182c'
doc=html.fromstring(raw)
node,=doc.xpath('//*[@id="pid_79173"]')
line=' '.join(node.text_content().split())
assert len(line)==8086
assert digest(line.encode())=='6cb54520a43bf7c101de9c90f92ea53dcf3629cdabe86ddb311cab2aab60373e'
assert all(x in line for x in ('from eight letters onwards','after the first vowel'.replace(' ',' '),'qoch chshy','qotrachk','Mensch','nemts','probably marked'))
print('forum_node_chars',len(line),digest(line.encode()),sep='\t')
# Capture font changes only for the short disputed demonstration group.
candidates=[a for a in node.xpath('.//span') if 'font-family: Eva;' in a.get('style','') and
            a.text_content().strip().startswith('Oshey daiin qoch')]
author_line,=candidates
patch=[(x.text_content().strip(),x.get('style')) for x in author_line.itersiblings() if x.tag=='span'][:3]
assert patch==[('r','font-family: Verdana;'),('ach','font-family: Eva;'),('k','font-family: Verdana;')],patch
print('running_example_inherited_fonts',repr(patch),sep='\t')
forms=[''.join(x) for x in it.product('mn','e','mn',('s','z','sch','ts','ch'))]
assert len(forms)==len(set(forms))==20 and {'mensch','nemts'}<=set(forms)
print('formal_inverse_only',len(forms),sep='\t')

Z={'ZL3b-n':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
   'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
   'VT0e-n':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'}
held={'f24v','f37v','f54r','f81v','f87r','f100v','f105v','f113v'}
vocab={'a':(1,),'o':(1,),'i':(1,),'e':(1,),'y':(1,),'ch':(1,),'sh':(1,2,3),'k':(1,2),'t':(1,),'p':(1,),'f':(1,),'d':(1,),'cph':(2,),'ee':(2,),'ii':(1,2)}
rxbase=re.compile('ckh|cth|cph|cfh|ch|sh|.')
rxdouble=re.compile('ckh|cth|cph|cfh|ch|sh|ee|ii|.')
targets=('qoch','chshy','qochchshy','ochchshy','qoch.chshy','chshy.qoch')
expected=set()
for num,x in enumerate(('qochchshy','qotrachk')):
    print('calibration',x,(6,5)[num],(8,7)[num],len(x),len(rxbase.findall(x)),sep='\t')

def grammar(tail,mapping=vocab):
    # Forward chart over offsets enumerates all surviving source lengths.
    dp=[set() for _ in range(len(tail)+1)]
    dp[0].add(0)
    for idx,reachable in enumerate(dp[:-1]):
        if not reachable:continue
        for unit in mapping:
            if tail.startswith(unit,idx):
                target=idx+len(unit)
                dp[target]|={w+h for w,h in it.product(reachable,mapping[unit])}
    return dp[-1]

def normalize(s,splitweak):
    s=''.join(s.split())
    s=re.sub(r'<![^>]*>|<@H=[^>]*>|<%>|<\$>','',s)
    runs=[];unknown=0
    for sect in re.split(r'<->|<~>|=',s):
        words=re.split(r'[.,]' if splitweak else r'[.]',sect)
        ok=[]
        for w in words:
            if w.isalpha() and w.isascii() and w.islower():
                ok.append(w)
            elif w:
                if ok:runs.append(tuple(ok))
                ok=[];unknown+=1
        if ok:runs.append(tuple(ok))
    return runs,unknown

def loads(name):
    p=I/(name+'.txt')
    b=p.read_bytes()
    assert digest(b)==Z[name]
    yes={}; no=[]
    for row in b.decode('utf-8-sig').splitlines():
        row=row.strip()
        h,gt,data=row.partition('>')
        if not (gt and h.startswith('<') and ',' in h):continue
        address,classifier=h[1:].split(',',1)
        if classifier.strip().lstrip('@+*=!?')!='P0':continue
        face,dot,number=address.partition('.')
        if not (dot and number.isdigit() and re.fullmatch('f[0-9]+[rv][0-9]?',face) and data.strip()):
            no.append((address,classifier));continue
        k=(face,int(number));assert k not in yes,k
        yes[k]=data
    return yes,no

def products(name):
    with (S/'results'/name).open() as f:return list(csv.DictReader(f,delimiter='\t'))
summaries={(x['edition'],int(x['weak_scope']),x['folio_scope'],x['prefix'],x['count_units']):x for x in products('LENGTH-SUMMARY.tsv')}
bridges={(x['edition'],int(x['weak_scope']),x['folio_scope'],int(x['added_width'])):x for x in products('SOURCE-BRIDGE.tsv')}
pairs={(x['edition'],int(x['weak_scope']),x['folio_scope']):x for x in products('PAIR-COUNT.tsv')}
foils={(x['edition'],int(x['weak_scope']),x['folio_scope']):x for x in products('MATCHED-TAILS.tsv')}
stamp={name:value for name,value in (('width-conditions',0),('bridges',0),('pair-tests',0),('foil-tests',0))}
consensus=[]
rawall=set()
for name in Z:
    body,extras=loads(name)
    print('line_filter',name,len(body),len(extras),str(extras[:5]),sep='\t')
    for weak in range(2):
        runs={f:normalize(s,weak) for f,s in body.items()}
        for scope in ['all','held','elsewhere',*sorted(held)]:
            rs={f:val for f,val in runs.items() if scope=='all' or f[0]==scope
                or (scope=='held' and f[0] in held) or (scope=='elsewhere' and f[0] not in held)}
            word=Counter(w for rs0,u in rs.values() for run in rs0 for w in run)
            total=word.total()
            opp=sum(len(run)-1 for rs0,u in rs.values() for run in rs0)
            px=[sum(sum(a+'.'+b==goal for a,b in it.pairwise(row)) for rs0,u in rs.values() for row in rs0)
                for goal in targets[4:]]
            perm=sum((Fraction(run.count('qoch')*run.count('chshy'),len(run))
                      for rs0,u in rs.values() for run in rs0),Fraction(0,1))
            actual=(total,opp,*[word[t] for t in targets[:4]],*px,str(perm))
            row=pairs[(name,weak,scope)]
            expected=tuple(map(int,list(row.values())[3:11]))+(row['permuted_expectation'],)
            assert actual==expected,(name,weak,scope,actual,expected)
            stamp['pair-tests']+=1
            prefixes={pre:{w[len(pre):]:n for w,n in word.items() if w.startswith(pre) and len(w)>len(pre)}
                      for pre in ('qo','o')}
            matched=set(prefixes['qo'])&set(prefixes['o'])
            actual=(len(prefixes['qo']),len(prefixes['o']),len(matched),
                    *[sum(prefixes[pre][tail] for tail in matched) for pre in ('qo','o')],
                    *[sum(prefixes[pre][tail] for tail in matched if len(tail)>=6) for pre in ('qo','o')],)
            assert actual==tuple(map(int,list(foils[name,weak,scope].values())[3:])),(name,weak,scope,actual)
            stamp['foil-tests']+=1
            for pre,tails in prefixes.items():
                for metric,pread,base in (('raw',len(pre),len),('eva-units',len(pre),lambda s:len(rxbase.findall(s))),
                     ('eva-digraphs-ee-ii',len(pre),lambda s:len(rxdouble.findall(s))),
                     ('eva-one-prefix-unit',1,lambda s:len(rxbase.findall(s)))):
                    score=[(base(w),cnt) for w,cnt in tails.items()]
                    actual=(len(rs),total,sum(n for _,n in rs.values()),sum(tails.values()),len(tails),
                            sum(n for x,n in score if x+pread>=8),sum(n for x,n in score if x<8<=x+pread),
                            max((x+pread for x,n in score),default=0))
                    row=summaries.get((name,weak,scope,pre,metric))
                    if row is None:
                        assert not tails,(name,weak,scope,pre,metric)
                        continue
                    expected=tuple(int(row[k]) for k in ('lines','accepted','other_groups','prefix_tokens','prefix_types','total_ge8','crossing_threshold','max_width'))
                    assert actual==expected,(name,weak,scope,pre,metric,actual,expected)
                    stamp['width-conditions']+=1
                    if pre=='qo' and scope in ('all','held'):
                        print('surface',name,weak,scope,metric,*actual,sep='\t')
            tails=prefixes['qo']; readings={w:g for w in tails if (g:=grammar(w))}
            for added in (1,2):
                inside=[w for w,ls in readings.items() if min(ls)+added>=8]
                crossed=[w for w in inside if max(readings[w])<8]
                actual=(sum(tails.values()),len(tails),sum(tails[w] for w in readings),
                        len({(min(ls),max(ls)) for ls in readings.values()}),len(readings),
                        sum(tails[w] for w in inside),len(inside),sum(tails[w] for w in crossed),len(crossed))
                assert actual==tuple(map(int,list(bridges[name,weak,scope,added].values())[4:])),(name,weak,scope,added,actual)
                stamp['bridges']+=1
                if scope in ('all','held'):
                    print('bridge',name,weak,scope,added,*actual,sep='\t')
            if scope=='all' and weak==0:
                final=Counter((f,n,w) for (f,n),(rs0,u) in rs.items() for row in rs0 for w in row
                       if w.startswith('qo') and w[2:] in readings and min(readings[w[2:]])>=6 and max(readings[w[2:]])<=7)
                consensus.append(final)
                assert final.total()==sum(tails[w] for w,ls in readings.items() if min(ls)>=6 and max(ls)<=7)
                print('loci',name,len(final),final.total(),sep='\t')
    rawall|=set(extras)
join=consensus[0]&consensus[1]&consensus[2]
for f,n,w in sorted(k for k in join if k[0] in held):
    reg=sorted(grammar(w[2:]))
    no_single_e=sorted(grammar(w[2:],{k:v for k,v in vocab.items() if k!='e'}))
    print('visually_checked_held',f,n,w,','.join(map(str,reg)),','.join(map(str,no_single_e)) or '-',sep='\t')
print('distinct_consensus_keys',len(join), 'shared_token_lower_bound',join.total(),'duplicates',repr([(k,v) for k,v in join.items() if v>1]), 'held',sum(k[0] in held for k in join),'excluded_addresses_seen',len(rawall),sep='\t')
print('exact_table_matches',str(sorted(stamp.items())),sep='\t')
assert len(join)==54 and join.total()==55 and sum(k[0] in held for k in join)==4
