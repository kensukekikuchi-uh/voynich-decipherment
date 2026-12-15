#!/usr/bin/env python3
"""Independent token positions, literal excerpts, and additional claims in the same DOI record."""
import argparse,collections,hashlib,itertools,json,re
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('source_dir',type=Path);p.add_argument('repo',type=Path);a=p.parse_args()
PINS={
'doi-18307882.json':'51a96387370813146f855797707e67bc083c7950e4110c609386feb0e5e33b51',
'doi-18307880.json':'b564246a20d2b35965ac54b4c1e4e85b20bec3eb6ccf3183b8ddc3d3c416bbad',
'doi-18307160.json':'26226623033dba368966587cd5740e0ed4157fccb66f23f72cb6a60f25c2f535',
'yale-f18r-text.jpg':'8460bfe6df92a976fbb11b18ecb3d7489f94ed2569c4d3d33249a580e2e64791',
'yale-f67v2-2.jpg':'196ed98e28d498d89031116f3641698f16527325806fc18fb635029fa3f061ec',
}
for f,d in PINS.items():assert hashlib.sha256((a.source_dir/f).read_bytes()).hexdigest()==d
vocab=lambda n:json.loads((a.source_dir/f'doi-{n}.json').read_text())['data']['attributes']['descriptions'][0]['description']
primary=vocab(18307882); alt=vocab(18307880); long=vocab(18307160)
versions={
'ZL3b':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT2a':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
}
leaves={'herbal':{'f21r','f21v','f49r','f49v'},'bathing':{'f77r','f77v','f84r','f84v'},'stars':{'f106r','f106v','f113r','f113v'}}

def read_list(face):
    m=re.search(r'Exemple complet[^\n]+\b'+face+r'\n(.+?)(?=\n\s*\n\d+[.]\s|\Z)',primary,re.S)
    l=next(s.strip()for s in m[1].splitlines()if re.search(r'[a-z] – [a-z]',s))
    q=re.findall(r'[a-z]+',l.removeprefix('Mots dominants identifiés').removeprefix('Mots dominants').strip())
    assert len(q)==6
    return q

def example_rows(text):
    ans=[]
    ls=[k.strip()for k in text.splitlines() if k.strip()]
    for i,v in enumerate(ls[:-1]):
        m=re.match(r'^(?:Exemple [pP]age|Page) (f\d+[rv])\b',v)
        if m and re.fullmatch('[a-z]+(?: [a-z]+){4,}',ls[i+1]):
            face=m[1]; row=tuple(ls[i+1].split()); ans.append((face,row))
    return ans

MAIN={k:read_list(k)for k in ('f18r','f67v')}
seqs=example_rows(long)
# The additional source entries are looked up, not asserted to be consecutive citations.
req=[]
for f, row in seqs:
    if f in ('f18r','f1r','f67v','f51r') and (f,row)not in req:req.append((f,row))
assert [(f,len(t))for f,t in req]==[('f18r',11),('f67v',7),('f1r',11),('f51r',7),('f67v',10)]
assert req[0][1]==req[2][1] and req[1][1]==req[3][1]
assert "otararain\norbite extérieure\nCosmologie\nf52r"in long

PFX=re.compile(r'^(f\d+[rv])'); W=re.compile(r'\A[a-z]+\Z')
def parse(p,digest,commas=True):
    data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==digest
    rows=[]
    for l in data.decode('latin1').splitlines():
        h,j,s=l.partition('>')
        mm=re.fullmatch(r'<(f\d+[rv]\d*)\.(\d+),.([A-Z].)',h)
        if not j or not mm:continue
        f,i,k=mm.groups();i=int(i)
        end='<$>'in s
        en=end and bool(re.sub(r'<[^>]*>','',s.rsplit('<$>',1)[-1]).strip('. ,'))
        breaker=s.count('<~>')
        s=s.strip().replace('<->','|').replace('<~>','|')
        s=re.sub(r'<[^>]*>','',s)
        sep=r'[.,]'if commas else r'\.'
        cell=lambda g:g if W.fullmatch(g)else None
        seg=[[cell(u)for u in re.split(sep,x.strip(' .'))if u]for x in s.split('|') if x.strip(' .')]
        rows.append((f,i,k,end,en,breaker,seg))
    return rows

