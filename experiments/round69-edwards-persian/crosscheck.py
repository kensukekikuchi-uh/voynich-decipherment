"""Narrow alternate pipeline for the two flagged scalar claims; imports no check.py."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json, re, sqlite3, unicodedata

Q=Path(__file__).resolve().parent
P=ArgumentParser()
P.add_argument('transcripts',type=Path)
P.add_argument('--jami',required=True,type=Path)
A=P.parse_args()
J=json.loads((Q/'RESULT.json').read_text())

files=tuple(zip(('GC','IT','RF','ZL'),
                ('calendar/GC2a-n.txt','calendar/IT2a-n.txt','calendar/RF1b-e.txt','ZL3b-n.txt')))
for name,rel in files:
    left,right=('4oh','ae') if name=='GC' else ('qok','al')
    for how in ('strict','split','join'):
        c=Counter()
        for raw in (A.transcripts/rel).read_text().splitlines():
            if not(re.match(r'<f(?:\d+)[rv]\d*\.\d+,[^>]?P0>\s',raw) or
                   re.match(r'<fRos\.\d+,[^>]?P0>\s',raw)):
                continue
            s=raw.partition('>')[2].strip()
            assert '\0' not in s
            s=s.replace('<->','\0').replace('<~>','\0')
            s=re.sub(r'<[^>]*>','',s)
            for pattern in (r'@\d{3};',r'&[A-Za-z0-9]+;?',r'\[[^\]]*\]',r'\{[^}]*\}'):
                s=re.sub(pattern,'!',s)
            if how=='split':s=s.replace(',','.')
            if how=='join':s=s.replace(',','')
            for text in s.split('\0'):
                bits=tuple(x.strip() for x in text.split('.') if x.strip())
                c['positions']+=len(bits);c['joined']+=bits.count(left+right)
                bs=list(zip(bits[:-1],bits[1:]))
                c['split_pair']+=bs.count((left,right))
                c['reverse_pair']+=bs.count((right,left))
        target=J['voynich'][name]['forms']['all_P0'][how]['summary']
        for key in (*c,):assert c[key]==target[key],(name,how,key,c[key],target[key])
        print(name, how, dict(sorted(c.items())))

sql="""
WITH RECURSIVE books(root, cat) AS (
  SELECT id, id FROM cat WHERE id BETWEEN 287 AND 293
  UNION ALL SELECT books.root, cat.id FROM books JOIN cat ON cat.parent_id=books.cat
)
SELECT root, v.text FROM books JOIN poem p ON p.cat_id=books.cat
JOIN verse v ON v.poem_id=p.id WHERE v.position=0 OR v.position=1
"""
def tokens(s):
    out=[]; token=[]
    for ch in unicodedata.normalize('NFC',s):
        if ch=='\u0640' or ch=='\u200d' or unicodedata.combining(ch):continue
        ch={'ي':'ی','ى':'ی','ك':'ک'}.get(ch,ch)
        if '\u0621'<=ch<='\u063a' or '\u0641'<=ch<='\u064a' or ch in 'گپچژکۀی':
            token.append(ch)
        elif token:
            out.append(''.join(token));token=[]
    if token:out.append(''.join(token))
    return out

c=Counter()
db=sqlite3.connect(A.jami.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
for book,s in db.execute(sql):
    z=tokens(s)
    c[book,'hemistichs']+=1;c[book,'tokens']+=len(z)
    for a,b in zip(z[:-1],z[1:]):
        if a=='بی' and b=='تو':c[book,'split']+=1
        if a=='تو' and b=='بی':c[book,'reverse']+=1
    c[book,'joined']+=sum(a=='بیتو' for a in z)
for b in range(287,294):
    expected=J['jami']['output']['books'][f'haft-{b-286}']
    assert all(c[b,k]==n for k,n in expected.items()),(b,expected,c)
print('Jami 7 book rows matched')
