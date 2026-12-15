"""Original region/word-role counts and separately frozen Persian-literary sample.
Offline, standard library, no source texts emitted. Does not claim a decipherment.
"""
import argparse
from collections import Counter,defaultdict
import csv
import hashlib
import itertools
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
import zipfile

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--transcriptions',type=Path,required=True)
p.add_argument('--corpus',type=Path,required=True)
p.add_argument('--archive',type=Path,help='Optional fixed original Ganjoor archive')
p.add_argument('--frozen',default=Path('../round69-edwards-persian'),type=Path)
A=p.parse_args()

H=lambda b:hashlib.sha256(b).hexdigest()
manifest=A.frozen/'SHA256SUMS'
assert H(manifest.read_bytes())=='20f5b8bc98bcc9435c134018699153a95f2941136a50805257ab589fcaf80205'
for ln in manifest.read_text().splitlines():
    h,fn=ln.split(None,1); assert H((A.frozen/fn).read_bytes())==h
meta={}
with (A.frozen/'SOURCES.tsv').open(encoding='utf8') as stream:
    meta={x['name']:x['sha256_or_availability'] for x in csv.DictReader(stream,delimiter='\t')}
exp=json.loads((A.frozen/'RESULT.json').read_text())

paths={'GC':('calendar/GC2a-n.txt','GC2a-n'),'IT':('calendar/IT2a-n.txt','IT2a-n'),
       'ZL':('ZL3b-n.txt','ZL3b-n'),'RF':('calendar/RF1b-e.txt','RF1b-e')}
defs={'GC':('4oh','ae'),'IT':('qok','al'),'ZL':('qok','al'),'RF':('qok','al')}
meta_wait=re.compile(r'f(?:[0-9]+[rv][0-9]*|Ros)')
def data_formats(raw, how):
    # Empty separators are not tokens. An unknown atom is a token blocker,
    # never made invisible before testing a pair.
    for frag in re.split(r'<[-~]>',raw):
        for marker in re.findall(r'<[^>]*>',frag):
            frag=frag.replace(marker,'')
        frag=re.sub(r'@\d{3};|&[A-Za-z0-9]+;?|\[[^\]]*\]|\{[^}]*\}','!',frag)
        if how=='split':delimit=r'[.,]'
        elif how=='join':
            frag=frag.replace(',','')
            delimit=r'\.'
        else:delimit=r'\.'
        yield tuple(x for x in re.split(delimit,frag) if x)
def records(data):
    for ln in data.decode('utf8').splitlines():
        if not ln.startswith('<f'):continue
        head,sep,raw=ln[1:].partition('>')
        if not sep or ',' not in head:continue
        tag,qual=head.split(',',1)
        face,mid,i=tag.partition('.')
        if not meta_wait.fullmatch(face) or not mid or not i.isdigit() or not qual[1:]:continue
        m=re.match(r'f([0-9]+)',face)
        yield face,int(i),qual[1:],int(m[1]) if m else 1000,raw.lstrip()

def summary(rows,mode,left,right):
    # These summarize locations, not equivalent independent trials.
    out=Counter();later=None;retro=None
    near=[]
    known=lambda g:re.fullmatch(r'[A-Za-z0-9]+',g) is not None
    whole=left+right
    for face,i,role,u,raw in rows:
        for sentence in data_formats(raw,mode):
            out['positions']+=len(sentence)
            for j,a in enumerate(sentence):
                out['readable']+=known(a)
                out['joined']+=a==whole
                out['starts_lhs_all']+=a.startswith(left)
                out['starts_joined']+=a.startswith(whole)
                out['contains_joined']+=whole in a
                out['prefix_word']+=a==left
                out['rhs_word']+=a==right
                if a==whole and u>80 and later is None:
                    later=[face,i,j+1]
            for j,(a,b) in enumerate(zip(sentence,sentence[1:])):
                if a==left:
                    out['prefix_next_opportunities']+=1
                    out['prefix_next_readable']+=known(b)
                if (a,b)==(left,right):out['split_pair']+=1
                if (a,b)==(right,left):
                    out['reverse_pair']+=1
                    retro=retro or [face,i,j+1]
    return out,later,retro

V={}
for k,(p,name) in paths.items():
    raw=(A.transcriptions/p).read_bytes()
    assert H(raw)==meta[name], k
    rows=list(records(raw))
    sub={s:[r for r in rows if pred(r)] for s,pred in {
        'all_P0':lambda r:r[2]=='P0',
        'early_1_57_P0':lambda r:r[2]=='P0' and r[3]<=57,
        'water_75_84_excluding_80_P0':lambda r:r[2]=='P0' and 75<=r[3]<=84 and r[3]!=80,
        'outside_1_57_and_75_84_P0':lambda r:r[2]=='P0' and r[3]>57 and not 75<=r[3]<=84,
        'other_registers':lambda r:r[2]!='P0',
        'f80v_only':lambda r:r[2]=='P0' and r[0]=='f80v',
        'f80_both':lambda r:r[2]=='P0' and r[3]==80}.items()}
    left,right=defs[k]
    out={}
    for scope,loci in sub.items():
        sample={}
        for mode in ('strict','split','join'):
            counts,later,rev=summary(loci,mode,left,right)
            sample[mode]={**counts,'first_joined_after_f80':later,'first_reversed':rev}
            if scope=='f80_both':continue
            old=exp['voynich'][k]['forms'][scope][mode]
            assert all(counts[key]==n for key,n in old['summary'].items()),(k,scope,mode,counts,old['summary'])
            if scope=='all_P0':
                got=old['first_after_f80']['joined']
                assert later==['f81r',21,2]==[got['locus'].split('.')[0],int(got['locus'].split('.')[1]),got['ordinal_in_fragment']]
                assert not counts['split_pair']
        out[scope]=sample
    ordinal={}
    for pp,x in [('f80v',22),('f81r',21)]:
        a=[z for z in sub['all_P0'] if z[0]==pp]
        j=next(i for i,v in enumerate(a,1) if v[1]==x)
        assert j==x
        first=list(data_formats(a[j-1][-1],'strict'))[0]
        assert first[1]==left+right
        ordinal[pp]=[j,list(first[:2])]
    assert sum(out[s]['strict']['positions'] for s in ('early_1_57_P0','water_75_84_excluding_80_P0','outside_1_57_and_75_84_P0','f80_both'))==out['all_P0']['strict']['positions']
    V[k]={'counts':out,'ordinal_at_both_faces':ordinal}
