"""Independent constrained reading, not a decipherer. Python 3.10+ with lxml.
Pass directory holding cited IVTFFs, Ovid TEI and the two selected author HTMLs.
All resulting .tsv are UTF-8. No OCR or image rewriting used by this script.
"""
from pathlib import Path
from collections import Counter
from itertools import product
import argparse, csv, re, unicodedata
from lxml import etree, html

ap=argparse.ArgumentParser()
ap.add_argument('--zl',type=Path,required=True)
ap.add_argument('--it',type=Path,required=True)
ap.add_argument('--rf',type=Path,required=True)
ap.add_argument('--ovid',type=Path,required=True)
ap.add_argument('--plines',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
a=ap.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
here=Path(__file__).parent

def table(name, head, rows):
    with (a.out/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)

locs={}
with (here/'EDGE-LOCK.tsv').open(encoding='utf-8',newline='') as f:
    for row in csv.DictReader(f,delimiter='\t'):
        locs[row['atlas_line']]=row['role']

def word_lists(path,weak_split):
    for l in path.read_text(encoding='utf-8').splitlines():
        m=re.match(r'^<(f(?:11v|86v3)\.\d+),([^>]+)>\s*(.*)$',l)
        if m is None: continue
        ident,code,s=m.groups()
        # Keep physical figure break as a boundary, not a token.
        # Angle tags otherwise annotational; braces residual are unread unknown
        # for safety, not erased; bracket choices retain their alternatives.
        s=s.replace('<->','.')
        s=re.sub(r'<[^>]*>','',s)
        s=re.sub(r'\{[^}]*\}', '?',s)
        parts,buf,br=[],[],0
        for c in s.strip():
            if c=='[': br+=1
            if c==']': br-=1
            if br==0 and (c in '.=' or c.isspace() or (c==',' and weak_split)):
                if buf: parts.append(''.join(buf))
                buf=[]
            elif not (c==',' and br==0):
                buf.append(c)
        if buf: parts.append(''.join(buf))
        yield ident,code,parts

def readings(w):
    fields=[]
    while w:
        m=re.match(r'\[([^][\n]*)\]',w)
        if m:
            fields.append([v if re.fullmatch('[a-z-]*',v) else '?' for v in m[1].split(':')])
            w=w[m.end():]
        elif re.match(r'@[0-9]+;',w):
            fields.append(['?'])
            w=re.sub(r'^@[0-9]+;','',w,count=1)
        else:
            fields.append([w[0] if w[0] in 'abcdefghijklmnopqrstuvwxyz' else '?'])
            w=w[1:]
    if not fields: return ['']
    return [''.join(y).replace('-','') for y in product(*fields)]

def profile(parts):
    counts=Counter()
    for w in parts:
        br=readings(w)
        known=[s for s in br if re.fullmatch('[a-z]+',s)]
        exact=(len(known)==len(br) and all(s=='qo' for s in br))
        prefix=(len(known)==len(br) and all(s.startswith('qo') and len(s)>2 for s in br))
        other=(len(known)==len(br) and all('q' in s and not s.startswith('qo') for s in br))
        qlo=min(s.count('q') for s in br)
        # Finite explicit upper bound only: unknowns are separately counted,
        # not invented into q. One unread slot could be any sign.
        qhi=max(s.count('q') for s in br)
        counts.update({
          'groups':1,'certain_exact_qo':int(exact),
          'possible_exact_qo_from_stated_branches':int('qo' in known),
          'certain_longer_qo_prefix':int(prefix),'certain_q_elsewhere':int(other),
          'groups_q_lower':int(qlo>0),'groups_q_upper_stated':int(qhi>0),
          'q_signs_lower':qlo,'q_signs_upper_stated':qhi,
          'groups_open_unknown':int(any('?' in s for s in br)),
          'open_prefix_can_be_qo':int(any(len(s)==2 and all(v in ('?',ex) for v,ex in zip(s,'qo')) and '?' in s for s in br))
        })
    return counts

group_keys=['groups','certain_exact_qo','possible_exact_qo_from_stated_branches','certain_longer_qo_prefix','certain_q_elsewhere','groups_q_lower','groups_q_upper_stated','q_signs_lower','q_signs_upper_stated','groups_open_unknown','open_prefix_can_be_qo']
line_rows=[]; totals=[]
for v,file in [('ZL3b',a.zl),('IT2a',a.it),('RF1b-er',a.rf)]:
    for weak in (False,True):
        by={}
        for ident,code,parts in word_lists(file,weak):
            p=profile(parts)
            role=locs.get(ident,'same-panel-control' if ident.startswith('f86v3') else 'same-page-body-control')
            assert ident not in by
            by[ident]=(code,role,p,parts)
            head=parts[0] if parts else ''
            line_rows.append([v,int(weak),ident,code,role,head,*[p[k] for k in group_keys]])
        classes={
            'f86 4 perimeter first loci': [i for i,t in by.items() if t[1] in ['north','east','south','west']],
            'f86 32 other loci': [i for i,t in by.items() if t[1]=='same-panel-control'],
            'f11 first physical line only': [i for i,t in by.items() if t[1]=='L1'],
            'f11 other 5 physical lines': [i for i,t in by.items() if i.startswith('f11v.') and t[1] not in ['L1','L5-alt']],
            'f11 independent label alternative': [i for i,t in by.items() if t[1]=='L5-alt'],
        }
        for n,keyset in classes.items():
            p=Counter()
            head_exact=head_pref=head_q=0
            for j in keyset:
                p.update(by[j][2])
                h=profile(by[j][3][:1])
                head_exact+=h['certain_exact_qo']
                head_pref+=h['certain_longer_qo_prefix']
                head_q+=h['groups_q_lower']
            totals.append([v,int(weak),n,len(keyset),head_exact,head_pref,head_q,*[p[k] for k in group_keys]])
table('native-lines.tsv',['version','split_weak_comma','locus','ivtff_code','role','first_group',*group_keys],line_rows)
table('native-counts.tsv',['version','split_weak_comma','subset','n_lines','heads_exact_qo','heads_longer_qo','heads_q_known',*group_keys],totals)

page=html.parse(str(a.plines))
pr=[]
for id in ('210185','211244'):
    ps=page.xpath('//*[@id="comment-'+id+'"]//p')
    lines=[' '.join(p.text_content().split()) for p in ps if re.search(r'quolibet',p.text_content(),re.I)]
    assert len(lines)==1
    s=lines[0].removeprefix('Line 1: ').casefold()
    # Do not emit prose: only the fixed digraph count and published anchor position.
    pr.append([id,len(re.findall('qu',s)), len(re.findall(r'\bquolibet\b',s)), '/ separators archived' if '///' in s else '/ not used as scene separator',len(re.findall(r'\bqu[a-z]+\b',s)),len(re.findall(r'\b\w*qu\w*\b',s))])
table('public-f11-qu.tsv',['comment_id','written_qu_digraphs','exact_anchor_count','comment_separator','qu_initial_words','qu_words'],pr)

norm=lambda s:' '.join(re.findall('[a-z]+',''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))))
book=etree.parse(str(a.ovid)).xpath('//t:div[@subtype="book"][@n="11"]',namespaces={'t':'http://www.tei-c.org/ns/1.0'})[0]
verses={int(l.get('n')):norm(''.join(l.itertext())) for l in book.xpath('.//t:l',namespaces={'t':'http://www.tei-c.org/ns/1.0'})}
assert set(verses)==set(range(1,796))
scopes=[('XI-all',1,795),('XI-Ceyx-Alcyone',410,748),('XI-Aesacus',749,795),('XI-bridge-1',744,755),('XI-bridge-2',759,775)]
queries={
 'quo per lessus':('quo','per','lessus'),
 'quo per laetussum':('quo','per','laetussum'),
 'quo per laetus sum':('quo','per','laetus','sum'),
 'quo per':('quo','per'),
 'quolibet':('quolibet',),
 'lessus':('lessus',),
 'lessum':('lessum',),
 'laetussum':('laetussum',),
 'laetus sum':('laetus','sum'),
}
patterns = {
 'Ceyx-family':r'ceyx|ceyca|ceycis|ceyce',
 'Alcyone-family':r'h?alcyon(?:e|en|ae|a|es|is|em)?',
 'Aesacus-family':r'aesac(?:us|on|um|os|i|o)|esac(?:us|on|um|os|i|o)',
 'Aesaxos-exact':r'aesaxos',
 'Hesperie-family':r'h?esperi(?:e|en|ae|am)',
}
hist=[]
for label,l,r in scopes:
    tt=[]
    for i in range(l,r+1):
        tt.extend((w,i) for w in verses[i].split())
    for name,q in queries.items():
        n=len(q)
        hits=[str(tt[i][1]) + (('–'+str(tt[i+n-1][1])) if tt[i][1]!=tt[i+n-1][1] else '') for i in range(len(tt)-n+1) if tuple(x[0] for x in tt[i:i+n])==q]
        hist.append([label,l,r,r-l+1,len(tt),name,len(hits),' '.join(hits)])
    for name,p in patterns.items():
        hits=[f'{line}:{w}' for w,line in tt if re.fullmatch(p,w)]
        hist.append([label,l,r,r-l+1,len(tt),name,len(hits),' '.join(hits)])
table('ovid-xi-counts.tsv',['scope','line_from','line_to','verses','word_tokens','pattern','hits','hit_locations_or_forms'],hist)
