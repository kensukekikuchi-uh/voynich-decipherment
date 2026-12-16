#!/usr/bin/env python3
"""Check archived input bytes, distinguish an indexed extract from the unavailable PDF."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

orig, inp, editions, yale, out = map(Path,sys.argv[1:6])
qa = {'QAC 102:5:5':'qac-102-5-5.html','QAC 109:6:2':'qac-109-6-2.html',
      'QAC 109:6:4':'qac-109-6-4.html','QAC 102:3 versus :5':'qac-102-particles.html'}
m = {k:inp/v for k,v in qa.items()}
m.update({'author-index.txt':inp/'author-index.txt','direct-request wall':inp/'Plet9424.pdf',
          'Yale f1r d02e':yale/'f1r.jpg','Yale f114v 159d':yale/'f114v.jpg',
          'Ibn Ājurrūm Grammar 1592':inp/'ajur1592.pdf','Ibn Ājurrūm electronic edition':inp/'ajur.html'})
for v in ('RF1a-n','RF1b-er','ZL3b-n','IT2a-n','VT0e-n'):
    m[v+'.txt'] = (inp if v=='RF1a-n' else editions)/(v+'.txt')
with (orig/'SOURCES.tsv').open(encoding='utf-8',newline='') as q:
    rows=list(csv.DictReader(q,delimiter='\t'))
with out.open('w',encoding='utf-8',newline='') as q:
    w=csv.writer(q,delimiter='\t',lineterminator='\n')
    w.writerow(('id','R77_recorded_SHA256','observed_SHA256','status','original_listing'))
    for r in rows:
        ident=r['id']; expected=r['sha256']
        if ident not in m:
            assert expected=='NA'
            status='public-index-text-only-no-original-PDF'
            actual='NA'
        else:
            raw=m[ident].read_bytes(); actual=sha256(raw).hexdigest()
            if ident=='VT0e-n.txt':
                assert len(expected)==61
                assert actual=='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'
                assert raw.startswith(b'#=IVTFF EvaT 2.0 D 4')
                status='original-hash-typographical-omission-corrected-in-audit'
            elif ident=='direct-request wall':
                assert actual==expected and not raw.startswith(b'%PDF-') and b'not logged in' in raw
                status='exact-HTML-not-PDF'
            else:
                assert actual==expected,(ident,expected,actual)
                status='exact-derived-index' if ident=='author-index.txt' else 'exact'
                if ident=='Ibn Ājurrūm Grammar 1592':
                    assert raw.startswith(b'%PDF-')
        w.writerow([ident,expected,actual,status,r['location']])
