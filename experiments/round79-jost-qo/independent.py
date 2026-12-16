#!/usr/bin/env python3
"""Independent strict-dot recheck without importing the main parser."""
import csv,re,sys
from pathlib import Path
P,R=map(Path,sys.argv[1:])
held=set('f24v f37v f54r f81v f87r f100v f105v f113v'.split())
rows=list(csv.DictReader((R/'LENGTH-SUMMARY.tsv').open(), delimiter='\t'))
res=[]
for e in ('ZL3b-n','IT2a-n','VT0e-n'):
    doc={}
    for t in (P/(e+'.txt')).read_text(encoding='utf-8-sig').splitlines():
        t=t.lstrip()
        if not t.startswith('<f'):
            continue
        key,_,b=t.partition('>')
        address,comma,cl=key[1:].partition(',')
        f,period,n=address.partition('.')
        if cl.strip()[-2:]!='P0' or not (comma and period and n.isdigit() and re.fullmatch(r'f[0-9]+[rv][0-9]?',f)):
            continue
        b=''.join(b.split())
        b=re.sub(r'<!.*?>|<@H=.*?>|<%>|<\$>','',b)
        assert (f,n) not in doc
        doc[f,n]=b.replace('<->','.').replace('<~>','.').replace('=','.')
    for scope in ('all','held'):
        accepted=[z for (f,n),b in doc.items() if scope=='all' or f in held for z in b.split('.')
                  if z and all('a'<=k<='z' for k in z)]
        q=[a for a in accepted if a.startswith('qo') and len(a)>2]
        old=next(x for x in rows if x['edition']==e and x['prefix']=='qo'
                 and x['folio_scope']==scope and x['weak_scope']=='0' and x['count_units']=='raw')
        actual=[len(accepted),len(q), sum(len(a)>=8 for a in q),sum(len(a) in (8,9) for a in q)]
        expected=[int(old[k]) for k in ('accepted','prefix_tokens','total_ge8','crossing_threshold')]
        assert actual==expected,(scope,e,actual,expected)
        assert 'qoch' not in q and 'qochchshy' not in q and 'ochchshy' not in accepted
        res.append((e,scope,*actual))
print('edition\tscope\taccepted\tqo\tge8\tmust_cross_surface')
for row in res:
    print(*row,sep='\t')
