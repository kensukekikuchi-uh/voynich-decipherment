#!/usr/bin/env python3
"""Independent relationships; frozen sources only, do not reprint the supplied excerpts."""
from collections import Counter
from itertools import product
from pathlib import Path
import csv,hashlib,json,re,sys,unicodedata as ud,xml.etree.ElementTree as ET
from lxml import html
orig,inp,lib=map(Path,sys.argv[1:4])
mm={}
for row in csv.DictReader((orig/'SOURCES.tsv').open(),delimiter='\t'):
    n,d=row['file'],row['sha256_observed_bytes']
    if not re.fullmatch('[a-f0-9]{64}',d):continue
    p=(lib if n.endswith('.txt') else inp)/n
    v=hashlib.sha256(p.read_bytes()).hexdigest()
    assert v==d,(n,v)
    mm[n]=v
RE='^<f(11v|86v3)\\.(\\d+),([^>]+)>[ \\t]*(.*)$'
P={'ZL':lib/'ZL3b-n.txt','IT':lib/'calendar/IT2a-n.txt','RF':lib/'calendar/RF1b-er.txt'}
E={'north':1,'east':23,'south':29,'west':9}
def tokenize(s,weak,angle=('->','~>')):
    # Span boundaries are recognized before removing editorial annotations.
    for part in re.split(r'<(?:-|~)>',s) if '~>' in angle else re.split(r'<->',s):
        part=re.sub('<[^>]*>','',part)
        part=re.sub(r'\{[^}]*\}','?',part)
        def expand(v):
            if v is None or not v: return ('',)
            atoms=re.findall(r'\[[^\[\]]*\]|@[0-9]+;|.',v)
            rows=[]
            for a in atoms:
                if a.startswith('[') and a.endswith(']'):
                    rows.append(tuple(h if re.fullmatch('[a-z-]*',h) else '?' for h in a[1:-1].split(':')))
                elif re.fullmatch('[a-z]',a):rows.append((a,))
                else:rows.append(('?',))
            return tuple(''.join(w).replace('-','') for w in product(*rows))
        for w in re.findall(r'(?:\[[^\]]*\]|[^\[\].=,\s]|'+ (r'(?!)' if weak else r',')+r')+',part):
            w=re.sub(r'\[[^\]]*\]|,',lambda m: '' if m[0]==',' else m[0],w)
            if w:yield expand(w)
def flags(ws):
    rows=[]
    for w in ws:
        rows.append([len(w),all(z=='qo' for z in w),'qo' in w,
          all(re.fullmatch('qo[a-z]+',z) for z in w), min(z.count('q') for z in w), max(z.count('q') for z in w),
          any('?' in z for z in w)])
    return {'n':len(rows),'wholeCertain':sum(w[1] for w in rows),
        'wholeAllowed':sum(w[2] for w in rows),'longqo':sum(w[3] for w in rows),
        'qGroups':sum(w[4]>0 for w in rows),'qMin':sum(w[4] for w in rows),
        'qMaxStated':sum(w[5] for w in rows),'undecidedGroups':sum(w[6] for w in rows)}
NATIVE={}; TRANSFER={}
for name,f in P.items():
    F={}
    for l in f.read_text().splitlines():
        m=re.match(RE,l)
        if m:
            a,n,c,s=m.groups();F.setdefault(a,{})[int(n)]=(c,s)
    N={}; Q={}
    for weak in (False,True):
        rows={a:{i:list(tokenize(s,weak)) for i,(c,s)in G.items()} for a,G in F.items()}
        edge=rows['86v3']; text=rows['11v']; f11=F['11v']
        def merge(j,subset):return flags([t for i in subset for t in j[i]])
        D={k:{'line':n,'head':edge[n][0][0],'counts':flags(edge[n])} for k,n in E.items()}
        e_all=merge(edge,E.values())
        other=merge(edge,[i for i in edge if i not in E.values()])
        both=merge(edge,list(edge))
        qs=[D[k]['counts']['longqo']for k in E]
        e_cross=sum(qs[i]*qs[j] for i in range(4) for j in range(i+1,4))
        standalone_controls=[i for i in edge if flags(edge[i])['wholeAllowed']>0]
        controls={}
        for n,z in text.items():
            if re.match(r'.P',f11[n][0]) and n!=1:
                c,s=f11[n]; split=re.split(r'<[-~]>',s); M=flags(z); nodes=list(tokenize(split[0],weak))
                controls[n]={'q_all':M['qMin'],'starts_and_ends_with_q':[flags(nodes[:1])['qMin'],flags(nodes[-1:])['qMin']],
                    'split':len(split)>1}
        u1,v1=re.split(r'<[-~]>',f11[1][1]); l1=list(tokenize(u1,weak)); r1=list(tokenize(v1,weak))
        if len(l1)!=4:raise AssertionError(l1)
        Q[str(weak)]={'first_line_native_width':[len(l1),len(r1)], 'anchor_equals_left_final_native_word':'qoty' in l1[-1],
                     'one_q_before_split_and_none_after':(flags(l1)['qMin'],flags(r1)['qMin']),
                     'other_lines_with_1_q':[n for n,k in controls.items() if k['q_all']==1],
                     'other_lines_with_1_q_immediately_before_split':[n for n,k in controls.items()if k['q_all']==1 and k['split'] and k['starts_and_ends_with_q'][1]==1],
                     'all_other_5_body_lines':[list(k.values()) for n,k in controls.items()],
                     'first_of_L5':text[6][0][0], 'apparent_L5_ivt_label':('dd'in text[5][0])if 5 in text else None}
        N[str(weak)]={'edges':D,'edges_all':e_all,'panel_other':other,'panel_all':both,
                     'same_panel_possible_single_qo_at':standalone_controls, 'loose_qo_prefix_pairs_distinct_edges_unordered':e_cross,
                     'n_primary_edges':len(D),'n_other_lines':len(edge)-len(D)}
        # Test the older script's explicit closure against allowing <~> as its own figure boundary:
        N[str(weak)]['figure_tilde_records']={a:sum('<~>' in s for _,s in G.values())for a,G in F.items()}
    NATIVE[name]=N;TRANSFER[name]=Q