assert V['GC']['counts']['f80_both']['strict']['positions']==820 and V['GC']['counts']['f80_both']['strict']['joined']==18

bs=A.corpus.read_bytes()
assert H(bs)==meta['Jami-Ganjoor-sqlite']
if A.archive:
    assert H(A.archive.read_bytes())==meta['Jami-Ganjoor-zip']
    with zipfile.ZipFile(A.archive) as z:
        assert z.namelist()==['jami.gdb'] and z.read('jami.gdb')==bs
        assert z.getinfo('jami.gdb').date_time[:3]==(2017,3,18)
q=sqlite3.connect(A.corpus.resolve().as_uri()+'?immutable=1&mode=ro',uri=True)
q.execute('PRAGMA query_only=ON')
q.execute('PRAGMA temp_store=MEMORY')
def tokens(s):
    # Distinguish NFC, directional joining, vowel marks, punctuation
    # and actual Persian/Arabic-letter membership within one hemistich.
    book=[]
    for u in unicodedata.normalize('NFC',s):
        if u in ('\u200d','\u0640') or unicodedata.combining(u):continue
        v={'ي':'ی','ى':'ی','ك':'ک'}.get(u,u)
        book.append(v if '\u0621'<=v<='\u063a' or '\u0641'<=v<='\u064a' or v in 'گپچژکۀی' else ' ')
    return ''.join(book).split()
body_query="""
WITH RECURSIVE branch(book,node) AS (
 SELECT id,id FROM cat WHERE parent_id=286 AND id BETWEEN 287 AND 293
 UNION ALL SELECT branch.book,c.id FROM branch JOIN cat AS c ON c.parent_id=branch.node
)
SELECT b.book,p.id,v.vorder,v.position,v.text
 FROM branch b JOIN poem p ON p.cat_id=b.node JOIN verse v ON v.poem_id =p.id
 WHERE v.position IN (0,1)
"""
tot=defaultdict(Counter)
texts={}
pool=[]
for b,pid,row,side,text in q.execute(body_query):
    assert (pid,row) not in texts
    texts[pid,row]=(side,text)
    ts=tokens(text)
    pseq=list(zip(ts,ts[1:]))
    stat=tot[b];stat['hemistichs']+=1;stat['tokens']+=len(ts)
    stat['split']+=pseq.count(('بی','تو'))
    stat['reverse']+=pseq.count(('تو','بی'))
    stat['joined']+=ts.count('بیتو')
    if ('بی','تو') in pseq:
        # Also check if the same literal has original ordinary spaces.
        literal=re.findall(r'(?:^|\s)بی تو(?=\s|$)',text)
        if literal:stat['split_has_original_literal_spaces']+=1
        pool.append((H(f'{pid}:{row}'.encode()),pid,row,b,side))
allcount=Counter()
for b,n in tot.items():
    x=exp['jami']['output']['books'][f'haft-{b-286}']
    assert all(n[k]==v for k,v in x.items()),b
    allcount.update(n)
assert (allcount['hemistichs'],allcount['tokens'],allcount['split'],allcount['reverse'],allcount['joined'])==(44566,261577,16,13,0)
taken=Counter();sel=[]; pairs=set();selected_pairs=set()
for h,pid,n,b,side in sorted(pool):
    pairs.add((pid,n if side==0 else n-1))
    if len(sel)==12 or taken[b]>=4:continue
    taken[b]+=1
    follow=n+(1 if side==0 else -1)
    other=texts.get((pid,follow))
    assert other and other[0]!=side
    selected_pairs.add((pid,n if side==0 else n-1))
    sel.append({'book':b,'poem':pid,'verse':n,'aside_verse':follow,'side':side,'sort_sha':h,
                'body_sha':H(texts[pid,n][1].encode()),'aside_sha':H(other[1].encode())})
for now,old in zip(sel,exp['jami']['output']['sample'],strict=True):
    assert now['book']==286+int(old['book'].rsplit('-',1)[1])
    assert [now[k] for k in ('poem','verse','side','body_sha')]==[old['row'][k] for k in ('poem','verse','position','text_sha256')]
    assert [now['aside_verse'],now['aside_sha'],now['sort_sha']]==[old['companion']['verse'],old['companion']['text_sha256'],old['selection']]

output={'transcriptions':V,'Jami':{'books':tot,'total':allcount,'matched_couplets':len(pairs),
                                    'sampled_couplets':len(selected_pairs),'matched_half_lines':len(pool),'sample':sel}}
print(json.dumps(output,ensure_ascii=False,indent=2,sort_keys=True))
