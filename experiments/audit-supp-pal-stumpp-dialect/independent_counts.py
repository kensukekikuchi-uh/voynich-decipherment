#!/usr/bin/env python3
"""Independent segment-local lexical audit. lxml and standard Unicode regex, no medical passage output.
usage: python -B independent_counts.py SOURCE_ROOT ORIGINAL_FREEZE"""
from collections import Counter
from pathlib import Path
import csv, sys, unicodedata as U
from lxml import etree as E
import re as RE

NS={'t':'http://www.tei-c.org/ns/1.0'}
PAT=RE.compile("W+")
UNKNOWN='\uE000'
G={key:val for key,val in [
('slong','ſ'),('rrot','r'),('inodot','i'),('jnodot','j'),('combuml','\u0308'),('combring','\u030a'),
('esup','\u0364'),('asup','\u0363'),('osup','\u0366'),('usup','\u0367'),('vsup','\u036e'),('csup','\u0368'),
('etcamp','&'),('tridotright','჻'),('verbar','|'),('fracsol','⁄'),('dblsol','⫽'),('para','¶'),('dbloblhyph','=')]}
GAS={a+s+b for a in ['gas','gais','geis','gaiz'] for s in ['', ' '] for b in ['mich','milch']}
def canonical(w):
    return U.normalize('NFC',w.casefold())
def glue(text):
    if not text:return ''
    if '\n' not in text and '\r' not in text:return text
    if not text.strip():return ''
    return RE.sub(r'[ \t]*[\r\n]+[ \t]*',' ',text)
def string(elem, whole=True):
    k=E.QName(elem).localname
    if whole:
        if k=='lb':return '\n'
        if k in {'pb','cb','app','unclear','supplied','gap','del','add','damage','foreign','sic','ab'}:return '|'
        if k in {'note','anchor','ptr','listTranspose','transpose','ex'}:return ''
        if k=='expan':return UNKNOWN
        if (k=='seg' and elem.get('type')=='heading') or (k=='hi' and elem.get('style')=='heading'):return '|'
        if k=='choice':
            branches=elem.xpath('./t:orig | ./t:abbr | ./t:sic',namespaces=NS)
            by={E.QName(e).localname:e for e in branches}
            return next((string(by[n],False) for n in ('orig','abbr','sic') if n in by),'|')
        if k=='g':
            r=elem.get('ref','').lstrip('#')
            if r.startswith('bar_'):return '\u0305'
            if r.startswith('combcomma_'):return '\u0315'
            return G.get(r,UNKNOWN)
    return glue(elem.text) + ''.join(string(q)+glue(q.tail) if isinstance(q.tag,str) else glue(q.tail) for q in elem)
def calc(path):
    b=E.parse(str(path),E.XMLParser(collect_ids=False,resolve_entities=False,no_network=True)).xpath('//t:body',namespaces=NS)[0]
    candidates=b.xpath('.//t:seg[not(ancestor::t:seg) and not(ancestor::t:hi[@style="heading"]) and not(@type="heading")]',namespaces=NS)
    ans=Counter()
    for unit in candidates:
        s=string(unit,False)
        if s.replace('|','').strip():ans['units']+=1
        tok=list(PAT.finditer("".join("W" if U.category(c)[0] in "LM" or c==UNKNOWN else "." for c in s)))
        ans['words']+=len(tok)
        ans['unknown_words']+=sum(UNKNOWN in s[t.start():t.end()] for t in tok)
        for i,t in enumerate(tok):
            a=s[t.start():t.end()]
            if canonical(a) in GAS:ans[canonical(a)]+=1
            if i+1==len(tok):continue
            nex=tok[i+1]; sep=s[t.end():nex.start()]
            if not sep.isspace():continue
            b=s[nex.start():nex.end()]
            ans['adjacent_whitespace']+=1
            if UNKNOWN not in a+b:ans['adjacent_no_unknown_marker']+=1
            k=canonical(a+' '+b)
            if k in GAS:ans[k]+=1
            if canonical(a)=='so':
                ans['so_adjacent']+=1
                if UNKNOWN not in b:ans['so_adjacent_no_unknown_marker']+=1
                if '\n' not in sep:ans['so_adjacent_same_line']+=1
                if canonical(b) in {'nim','nym','nimm','nymm'}:
                    ans[k]+=1
                    if '\n' not in sep:ans[k+'_same_line']+=1
                    if (a+' '+b).islower():ans[k+'_lower_form']+=1
    return ans
def main():
    raw, upstream=map(Path,sys.argv[1:])
    with (upstream/'COUNTS.tsv').open() as f:
        old={(r['edition'],r['codex']):r for r in csv.DictReader(f,delimiter='\t') if (r['mode'],r['scope'])==('strict','body')}
    historic={}
    with (upstream/'HITS.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if (r['mode'],r['scope'])!=('strict','body'):continue
            c=historic.setdefault((r['edition'],r['codex']),Counter())
            k=r['normalised']; c[k]+=1
            if r['separation']=='one line':c[k+'_same_line']+=1
            if r['visible_TEI_spelling'].islower():c[k+'_lower_form']+=1
    names=['units','words','unknown_words','adjacent_whitespace','adjacent_no_unknown_marker','so_adjacent','so_adjacent_no_unknown_marker','so_adjacent_same_line',
           *[k+j for k in ('so nim','so nym','so nimm','so nymm') for j in ('','_same_line','_lower_form')],
           'gaismilch','gasmich','gas mich']
    print('edition','codex',*names,sep='\t')
    for e in 'dated','corpus':
        for p in sorted((raw/e).glob('*.xml')):
            g=calc(p); cap=old[e,p.stem]; was=historic.get((e,p.stem),{})
            assert [g[i] for i in ('units','words','unknown_words')]==[int(cap[i]) for i in ('represented_units','tokens','unknown_g_tokens')],(p.stem,g['units'],g['words'],g['unknown_words'],cap)
            for k in names[8:]: 
                # Even a one-word entry may be called a literal match, not a new interpretation.
                assert g[k]==was.get(k,0),(p,k,g[k],was.get(k))
            print(e,p.stem,*[g[k] for k in names],sep='\t')
if __name__=='__main__':main()