# Author's unexpanded whitespace-unit counter; /// explicitly typed only in second comment.
A=html.parse(str(inp/'pprimary.html'))
one={}
for c in ('210185','211244'):
    L=A.xpath('//*[@id="comment-'+c+'"]//p')
    line=next(' '.join(p.text_content().split()) for p in L if re.search(r'\bquolibet\b',p.text_content(),re.I))
    halves=line.split('///'); pre=halves[0].removeprefix('Line 1: ')
    one[c]={'whole_similar_digraphs': len(re.findall('qu',line.lower())), 'separators': len(halves)-1,
            'explicit_position_immediately_before_slash':len(halves)>1 and pre.split()[-1].lower()=='quolibet',
            'whitespace_counts':[len(h.split())for h in halves] if len(halves)==2 else None}

# Count from standard-library XML (parser never fetches referenced documents).
T=ET.parse(inp/'ovid.xml')
books=[d for d in T.iter() if d.tag.endswith('}div') and (d.attrib.get('subtype'),d.attrib.get('n'))==('book','11')]
assert len(books)==1
lines={}
clean_lines={}
other=Counter()
deletions={}
def without_del(e):
    if e.tag.endswith('}del'):return ''
    return (e.text or '')+''.join(without_del(c)+(c.tail or '') for c in e)
def asc(s):
    w=''.join(x for x in ud.normalize('NFKD',s.casefold()) if ud.category(x)!='Mn')
    return tuple(re.findall('[a-z]+',w))
for e in books[0].iter():
    if e.tag.endswith('}l'):
        index=int(e.get('n'))
        assert index not in lines
        lines[index]=asc(''.join(e.itertext()))
        clean_lines[index]=asc(without_del(e))
        if lines[index]!=clean_lines[index]:deletions[index]=[len(lines[index]),len(clean_lines[index])]
        other.update(x.tag for x in e.iter() if x is not e)
assert list(lines)==list(range(1,796))
scopes=[(1,795),(410,748),(749,795),(744,755),(759,775)]
targets=['quo per lessus','quo per laetussum','quo per laetus sum','quo per','laetus sum','aesaxos']
pats={'Ceyx':r'ceyx|ceyca|ceycis|ceyce','Alcyone':r'h?alcyon(?:e|en|ae|a|es|is|em)?',
      'Aesacus':r'aesac(?:us|on|um|os|i|o)|esac(?:us|on|um|os|i|o)','Hesperie':r'h?esperi(?:e|en|ae|am)'}
def hist(src):
    H={}
    for lo,hi in scopes:
        ix=[(n,w)for n in range(lo,hi+1)for w in src[n]]
        words=' '+' '.join(w for n,w in ix)+' '
        H[f'{lo}-{hi}']={'verses':hi-lo+1,'words':len(ix), 'phrase_hits':{q:len(re.findall(r'(?= '+re.escape(q)+' )',words))for q in targets},
                     'profiles':{k:[[n,w] for n,w in ix if re.fullmatch(z,w)] for k,z in pats.items()},
                     'other_links_to_trachis':[n for n,w in ix if w.startswith('trachin')]}
    return H
print(json.dumps({'source_records_hashed':len(mm),'native':NATIVE,'anchor_positional_sensitivity':TRANSFER,
                  'printed_comment_shape':one,'OVID_XI':hist(lines),'OVID_XI_without_EDITORIAL_DEL':hist(clean_lines), 'editorial_deleted_loci_token_counts_before_after':deletions, 'TEI_inline_by_xml_tag':dict(other)},ensure_ascii=False,sort_keys=True,indent=2))

