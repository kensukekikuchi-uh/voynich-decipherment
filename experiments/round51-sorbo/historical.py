#!/usr/bin/env python3
"""Lexical witnesses only; excludes running text, apparatus, and quantity details from output."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import json, re, sys
import xml.etree.ElementTree as E

TOK=re.compile(r'[a-z]+',re.I|re.ASCII)
GEN='helenium helenii heleni elenii eleni'.split()
EN='enula enule enulae inula inule inulae'.split()
GRAM='grana grani granum granis granorum'.split()

def stringwithoutnotes(e):
    out=[e.text or '']
    for x in e:
        if x.tag not in ('note','interp','interpGrp','pb'):
            out.append(stringwithoutnotes(x))
        out.append(x.tail or '')
    return ''.join(out)

def run(fn):
    assert sha256(fn.read_bytes()).hexdigest()=='4ec290f9acc534e0c6e4d1417655a8b6a2d2a0ee7255e5184b1cb1f735df9d41'
    root=E.parse(fn)
    body=root.find('./text/body'); assert body is not None
    sections=[]; n=0; printed=None
    for chap in body.findall('div')[5:18]:
        head=chap.find('head')
        ch=''.join(head.itertext())
        d={id(s):s for s in chap.findall('div') if s.get('lang')=='la'}
        for elem in chap.iter():
            if elem.tag=='pb': printed=elem.get('n')
            if id(elem) in d:
                n+=1
                pbs=[p.get('n') for p in elem.iter('pb')]
                u=re.sub(r'(?<=\w)-\n(?=\w)','',stringwithoutnotes(elem)).lower()
                ns=TOK.findall(u)
                page=pbs[0] if pbs else printed
                sections.append((n,ch,page,u,ns))
    assert len(sections)==199
    listing=defaultdict(list)
    joins=Counter()
    bigram=Counter()
    last=None
    numeric=0
    for n,ch,page,u,ns in sections:
        if last and ns: joins.update([(last,ns[0])])
        if ns: last=ns[-1]
        bigram.update(zip(ns,ns[1:]))
        c=Counter(ns)
        for x in GEN+EN+GRAM+['elleni','ellenium','ellenii']:
            if c[x]:listing[x].append([n,page,c[x]])
        numeric+=len(re.findall(r'\bgrana[\s.]+(?:[ivxlcdm]+|[0-9]+)(?=[\s.])',u))
    r={w:dict(tokens=sum(k for n,p,k in listing[w]),places=listing[w]) for w in sorted(listing)}
    ex=sum(bigram['grana',t] for t in GEN)
    total=len([x for n,ch,page,u,ns in sections for x in ns])
    return dict(latin_sections=len(sections),latin_ascii_word_slots=total, listing=r,
                adjacent_grana_to_name_direct={t:bigram['grana',t] for t in GEN+EN},
                adjacent_grana_to_name_allowing_section_seams={t:bigram['grana',t]+joins['grana',t] for t in GEN+EN},
                containing_grana_followed_by_number_without_advertising_numbers=numeric)

if __name__=='__main__':
 print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False,indent=1))
