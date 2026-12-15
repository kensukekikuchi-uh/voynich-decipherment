#!/usr/bin/env python3
"""Named word-form counts in the indicated CoReMA diplomatic editions.
No full lines outside the exact fixed targets are printed."""
from collections import Counter
from pathlib import Path
import csv
import re
import sys
import unicodedata as U
import xml.etree.ElementTree as ET

N = '{http://www.tei-c.org/ns/1.0}'
WRAP = re.compile(r'(?:=|⸗|‐|-)[ \t]*\n[ \t]*')
BLOCK = '|'
UNKNOWN = '\ue000'
GLYPH = {
    '#slong': 'ſ', '#rrot': 'r', '#inodot': 'i', '#jnodot': 'j',
    '#combuml': '\u0308', '#combring': '\u030a', '#esup':'\u0364',
    '#asup':'\u0363', '#osup':'\u0366', '#usup':'\u0367', '#vsup':'\u036e',
    '#etcamp': '&', '#tridotright': '჻', '#verbar':'|', '#fracsol':'⁄',
    '#dblsol':'⫽', '#para': '¶', '#dbloblhyph':'=', '#csup':'\u0368'
}
BOUND = ('app','unclear','supplied','gap','del','add','damage','foreign','sic')
IGNORE = ('note','anchor','ptr','listTranspose','transpose')
PREF = ('orig','abbr','sic')
TARGET = {'so '+n:'so family' for n in ('nim','nym','nimm','nymm')}
for root in ('pox','box','potz','bocks','pocks','pokchs','pock','pokch'):
    for sep in ('',' '):
        TARGET[root+sep+'leber']='pox family'
for root in ('gas','gais','geis','gaiz'):
    for end in ('mich','milch'):
        for sep in ('',' '): TARGET[root+sep+end]='gas family'

def out(v):
    return U.normalize('NFC',v.casefold())
def ispart(x):
    return x==UNKNOWN or U.category(x)[0] in 'LM'
def locfmt(t):
    return '/'.join(str(x) for x in t)
def tokens(s,idxes):
    start=None
    result=[]
    for i,x in enumerate(s+BLOCK):
        if ispart(x) and start is None: start=i
        elif not ispart(x) and start is not None:
            result.append((s[start:i],start,i,idxes[start],idxes[i-1]))
            start=None
    return result

