#!/usr/bin/env python3
"""The public §3.4 f78r input is fixed by hash. No semantic translation."""
import argparse
import bisect
from dataclasses import dataclass
from decimal import Decimal as D, localcontext
import hashlib
import html
import json
from pathlib import Path
import re

PIN = {
    'ZL': ('m47fixzl.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT': ('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
    'RF': ('RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
    'VT': ('VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'),
}
LOCK = '88a751c333b143fa99e5eed82a259b22cbae1656298ec012c2feb49f2f7db2e9'
HTML_SHA = 'aaa576f640531e48dddf0a8f82c7d97f41f11937caee16ea76fbf3e4b72caa16'
HOLD = ('f77v','f78v','f79r')
LOC = re.compile(r'^<([A-Za-z0-9+]+)\.(\d+),([^<>,\s][A-Z][a-z0-9])>\s*(.*)$')
PLAIN = re.compile(r'[a-z]+')
BREAK = '|'
def h(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def verify_html(author, lock):
    b = author.read_bytes()
    assert hashlib.sha256(b).hexdigest() == HTML_SHA, 'fixed public author rendering differs'
    t = html.unescape(b.decode('utf-8'))
    section = t.split("3.4 LinebyLine Decipherment Protocol: Folio 78r",1)[1].split("5. Conclusion:",1)[0]
    out = []
    for m in re.finditer(r'\bLine (\d+):\s*([a-z0-9, ]+)\s*→\s*([0-9.]+) Hz',section):
        terms = list(filter(None, re.split('[, ]+',m[2].strip())))
        joined = ''.join(terms)
        out.append(dict(line=int(m[1]), N=len(terms), hz=m[3], group_hashes=[h(x) for x in terms],
                        joined_hash=h(joined), joined_length=len(joined)))
    assert len(out) == len(lock) and all(all(fixed.get(k) == v for k,v in from_html.items()) for from_html,fixed in zip(out,lock)), 'public §3.4 does not recreate the preregistration lock'
    return len(out)

@dataclass(frozen=True)
class Locus:
    folio: str
    number: int
    tag: str
    txt: str
    @property
    def id(self):
        return f'{self.folio}.{self.number}'
    @property
    def is_p0(self):
        return self.tag[1:] == 'P0' and self.tag[0] != '!'

def read_loci(file, expected):
    data = file.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, file
    lines = []
    for s in data.decode('latin-1').splitlines():
        m=LOC.match(s)
        if m:
            lines.append(Locus(m[1],int(m[2]),m[3],m[4]))
    assert len({a.id for a in lines}) == len(lines)
    return lines

def tag_action(m):
    tag = m[1]
    if tag in ('%', '$') or tag.startswith('@'):
        return ''
    if tag.startswith('!'):
        return BREAK if re.search(r'gap|tear|truncat|intrud|unread|missing',tag,re.I) else ''
    return BREAK

def tokens(raw, loose=False):
    raw = re.sub(r'<([^>]*)>', tag_action, raw)
    # Readable basic-EVA ligature brackets express one joined unit, not a word boundary.
    # Keep primed ligatures, alternatives, extended glyph codes, lack of a declared
    # word division and unreadables unresolved. A bracket may contain punctuation;
    # protect it before splitting so it cannot make a false exact word.
    raw = re.sub(r'\{([A-Za-z]+)\}',r'\1',raw)
    raw = re.sub(r'\[[^\[\]]*\]|\{[^{}]*\}','?',raw)
    # A literal ! is not accepted as a glyph nor silently dropped. <!...> handled above.
    raw = re.sub(r'[-=~]','|',raw)
    raw = re.sub(r'\s+','',raw)
    # Preserve diagram and loss sentinel separately, even with no separator next to it.
    pieces=[]
    for part in raw.split(BREAK):
        pp=[]
        for w0 in re.split(r'[.,]+' if loose else r'\.+',part):
            w=w0.lower()
            if not w: continue
            pp.append(w if PLAIN.fullmatch(w) else None)
        pieces.append(pp)
    with_breaks=[]
    for a,seq in enumerate(pieces):
        if a and (with_breaks or seq):
            with_breaks.append(None)
        with_breaks.extend(seq)
    return with_breaks

def text_stats(ws):
    return dict(tokens=len(ws),resolved=sum(w is not None for w in ws))

def positions(ws, gs):
    wh = [None if w is None else h(w) for w in ws]
    n = len(gs)
    return [j+1 for j in range(len(wh)-n+1) if wh[j:j+n] == gs]

def joined_matches(ws, n, gh):
    # Weak substring search. Includes substring within a word and across known
    # word boundaries. Never crosses an image, unresolved item, or a different locus.
    hits = []
    off = 0
    while off < len(ws):
        if ws[off] is None:
            off += 1
            continue
        after = off
        ends = [0]
        ss = []
        while after < len(ws) and ws[after] is not None:
            ss.append(ws[after])
            ends.append(ends[-1]+len(ws[after]))
            after += 1
        t = ''.join(ss)
        for i in range(len(t)-n+1):
            if h(t[i:i+n]) == gh:
                hits.append([off+bisect.bisect_right(ends,i), i-ends[bisect.bisect_right(ends,i)-1]+1,
                             off+bisect.bisect_left(ends,i+n), i in ends and i+n in ends])
        off=after
    return hits

def assessment(l, ws, claim):
    starts = positions(ws,claim['group_hashes'])
    return dict(locus=l.id,**text_stats(ws),contains=starts,whole=starts == [1] and len(ws)==claim['N'],
                substring=joined_matches(ws,claim['joined_length'],claim['joined_hash']))

def matches_scope(rows,index,lock):
    a = []
    for pred, locus in zip(lock,rows):
        entry={'claim_line':pred['line'],'claim_size':pred['N']}
        if locus:
            entry.update(assessment(locus,index[locus.id],pred))
        a.append(entry)
    return {
      'assigned':sum('locus' in e for e in a),
      'missing':[e['claim_line'] for e in a if 'locus' not in e],
      'assigned_all_tokens_readable':sum(e.get('tokens',-1)==e.get('resolved',-2) for e in a),
      'contains_lines':[e['claim_line'] for e in a if e.get('contains')],
      'whole_lines':[e['claim_line'] for e in a if e.get('whole')],
      'substring_lines':[e['claim_line'] for e in a if e.get('substring')],
      'rows':a,
    }

def eval_set(all_loci,lock):
    js={}
    status={l.id:l.tag for l in all_loci if l.folio=='f78r'}
    js['first_two_loci']={k:v for k,v in status.items() if int(k.split('.')[-1])<=2}
    P=[x for x in all_loci if x.is_p0]
    groups={f:[x for x in P if x.folio==f] for f in ('f78r',)+HOLD}
    pi={x.id:x for x in P}
    js['n_p0_all']=len(P)
    js['n_p0_by_folio']={k:len(v) for k,v in groups.items()}
    js['modes']={}
    for name,loose in (('strict',False),('loose',True)):
        by={x.id:tokens(x.txt,loose) for x in all_loci}
        rr={x.id:by[x.id] for x in P}
        daiin=h('daiin')
        trip=[daiin]*3
        first_three = ['fachys','ykal','ar']
        fixture = ['qokeedy','qokedy','shedy']
        jy={
          'calibration_f1r_1_first_3':positions(rr['f1r.1'],list(map(h,first_three)))==[1],
          'calibration_f78r_4_first_3':positions(rr['f78r.4'],list(map(h,fixture)))==[1],
          'numbered':matches_scope([pi.get('f78r.'+str(i)) for i in range(1,21)],rr,lock),
          'ordinal':matches_scope(groups['f78r'][:20],rr,lock),
          'held':{f:matches_scope(groups[f][:20],rr,lock) for f in HOLD},
          'n_word_tokens_all_P0':sum(len(x) for x in rr.values()),
          'n_resolved_tokens_all_P0':sum(sum(w is not None for w in x) for x in rr.values()),
          'daiin_exact_all_P0_tokens':sum(x.count('daiin') for x in rr.values()),
          'daiin_at_drop_digits_in_numbered_20':positions(rr['f78r.20'],[daiin]),
          'daiin_at_drop_digits_in_ordinal_20':positions(rr[groups['f78r'][19].id],[daiin]),
        }
        # The broad scan across all locus types is reported as a superset, without
        # bridging between text blocks, including C/R/L only as own loci. This is not a holdout.
        for scope,xs in (('P0',P),('all',all_loci)):
            jy['broad_'+scope] = {
                'n_loci':len(xs),
                'triplet_prefix':[x.id for x in xs if positions(by[x.id],trip)[:1]==[1]],
                'triplet_anywhere':[[x.id,pos] for x in xs if (pos:=positions(by[x.id],trip))],
                'exact':{},
                'substring':{}
            }
            rec=jy['broad_'+scope]
            for c in lock:
                n=str(c['line'])
                exact=[]
                weak=[]
                for x in xs:
                    ws=by[x.id]
                    if zz:=positions(ws,c['group_hashes']):
                        exact.append((x.id,zz))
                    # Coordinates of every very common single exact match need not be copied.
                    if q:=joined_matches(ws,c['joined_length'],c['joined_hash']):
                        weak.append((x.id,q))
                rec['exact'][n]={'n_loci':len(exact),'n_positions':sum(len(z) for _,z in exact), 'first_loci':exact[:5] if len(exact)>70 else exact}
                rec['substring'][n]={'n_loci':len(weak),'n_positions':sum(len(z) for _,z in weak),'first_loci':weak[:5] if len(weak)>70 else weak}
        js['modes'][name]=jy
    return js

def arithmetic():
    with localcontext() as c:
        c.prec = 100
        pi=D('3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117')
        kap=D(56)/D(225)
        def power(x,y): return (x.ln()*y).exp()
        a=[]
        for n in (D(13),D(814)*D('0.1684')):
            first=power(kap,n)*power(pi,-n/2)*(n/4).exp()
            last=power(D(15)/8,n%3)
            vv=first*last
            a.append(dict(n=str(n),raw=format(vv,'.18g'),whole_mod_12=format(vv%D(12),'.18g'),
                          last_factor_only_mod_12=format(first*(last%D(12)),'.18g')))
        base=D('137.036')
        return dict(evals=a, target_2_1_hz='137.035999206',
                    whole_mod_real_range='[0,12)', 
                    n_numeric_difference_only_not_Hz=str(D(814)*D('0.1684')-D('137.035999206')),
                    claim_3_2_ratios={str(x):str(D(x)/base) for x in ('205.554','102.777','68.518')},
                    rounded_other_freq_ratios={'122.531':'not extrapolated from any assigned n',
                                               '154.166':'not extrapolated from any assigned n'},
                    row_n_supplied_3_1=False,
                    coded_3_4_Hz_from_3_1='not evaluated: no row-to-n map')

def calibration():
    assert tokens('<%>a.bc,dx.<->.t.{ch}eey.??.daiin<$>') == ['a', None, None, 't','cheey',None,'daiin']
    assert tokens('<%>a.bc,dx.<->.t.{ch}eey.??.daiin<$>',True) == ['a','bc','dx',None,'t','cheey',None,'daiin']
    assert tokens('ol<a>.x<!copy>.a[ok.ky:oo,ok]r.a@152;b.rai!n')==['ol',None,'x',None,None,None]
    assert positions(tokens('daiin.<->daiin.daiin'),[h('daiin')]*3)==[]
    assert positions(tokens('daiin.?.daiin.daiin'),[h('daiin')]*3)==[]
    assert positions(tokens('daiin.daiin.daiin'),[h('daiin')]*3)==[1]
    assert joined_matches(tokens('op.ch.e.dy'),6,h('pchedy'))==[[1,2,4,False]]
    assert not joined_matches(tokens('op.<~>ch.e.dy'),6,h('pchedy'))
    assert not joined_matches(tokens('op.?ch.e.dy'),6,h('pchedy'))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--inputs',type=Path,required=True,help='Directory with four hash-pinned files')
    ap.add_argument('--author-html',type=Path,help='Optional fixed public snapshot, independent verification of hash lock')
    a=ap.parse_args()
    calibration()
    p=Path(__file__).with_name('printed-loci-lock.json')
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==LOCK
    lock=json.loads(b)
    assert [r['line'] for r in lock] == list(range(1,21))
    assert lock[-1]['optional_digit_free_hash']==h('daiin') and lock[-1]['optional_digit_free_length']==5
    if a.author_html:
        assert verify_html(a.author_html,lock)==20
    print(json.dumps(dict(frequencies=arithmetic(),editions={k:eval_set(read_loci(a.inputs/f,s),lock) for k,(f,s) in PIN.items()}),
                     sort_keys=True,indent=2,ensure_ascii=False))
if __name__ == '__main__': main()
