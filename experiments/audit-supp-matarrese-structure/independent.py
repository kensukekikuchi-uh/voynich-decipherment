#!/usr/bin/env python3
"""Source audit using exact frozen bytes and a separate parser (stdlib only)."""
import argparse
from collections import Counter
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import unicodedata

TARGETS_FIVE = ('f2v','f3v','f4v','f5v','f6v')
SOURCES = {
    "remote-GC2a.txt": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
    "matar.html": "5ae99828526565c4c3257e873070b9da26b9cddab820b9d762984d8a4e5130a8",
    "timau-parable1929.html": "2595b46d06cfe9eb92505ee307a76730e9ee381aa78096a78a3aea6ed0234ad2",
    "timau-zuin2024.pdf": "77b128a0adbacf34ed1b7798370a3b457f405b4b2db647528f4b9d05c1be209e",
    "zuin-2026-parable-book.pdf": "51154d03e00d4f8cc020953e58313c48e414b92fb5c9ac7e7ee39bb62baa7fdd",
}
PICTURES = {
    "1006076.jpg": "d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf",
    "1006079.jpg": "ae2e9591c75389fe093e7f35d5c670781d196c253d472030dd4a1d1c86ae1cb7",
    "1006081.jpg": "b9c19a872d6456fa58f76f15dec1d61bc80cc353fceff33f11abdaae87ce199e",
}
EDITIONS = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "calendar/IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "calendar/RF1b-er.txt": "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2",
}
PACKAGE = "08b3fbcd3c546af991f270a3110c0af331830e925e2499e26e66ec5c187ab3f0"

def on_disk(path,expected):
    value=path.read_bytes()
    if sha256(value).hexdigest()!=expected:
        raise ValueError("wrong fixed bytes: "+str(path))
    return value

def rep_extended(s):
    # Private-use code point represents one whole v101 extended unit, never a
    # series of decimal digits. The frozen inputs have no original PU chars.
    return re.sub(r'@([0-9]+);', lambda m: chr(0xE000+int(m[1])), s)

def decode_edition(data):
    rows={}
    for line in data.decode().splitlines():
        if not line.startswith('<') or '>' not in line:
            continue
        left, _, text=line[1:].partition('>')
        loc, found, desc=left.partition(',')
        if found and desc[-2:] in ('Pt','P0'):
            folio, _, n=loc.partition('.')
            if folio not in ('f1r',*TARGETS_FIVE): continue
            row=(folio,int(n))
            if row in rows: raise ValueError("non-unique "+str(row))
            rows[row]=(desc[-2:],text.strip())
    return rows

def normalized(text, split):
    text=text.replace('<->',' ').replace('<~>',' ')
    text=re.sub('<[^>]*>','',text)
    text=text.replace(',',' ' if split else '')
    # Raw editorial syntax except angle annotations retained for same frozen comparison.
    return rep_extended(text.replace('.',' ')).split()

def corpus_counts(rows):
    subsets={
        'cal':[(r,v[1]) for r,v in rows.items() if r[0]=='f1r' and r[1]<=4],
        'later_P0':[(r,v[1]) for r,v in rows.items() if r[0]=='f1r' and r[1]>4 and v[0]=='P0'],
        'f1r_Pt':[(r,v[1]) for r,v in rows.items() if r[0]=='f1r' and v[0]=='Pt']
    }
    for folio in TARGETS_FIVE:
        selected=[(r,v[1]) for r,v in rows.items() if r[0]==folio and v[0]=='P0']
        subsets[folio]=selected
    subsets['five_leaves']=[it for f in TARGETS_FIVE for it in subsets[f]]
    subsets['first_four_per_leaf']=[it for f in TARGETS_FIVE for it in subsets[f][:4]]
    results={}
    for section, item in subsets.items():
        results[section]={}
        for split, policy in ((True,'split'),(False,'join')):
            groups=[(p,q,i,word) for (p,q),line in item for i,word in enumerate(normalized(line,split),1)]
            found={'rows':len(item),'groups':len(groups)}
            for code in ('9','19'):
                found[code]=dict(Counter('whole' if word==code else
                                         'initial' if k==0 else 'terminal' if k+len(code)==len(word) else 'internal'
                                         for _,_,_,word in groups
                                         for k in range(len(word)-len(code)+1) if word.startswith(code,k)))
                found['whole_'+code]=[f'{f}.{n}:{i}' for f,n,i,w in groups if w==code]
            results[section][policy]=found
    return results