def scan(p, abbr, join):
    root=ET.parse(p).getroot().find('.//'+N+'body')
    assert root is not None
    state = {'page':'?', 'line':0, 'col':'-', 'j':0, 'ab':0, 'choice_fallback':0}
    chars={'body':[], 'head':[], 'outside':[]}
    us={'body':set(),'head':set(),'outside':set()}
    fol=[]
    def emit(s, scope):
        if s is None: return
        if '\n' in s or '\r' in s:
            if not s.strip(): return  # XML indentation, not an actual <lb>
            s=re.sub(r'[ \t]*[\r\n]+[ \t]*',' ',s)
        pos=(state['page'],state['col'],state['line'],state['j'],state['ab'])
        chars[scope].extend((x,pos) for x in s)
        if s.strip() and s!=BLOCK:
            us[scope].add((state['j'],state['ab']))
    def line(scope):
        pos=(state['page'],state['col'],state['line'],state['j'],state['ab'])
        chars[scope].append(('\n',pos))
    def walk(k,scope='outside',inside=False,visible=True):
        name=k.tag.removeprefix(N)
        if name=='pb':
            for s in chars: emit(BLOCK,s)
            state['page']=k.get('n','?'); fol.append(state['page'])
            state['line']=0; state['col']='-'; return
        elif name=='cb':
            for s in chars: emit(BLOCK,s)
            state['col']=k.get('n','?'); return
        elif name=='lb':
            if state['line']==0: state['line']=1
            else: state['line']+=1
            for s in chars: line(s)
            return
        elif not visible:
            for q in k: walk(q,scope,inside,False)
            return
        elif name=='ab':
            for s in chars: emit(BLOCK,s)
            state['ab']+=1
        elif name=='seg' and not inside:
            scope='head' if k.get('type')=='heading' else 'body'
            state['j']+=1
            inside=True
            for s in chars: emit(BLOCK,s)
        elif (name=='seg' and k.get('type')=='heading') or (name=='hi' and k.get('style')=='heading'):
            if scope!='head':
                emit(BLOCK,scope); emit(BLOCK,'head')
                emit(k.text,'head')
                for q in k:
                    walk(q,'head',True)
                    emit(q.tail,'head')
                emit(BLOCK,'head'); emit(BLOCK,scope)
                return
        elif name=='choice':
            sel=next((k.find(N+p) for p in PREF if k.find(N+p) is not None),None)
            if sel is None:
                state['choice_fallback']+=1
                emit(BLOCK,scope)
                for q in k: walk(q,scope,inside,False)
                return
            # selected sic is used only here (separate from a marked original uncertainty)
            emit(sel.text,scope)
            for q in sel:
                walk(q,scope,inside)
                emit(q.tail,scope)
            return
        elif name in BOUND:
            for q in k: walk(q,scope,inside,False)
            emit(BLOCK,scope); return
        elif name in IGNORE:
            return
        elif name=='g':
            ref=k.get('ref')
            if ref in GLYPH: emit(GLYPH[ref],scope)
            elif ref and ref.startswith('#bar_'): emit('\u0305',scope)
            elif ref and ref.startswith('#combcomma_'): emit('\u0315',scope)
            else: emit(UNKNOWN,scope)
            return
        elif (name=='ex' and abbr=='strict') or (name=='am' and abbr=='expanded'):
            return
        elif name=='expan' and abbr=='strict':
            emit(UNKNOWN,scope); return
        emit(k.text,scope)
        this_ordinal=state['j']
        for q in k:
            walk(q,scope,inside)
            emit(q.tail,scope)
        if name in ('seg','ab') and (name=='ab' or state['j']==this_ordinal and inside and k in TOP):
            for s in chars: emit(BLOCK,s)
    TOP=set()
    for a in root.findall(N+'ab'):
        TOP.update(a.findall(N+'seg'))
    walk(root)
    for scope,pairs in chars.items():
        s=''.join(h for h,_ in pairs)
        if join:
            skip=set(i for m in WRAP.finditer(s) for i in range(*m.span()))
            if skip:
                pairs=[v for i,v in enumerate(pairs) if i not in skip]
                s=''.join(h for h,_ in pairs)
        tok=tokens(s,[i for _,i in pairs])
        hits=[]
        for i,a in enumerate(tok):
            v,x,y,site,last=a
            key=out(v)
            if key in TARGET:
                hits.append((scope,TARGET[key],key,v,locfmt(site),locfmt(last),'one',i+1))
            if i+1<len(tok):
                b,xx,yy,ss,ee=tok[i+1]
                if s[y:xx].isspace() and site[0:2]==ss[0:2]:
                    key=out(v+' '+b)
                    if key in TARGET:
                        hits.append((scope,TARGET[key],key,v+' '+b,locfmt(site),locfmt(ee),'one line' if site[:3]==ss[:3] else 'line wrap',i+1))
        yield scope, len(us[scope]),len(tok), len([t for t in tok if UNKNOWN in t[0]]), len(fol),state['choice_fallback'], hits

def main(base,dest):
    base=Path(base); dest=Path(dest)
    fs={'counts':csv.writer((dest/'COUNTS.tsv').open('w',encoding='utf8'),delimiter='\t',lineterminator='\n'),
        'hits':csv.writer((dest/'HITS.tsv').open('w',encoding='utf8'),delimiter='\t',lineterminator='\n')}
    fs['counts'].writerow('edition codex mode scope represented_units tokens unknown_g_tokens page_breaks choice_without_orig hits pox_hits gas_hits so_hits'.split())
    fs['hits'].writerow('edition codex mode scope family normalised visible_TEI_spelling start_folio_col_line_unit_ab end_folio_col_line_unit_ab separation sequence_index'.split())
    for fld in ('dated','corpus'):
        for p in sorted((base/fld).glob('*.xml')):
            for abbr,join in [('strict',False),('expanded',False),('strict',True)]:
                pre=[fld,p.stem,abbr+('-join-marked-wrap' if join else '')]
                for scope,q,n,u,pb,c,h in scan(p,abbr,join):
                    k=Counter(row[1] for row in h)
                    fs['counts'].writerow(pre+[scope,q,n,u,pb,c,len(h),k['pox family'],k['gas family'],k['so family']])
                    for row in h: fs['hits'].writerow(pre+list(row))
if __name__=='__main__':
    main(*sys.argv[1:])