def canvas(f):return PFX.match(f)[1]
def hits(rows,word):return [(f,line,i+1,j+1)for f,line,_,_,_,_,ss in rows for i,t in enumerate(ss)for j,x in enumerate(t)if x==word]
def literal(rows,faces,w):return [z for z in hits(rows,w)if canvas(z[0])in faces]

def tally(rows,fs):
    stats=collections.defaultdict(lambda:[0,0]);lines=endlines=single=unc_end=0
    for f,line,k,e,_,_,ss in rows:
        if k!='P0'or f not in fs:continue
        lines+=1;endlines+=e; rr=list(itertools.chain.from_iterable(ss))
        if len(rr)<2:single+=1;continue
        if rr[-1] is None:unc_end+=1
        choices={'first':[rr[0]],'interior':rr[1:-1],'last':[rr[-1]],'p_end_last'if e else'other_last':[rr[-1]]}
        for a,b in choices.items():
            for x in b:
                if x is not None:stats[a][1]+=1;stats[a][0]+=x=='daiin'
    for k in ('first','interior','last','p_end_last','other_last'):stats[k]
    return {'daiin_counts_and_eligible_slots':dict(stats),'P0_physical_lines':lines,
            'P0_paragraph_end_marks':endlines,'P0_singleton_excluded':single,'unrecognizable_last_group':unc_end}

def span(stream,q):
    n=len(q)
    for k in range(n,0,-1):
        keys=[tuple(q[i:i+k])for i in range(n-k+1)]; S={tuple(stream[i:i+k])for i in range(len(stream)-k+1)}
        if any(x in S for x in keys):return k
    return 0

def excerpt_stats(rows,face,q):
    a=[]; panels=collections.defaultdict(list)
    for f,n,k,_,_,_,ss in rows:
        if canvas(f)!=face:continue
        for seg,words in enumerate(ss,1):
            ln=span(words,q)
            if ln:a.append((ln,f,n,seg))
            # Deliberately generous sensitivity: concatenate rows and even discontinuous sublines
            # in transcription file order, but never cross to another physical panel.
            panels[f]+=words
    return {'named_face':face,'sample_length':len(q),'number_of_individual_sample_positions_attested':sum(bool(literal(rows,{face},w))for w in q),
        'exact_line_matches':[[f,i,j]for n,f,i,j in a if n==len(q)],'longest_exact_same_subline':max([0]+[v[0]for v in a]),
        'longest_even_allowing_panelwise_line_crossing':max([0]+[span(ss,q)for ss in panels.values()])}

r={'editions':{},'source_checks':{'same_11_example_used_for_f18r_and_f1r':req[0][1]==req[2][1],
   'same_7_example_used_for_f67v_and_f51r':req[1][1]==req[3][1],
   'other_explicit_f67v_sequence_has_10_terms_and_mentions_otararain':len(req[-1][1])==10 and 'otararain'in req[-1][1],
   'additional_otararain_page_52r_recorded_with_orbite_exterieure':True}}
for v,(fn,h) in versions.items():
    m={}
    for split in (False,True):
        rows=parse(a.repo/fn,h,split); key='comma_as_space'if split else'strict'
        scope=set.union(*leaves.values())|{'f18r','f1r','f51r','f52r','f67v'}
        q={
            'named_6_word_examples':{f:{w:literal(rows,{f},w)for w in ls}for f,ls in MAIN.items()},
            'ordered_samples_in_author_record':{'%s-%d'%(f,len(seq)):excerpt_stats(rows,f,seq)for f,seq in req},
            'whole_manuscript_otararain':hits(rows,'otararain'),
            'otararain_f52r':literal(rows,{'f52r'},'otararain'),
            'memos_in_scope':{'drawing_separator_tilde_rows':[(f,n)for f,n,_,_,_,b,_ in rows if b and canvas(f)in scope],
              'nonfinal_paragraph_end_tags':[(f,n)for f,n,_,_,x,_,_ in rows if x and canvas(f)in scope]},
            'declared_12_panel_position_comparisons':tally(rows,set.union(*leaves.values())),
            'declared_per_section':{k:tally(rows,v)for k,v in leaves.items()},
        }
        m[key]=q
    r['editions'][v]=m
print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2))