def source_excerpt(raw, rows, frozen_row_plan):
    source=raw.decode().partition('<div class="plain notranslate">')[2].split('</div>',1)[0]
    if '<' in source: raise ValueError('unexpected layout markers in HTML source')
    chunks=unescape(source).split('\x0c')
    assert len(chunks)==5 and not chunks[-1].strip()
    pages=[p.split('\n') for p in chunks[:4]]
    expected=[]
    exact=[]; normalized_exact=[]; group_split=[]; group_join=[]; omissions=[]
    for ln in frozen_row_plan.read_text().splitlines()[1:]:
        n,page,lines=ln.split('\t')
        n,page=int(n),int(page)
        expected.append(n)
        record=' '.join(re.sub(rf'^{n}\.\s+','',pages[page-1][int(j)-1].strip()) for j in lines.split(','))
        if '…' in record:
            omissions.append(n)
            continue
        author=rep_extended(record).split()
        _, known=rows[('f1r',n)]
        sep=normalized(known,True)
        joined=normalized(known,False)
        one=''.join(author)
        two=''.join(sep)
        if one==two: exact.append(n)
        if one.casefold().replace('.','')==two.casefold(): normalized_exact.append(n)
        if author==sep: group_split.append(n)
        if author==joined: group_join.append(n)
    if expected!=list(range(1,29)): raise ValueError("wrong row plan or missing selection")
    p0=[n for (f,n),v in rows.items() if f=='f1r' and v[0]=='P0']
    pt=[n for (f,n),v in rows.items() if f=='f1r' and v[0]=='Pt']
    return {"blocks":len(expected),"scored":len(expected)-len(omissions),"omissions":omissions,
            "exact_atoms":exact,"loose_case_dot_atoms":normalized_exact,"exact_groups_split":group_split,
            "exact_groups_join":group_join,"p0":len(p0),"pt":pt,
            "local_main_text_line_rank":{str(n):1+p0.index(n) for n in [1,8,22]},
            "p2_line25_nonempty": bool(pages[1][24].strip()),"p2_line26_nonempty":bool(pages[1][25].strip())}

def dialect(raw):
    records=re.findall(r'<p>([0-9]{1,2})\.\s*(.+?)</p>',raw.decode(),re.S)
    assert [int(n) for n,_ in records]==list(range(1,25))
    count=Counter(); adjacent=Counter()
    for paragraph, raw in records:
        exact=unescape(re.sub('<[^>]*>', '', raw)).strip()
        fold=''.join(c for c in unicodedata.normalize('NFD',exact.casefold()) if not unicodedata.combining(c)).replace('σ','s')
        hyphen='-‐‑'
        words=[]
        group=''
        for c in fold+' ':
            if c.isalpha() or c in hyphen: group+=c
            elif group:
                words.append(group)
                group=''
        count.update(piece for w in words for piece in re.split(r'[-‐‑]',w) if piece)
        adjacent.update((a,b) for a,b in zip(words,words[1:]))
    return {"paragraphs":len(records),"exact_normalized":{k:count[k] for k in ('er','es','is','s','ist','ear','ar')},
            "adjacent":{"er es":adjacent['er','es'],"ist er":adjacent['ist','er']}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source_dir',type=Path)
    p.add_argument('project',type=Path)
    p.add_argument('--photos',type=Path,help='optional exact original photos with Yale ID filenames')
    args=p.parse_args()
    pkg=args.project/'round73-matarrese-timau'
    on_disk(pkg/'SHA256SUMS',PACKAGE)
    for entry in (pkg/'SHA256SUMS').read_text().splitlines():
        digest,name=entry.split(maxsplit=1)
        on_disk(pkg/name,digest)
    data={f:on_disk(args.source_dir/f,h) for f,h in SOURCES.items()}
    for f,h in EDITIONS.items():
        on_disk(args.project/f,h)
    for f,h in PICTURES.items():
        if args.photos is not None:
            on_disk(args.photos/f,h)
    rows=decode_edition(data['remote-GC2a.txt'])
    result={
        'author_excerpt':source_excerpt(data['matar.html'],rows,pkg/'locations.tsv'),
        'gc_counts':corpus_counts(rows),
        'pellis_1929':dialect(data['timau-parable1929.html']),
    }
    print(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False))

if __name__=='__main__':
    main()
