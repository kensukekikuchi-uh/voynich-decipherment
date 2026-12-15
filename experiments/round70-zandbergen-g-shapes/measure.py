#!/usr/bin/env python3
"""Zandbergen A2: exact out-of-quire expansions of g, not decipherment."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import itertools
import json
from math import comb, expm1, log1p
from pathlib import Path
import re

PIN = {
    "RF": ("calendar/RF1b-er.txt", "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("calendar/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "VT": ("structure/VT0e-n.txt", "e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426"),
}
LOC = re.compile(r"^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.([A-Za-z0-9]{2})>[ \t]*(.*)$")
HEAD = re.compile(r"^<(f(?:\d+[rv]\d*|Ros))>[ \t]*<!(.*)>")
NOTES = re.compile(r"<[^>]*>")
TEXT = re.compile(r"[a-z]+")
QUALIFIERS = ("y", "dy", "s", "m", "d", "o", "l", "r", "n", "")
VERSION_WORDS = ("strict", "canonical")
PHOTO_EXCLUDE = {44, 45, 46, 93, 94, 95}


@dataclass(frozen=True)
class Word:
    folio: str
    line: int
    n_word: int
    count: int
    role: str
    quire: str
    hand: str
    currier: str
    word: str

    @property
    def position(self):
        return "terminal" if self.n_word == self.count else "internal"

    @property
    def locator(self):
        return [self.folio, self.line, self.n_word]

    @property
    def clean(self):
        return TEXT.fullmatch(self.word) is not None


def load_sources(repo):
    files = {}
    for k, (name, expect) in PIN.items():
        raw = (repo / name).read_bytes()
        assert sha256(raw).hexdigest() == expect, k
        files[k] = raw.decode("latin-1")
    return files


def iter_rows(text, mode="strict"):
    headers = {}
    row = defaultdict(dict)
    for data in text.splitlines():
        if h := HEAD.match(data):
            f, details = h.groups()
            headers[f] = dict(re.findall(r"\$([A-Z])=([A-Za-z0-9]+)", details))
        elif h := LOC.match(data):
            f, n, role, body = h.groups()
            n = int(n)
            txt = NOTES.sub(lambda v: "." if v.group() in ("<~>", "<->") else "", body)
            if mode == "canonical":
                txt = re.sub(r"\[([^]:]+)[^]]*\]", r"\1", txt)
                txt = txt.lower().replace("{","").replace("}","").replace("'","").replace(",","")
            raw = [w for w in txt.strip().split(".") if w]
            meta = headers.get(f, {})
            assert n not in row[f], (f, n)
            row[f][n] = [
                Word(f, n, i, len(raw), role, meta.get("Q","?"), meta.get("H","?"), meta.get("L","?"), w)
                for i, w in enumerate(raw,1)]
    return row


def words(rows):
    return (w for face in rows.values() for ws in face.values() for w in ws)


def block_lookup(rows, key):
    return rows.get(key.folio,{}).get(key.line,[])


def other_edition(w, source, other):
    orig, alt = block_lookup(source,w), block_lookup(other,w)
    if w.n_word>len(orig) or len(orig)!=len(alt) or not alt:
        return None
    j = w.n_word-1
    if not any(0<=k<len(orig) and orig[k].clean and orig[k].word==alt[k].word for k in (j-1,j+1)):
        return None
    return alt[j].word


def eligible_g(w):
    return (w.clean and len(w.word)>1 and w.word.endswith('g') and
            w.word.count('g')==1 and w.role=="P0")


def data_count(ws):
    clean = [w for w in ws if w.clean]
    symbols = ''.join(w.word for w in clean)
    ends = Counter(w.word[-1] for w in clean)
    tg = [w for w in clean if 'g' in w.word]
    d = {
        "loci": len({(w.folio,w.line) for w in ws}),
        "n_raw_slots":len(ws),
        "n_clean_slots":len(clean),
        "ends":dict(ends),
        "all_g":symbols.count('g'), "terminal_g":ends['g'],
        "whole_g":sum(w.word=='g' for w in tg),
        "internal_g":sum(w.word[:-1].count('g') for w in tg),
        "g_sites":[[w.folio,w.line,w.n_word,w.count,w.role,w.position,w.word] for w in tg],
        "adjacent_sequences":{p: {
            "within_all":sum(len(re.findall(f"(?={p})",w.word)) for w in clean),
            "end_group":sum(w.word.endswith(p) for w in clean),
            "end_line":sum(w.word.endswith(p) and w.position=="terminal" for w in clean)}
            for p in ('dg','dy','dd','ddy','gg','g','y','m','s','d')},
    }
    return d


def dial(word, s):
    return word[:-len(s)] if s else word


def keysize(stem):
    return len(stem), "d" if stem.endswith('d') else "other"


def strata(ws):
    hist = defaultdict(Counter)
    for w in ws:
        if not (w.clean and w.role=="P0" and w.quire!="?" and w.currier in ("A","B")):
            continue
        for t in ("y", "dy"):
            if len(w.word)>len(t) and w.word.endswith(t):
                stem=dial(w.word,t)
                key=(w.currier,*keysize(stem),t)
                for q, p in ((None,None), (None,w.position), (w.quire,None), (w.quire,w.position)):
                    c=hist[key+(q,p)]
                    c[None]+=1
                    c[stem]+=1
    return hist


def rarefrac(N,c,m):
    assert 0<=c<=N and 0<=m<=N
    if not c or not m:
        return 0.
    if m > N-c:
        return 1.
    # No draw from c selected types = choose(N-m,c)/choose(N,c).
    return -expm1(sum(log1p(-m/(N-j)) for j in range(c)))


def selfcheck():
    checks = 0
    for n in range(1,8):
        for c in range(n+1):
            for m in range(n+1):
                valid=sum(any(a<c for a in take) for take in itertools.combinations(range(n),m))
                assert abs(valid/comb(n,m)-rarefrac(n,c,m)) < 1e-12
                checks+=1
    return checks


def alleles(hist, w, stem, pos=None):
    key=(w.currier,*keysize(stem))
    data=[]
    for ending in ("y","dy"):
        all_=hist.get(key+(ending,None,pos),{})
        in_q=hist.get(key+(ending,w.quire,pos),{})
        N=all_.get(None,0)-in_q.get(None,0)
        c=all_.get(stem,0)-in_q.get(stem,0)
        data.append((N,c))
    m=min(v[0] for v in data)
    vals=None if not m else [rarefrac(N,c,m) for N,c in data]
    return {"N": [i[0] for i in data], "matching":[i[1] for i in data], "draw":m, "score":vals}


def add_summ(recs):
    rr={}
    for name in ["main","at_same_position"]:
        dd=[r[name] for r in recs if r[name] is not None]
        ss=[d['score'] for d in dd if d['score'] is not None]
        bins=Counter(tuple('-+'[i>0] for i in d['matching']) for d in dd)
        log_count=Counter()
        for d in dd:
            if d['matching'][0]>d['matching'][1]:log_count['more_y']+=1
            if d['matching'][0]<d['matching'][1]:log_count['more_dy']+=1
            if d['matching'][0]==d['matching'][1]:log_count['ties']+=1
        rr[name]={"opportunities":len(dd),"y_dy_presence":{"".join(k):v for k,v in sorted(bins.items())},
                  "counts_compare":dict(log_count),"balanced_opportunities":len(ss),
                  "draw_coverage_gaps":len(dd)-len(ss),
                  "expected_matches": [sum(s[i] for s in ss) for i in range(2)],
                  "mean_expected": [sum(s[i] for s in ss)/len(ss) for i in range(2)] if ss else None,
                  "balanced_directions":dict(Counter(("tie" if abs(a-b)<1e-12 else ("y" if a>b else "dy")) for a,b in ss))}
    rr['independent_written_support']=Counter(
        {t: sum(r['support_currier'] is not None and r['support_currier'][i]>0 for r in recs)
         for i,t in enumerate(QUALIFIERS)})
    rr['hand_y_dy_presence']=dict(Counter("".join('-+'[i>0] for i in r['support_hand'][:2])
                                         for r in recs if r['support_hand'] is not None))
    rr['any_other_quire_y_dy_presence']=dict(Counter("".join('-+'[i>0] for i in r['support_all'][:2])
                                        for r in recs if r['support_all'] is not None))
    rr['n_physical_quires']=len({r['quire'] for r in recs if r['quire']!='?'})
    return rr


def program(repo):
    raw=load_sources(repo)
    books={k: iter_rows(t) for k,t in raw.items()}
    un=iter_rows(raw['RF'],"canonical")
    descriptions={}
    for k, book in books.items():
        data=list(words(book))
        descriptions[k]={key:data_count(w) for key,w in
            (("P0",[v for v in data if v.role=="P0"]),("P_all",[v for v in data if v.role.startswith("P")]),("all",data))}
    descriptions['RF_canonical']={"all": data_count(list(words(un)))}
    indices={}
    cal={}
    case_records={}
    for k,book in books.items():
        ws=list(words(book))
        hist=strata(ws)
        is_g=[w for w in ws if eligible_g(w)]
        indexed=defaultdict(Counter)
        for w in ws:
            if not (w.clean and w.role=="P0" and w.quire!="?"):
                continue
            for typ,t in (("S","*"),("H",w.hand),("C",w.currier)):
                indexed[typ,t,None][w.word]+=1
                indexed[typ,t,w.quire][w.word]+=1
        def score(w, t):
            if w.quire=="?" or t[1]=="?":
                return None
            all_=indexed[t+(None,)]
            sub=indexed[t+(w.quire,)]
            z=w.word[:-1]
            return [all_[z+g]-sub[z+g] for g in QUALIFIERS]
        def comparison(w,stem):
            return {key:None if w.currier not in ('A','B') or w.quire=='?' else alleles(hist,w,stem,pos)
                    for key,pos in (('main',None),('at_same_position',w.position))}
        records=[]
        for w in is_g:
            r={"folio":w.folio,"line":w.line,"n_word":w.n_word,"count":w.count,
               "hand":w.hand,"currier":w.currier,"quire":w.quire,"position":w.position,
               "word":w.word,"stem":w.word[:-1],
               "cross_edition":{i:other_edition(w,book,b) for i,b in books.items() if i!=k},
               "support_all":score(w,("S","*")),"support_hand":score(w,("H",w.hand)),
               "support_currier":score(w,("C",w.currier))}
            r.update(comparison(w,r['stem']))
            if r['main'] is not None:
                assert r['support_currier'][:2]==r['main']['matching']
            records.append(r)
        keys={w.word[:-1] for w in is_g}
        cl={}
        diag=defaultdict(list)
        g_strata={(w.currier,*keysize(w.word[:-1]),w.position) for w in is_g if w.currier in ('A','B')}
        for w in ws:
            if not (w.clean and w.role=="P0" and w.quire!="?" and w.currier in ("A","B") and
                    len(w.word)>1 and w.word.endswith('y')):
                continue
            t="dy" if len(w.word)>2 and w.word.endswith('dy') else "y"
            if w.word=='dy': # avoid using a form ambiguous between disjoint calibration cohorts
                continue
            stem=dial(w.word,t)
            identity=w.currier,*keysize(stem),w.position
            if identity not in g_strata:
                continue
            diag[t].append(comparison(w,stem))
        for t, dd in diag.items():
            cl[t]={}
            for mode in ("main","at_same_position"):
                sim=[e[mode] for e in dd if e[mode] is not None]
                al=[e['score'] for e in sim if e['score'] is not None]
                hh=[e['matching'] for e in sim]
                def direction(x):
                    return "tie" if abs(x[0]-x[1])<1e-12 else ("y" if x[0]>x[1] else "dy")
                cl[t][mode]={"n":len(sim),"n_length_balanced":len(al),"raw":dict(Counter(direction(e) for e in hh)),
                              "balanced":dict(Counter(direction(e) for e in al)),
                              "demonstrated_source_absent":sum(e[('y','dy').index(t)]==0 for e in hh)}
        cal[k]=cl
        def by(field):
            return {u:add_summ([r for r in records if r[field]==u]) for u in sorted({r[field] for r in records})}
        indices[k]={"n":len(records),"n_types":len({r['word'] for r in records}),"comparison":add_summ(records),
                    "n_eligible_stems_d":sum(s.endswith('d') for s in keys), "by_quire":by("quire"),"by_pos":by("position"),
                    "by_stem":{"d":add_summ([r for r in records if r['stem'].endswith('d')]),
                               "other":add_summ([r for r in records if not r['stem'].endswith('d')])}}
        case_records[k]=records
    return {"editions":descriptions,"compare":indices,"masked_controls":cal,
            "cases":case_records,"formula_small_checks":selfcheck(),"qualifiers":QUALIFIERS}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    a=p.parse_args()
    print(json.dumps(program(a.repo),sort_keys=True,indent=2))
