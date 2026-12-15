#!/usr/bin/env python3
"""R73: primary excerpt/transliteration position comparison; no plaintext decoder."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain, product
from pathlib import Path
import argparse
import csv
import re
import unicodedata as ud

from lxml import html

LEAVES = ('f2v', 'f3v', 'f4v', 'f5v', 'f6v')
MARKERS = ('9', '19')
ROW = re.compile(r'^<([^,.>]+)\.(\d+),([^>]+)>\s+(.*)$')
ATOM = re.compile(r'@\d+;|[^\s]')


def corpus(path):
    out = defaultdict(dict)
    for raw in path.read_text().splitlines():
        if (m := ROW.match(raw)):
            face, no, kind, line = m.groups()
            no = int(no)
            if kind[-2:] in {'P0','Pt'}:
                assert no not in out[face]
                out[face][no] = (kind[-2:], line)
    return out


def native_tokens(line, commas):
    # Figure gap and line gap remain group boundaries. No special marker decoding.
    line = line.replace('<->',' ').replace('<~>',' ')
    line = re.sub(r'<[^>]*>', '', line)
    line = line.replace(',', ' ' if commas else '')
    return tuple(tuple(ATOM.findall(t)) for t in re.split(r'[.\s]+', line.strip()) if t)


def excerpt_blocks(path, loc):
    page = html.fromstring(path.read_bytes()).xpath("//div[@class='plain notranslate']")
    assert len(page) == 1
    p = page[0].text_content().split('\x0c')
    assert len(p) == 5 and not p[-1].strip()
    for r in csv.DictReader(loc.open(), delimiter='\t'):
        n, no = int(r['block']), int(r['preview_page'])
        ls = [int(s) for s in r['extracted_html_lines'].split(',')]
        a = p[no-1].split('\n')
        text = ' '.join(re.sub(rf'^{n}\.\s+', '', a[k-1].strip()) for k in ls)
        yield n, text


def author_tokens(text):
    return tuple(tuple(ATOM.findall(t)) for t in text.split() if t)


def flatten(c):
    return tuple(chain.from_iterable(c))


def edit(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1): nxt.append(min(nxt[-1]+1, row[j]+1, row[j-1]+(x!=y)))
        row=nxt
    return row[-1]


def folded(tokens):
    return tuple(tuple(a.casefold() for a in tok if a not in '.…') for tok in tokens)


def marker_counts(rows, commas, marker):
    m = tuple(marker)
    out=Counter(); anchors=defaultdict(list)
    for j, (kind,line) in rows.items():
        out['rows'] += 1
        for ti, t in enumerate(native_tokens(line, commas), 1):
            out['groups'] += 1
            for i in range(len(t)-len(m)+1):
                if t[i:i+len(m)] == m:
                    if t == m: q='whole'
                    elif i == 0: q='prefix'
                    elif i+len(m)==len(t): q='suffix'
                    else: q='interior'
                    out[q] += 1
                    if q=='whole': anchors[q].append(f'{j}:{ti}')
    return out,anchors['whole']


def timau(path):
    root=html.fromstring(path.read_bytes())
    s=[]
    for elt in root.xpath('//p[parent::div[contains(@class,"textpic-text")]]'):
        t=elt.text_content().strip()
        if (m:=re.match(r'^(\d+)\.\s*(.*)$',t,re.S)):
            n=int(m[1]); assert n == len(s)+1
            s.append((n,m[2]))
    assert len(s)==24
    def fold(s):
        return ''.join(c for c in ud.normalize('NFD',s.casefold()) if not ud.combining(c)).replace('σ','s')
    sums=Counter(); refs=defaultdict(list); pair=Counter()
    targets={'er','es','is','s','ist','ear','ar'}
    for n,t in s:
        # Count compound pieces split at their *written* hyphen separately.
        # For phrase counts keep the hyphen within a compound, not between words.
        x=re.findall(r'[^\W\d_]+(?:[-‐‑][^\W\d_]+)*',fold(t))
        for j,tok in enumerate(x,1):
            for p,part in enumerate(re.split('[-‐‑]',tok),1):
                if part in targets:
                    sums[part]+=1
                    refs[part].append(f'{n}:{j}'+(f'.{p}' if part!=tok else ''))
        pair.update((a,b) for a,b in zip(x,x[1:]) if a in targets and b in targets)
    return sums,refs,pair


def test():
    assert native_tokens('<%>19,fa19s.@219;9<->919<~>19<$>',True) == tuple(map(tuple,('19','fa19s'))) + (('@219;','9'),tuple('919'),tuple('19'))
    assert native_tokens('9,19.9',False) == (tuple('919'),('9',))
    m,a=marker_counts({1:('P0','19.9.918.f19.x19z.@219;')},True,'19')
    assert (m['whole'],m['prefix'],m['suffix'],m['interior'],a)==(1,0,1,1,['1:1'])
    assert edit('fa19s','fA19s')==1 and edit('','19')==2
    assert edited_labels2('q.coDr')==('q','coDr')


def edited_labels2(line):
    return tuple(''.join(t) for t in native_tokens(line,False))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('inputs',type=Path,help='directory containing unchanged public HTML sources')
    parser.add_argument('project',type=Path,help='voynich-decipherment directory for frozen transcriptions')
    parser.add_argument('--locations',type=Path,default=Path(__file__).with_name('locations.tsv'))
    args=parser.parse_args(); t=args.project; p=args.inputs
    test()
    files={'GC':p/'remote-GC2a.txt','IT':t/'calendar/IT2a-n.txt','RF':t/'calendar/RF1b-er.txt','ZL':t/'ZL3b-n.txt','Matarrese':p/'matar.html','Pellis':p/'timau-parable1929.html'}
    for k,f in files.items(): print('SHA',k,sha256(f.read_bytes()).hexdigest(),sep='\t')
    G={v:corpus(files[v]) for v in ('GC','IT','RF','ZL')}
    gc=G['GC']['f1r']
    assert sorted(gc)==list(range(1,29))
    print('BLOCK\tfolio_line\ttype\tstage\tauthor_chunks\tGC_comma_split_groups\tGC_comma_join_groups\tstrict_atoms_identical\tgroup_identical_split\tgroup_identical_join\tcase_dot_diagnostic_identical\tstrict_atoms_edit\tcase_dot_diagnostic_edit')
    totals=defaultdict(Counter)
    blocks=list(excerpt_blocks(files['Matarrese'],args.locations)); assert [n for n,_ in blocks]==list(range(1,29))
    for n,a in blocks:
        an=author_tokens(a); raw_kind,g = gc[n]
        gs=native_tokens(g,True); gj=native_tokens(g,False)
        stage='cal' if n<=4 else 'later'
        score= ('NA',)*6 if '…' in a else (str(flatten(an)==flatten(gs)),str(an==gs),str(an==gj),str(flatten(folded(an))==flatten(folded(gs))),edit(flatten(an),flatten(gs)),edit(flatten(folded(an)),flatten(folded(gs))))
        print('EXTRACT',f'f1r.{n}',raw_kind,stage,len(an),len(gs),len(gj),*score,sep='\t')
        for key in (stage,'all'):
            for count,val in zip(('exact','same_split','same_join','case_dot','d','casod'),score):
                if val not in {'NA',None}: totals[key][count] += (val=='True') if isinstance(val,str) else val
            totals[key]['scored'] += '…' not in a
            totals[key]['physical'] += 1
    for key in ('cal','later','all'):
        print('TOTAL_EXTRACT',key,*[f'{label}:{totals[key][label]}' for label in ('physical','scored','exact','same_split','same_join','case_dot','d','casod')],sep='\t')
    A=dict(blocks)
    print('SENSITIVITY', 'block 4 extra isolated 8',edit(flatten(author_tokens(A[4]+' 8')),flatten(native_tokens(gc[4][1],True))),sep='\t')
    print('ANCHOR\tblock\ttranscription\tgroups_with_test_shapes; approximate indices with comma split')
    for n in (1,5,8,19,22,25,26,28):
        # These are location aids, never a second collection of readings.
        for v in ('GC','ZL','IT','RF'):
            row=G[v]['f1r'].get(n)
            if not row:continue
            words=native_tokens(row[1],True)
            indices=(range(len(words)) if n==1 and v=='GC' else ())
            if n==1: indices=(0,)
            elif n==5:indices=(0,)
            elif n==6:indices=(0,)
            elif n==22: indices=(len(words)-3,)  # 19/cha/chy; right neighbours ro/dar in versions
            elif v=='GC': indices=tuple(i for i,w in enumerate(words) if tuple('19') in tuple(w[j:j+2] for j in range(len(w))))
            elif n==8: indices=tuple(i for i,w in enumerate(words) if ''.join(w) in {'chy','cha','chey'})
            if indices:
                print('LOCUS',n,v,','.join(f'{i+1}:{"".join(words[i])}' for i in indices),sep='\t')
    print('MARKERS\tface_or_group\tsubset\tcommas\tcode\trows\tgroups\twhole\tprefix\tinterior\tsuffix\twhole_loci_lineno:group')
    for com,m in product((True,False),MARKERS):
        for name,shape,rows in [('f1r','cal', {j:l for j,l in gc.items() if j<=4}),('f1r','later-P0',{j:l for j,l in gc.items() if j>4 and l[0]=='P0'}),('f1r','titles',{j:l for j,l in gc.items() if l[0]=='Pt'})]:
            stats,anchors=marker_counts(rows,com,m)
            print('COUNT',name,shape,'split' if com else 'join',m,*(stats[k] for k in ('rows','groups','whole','prefix','interior','suffix')),','.join(anchors) or '-',sep='\t')
        for nrow in (None,4):
            total=Counter()
            for face in LEAVES:
                rows= {n:q for n,q in G['GC'][face].items() if q[0]=='P0'}
                assert rows,face
                if nrow is not None: rows=dict(list(rows.items())[:nrow]); assert len(rows)==nrow
                stats,anchors=marker_counts(rows,com,m); total.update(stats)
                print('COUNT',face,'all-P0' if nrow is None else 'first4','split' if com else 'join',m,*(stats[k] for k in ('rows','groups','whole','prefix','interior','suffix')),','.join(anchors) or '-',sep='\t')
            print('COUNT','five-leaf-total','all-P0' if nrow is None else 'first4','split' if com else 'join',m,*(total[k] for k in ('rows','groups','whole','prefix','interior','suffix')),'-',sep='\t')
    sums,refs,pairs=timau(p/'timau-parable1929.html')
    for mark in ('er','es','is','s','ist','ear','ar'):
        print('TIMAU1929',mark,sums[mark],','.join(refs[mark]) or '-',sep='\t')
    print('TIMAU1929_ADJACENT_WHITESPACE', 'er.es',pairs['er','es'],'ist.er',pairs['ist','er'],sep='\t')


if __name__=='__main__':main()
