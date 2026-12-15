#!/usr/bin/env python3
"""Reproduce glyph counts/physical source/ordering, not interpretation.
python3 verify.py /path/to/Dovzhenko-Part1.html [--workspace WORKSPACE]
"""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import html
import json
import math
import re

PART1 = "a72e62b7bfa6af0f45c9616919596e03116797207fb8fe9113421f752158f994"
FILES = {
    "ZL3b": ("voynich-decipherment/ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT2a": ("voynich-decipherment/calendar/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "FSG-native": ("voynich-decipherment/calendar/FG2a-n.txt","a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"),
    "CD-native": ("voynich-decipherment/calendar/CD2a-n.txt","edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5"),
    "LSI0d": ("voy_marginal/LSI_ivtff_0d.txt","3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa"),
}
SELECTED = ("f1r","f1v","f58r")
FRESH = ("f8r","f24v","f55r","f73r","f84v","f88r","f104v","f108r")
V1_WORDS = ("dary","dapa","dapo")
V2_WORDS = ("pora","chodano","day")
CLAIMS = {"y":10300,"o":9000,"d":6500,"f":1200,"p":900}
PLAIN = re.compile(r"[a-z]+")
ROW = re.compile(r"^<(f(?:\d+[rv]\d*|Ros))\.(\d+),(.)(\w+)>\s+(.+)$")
SHEET = re.compile(r"^<(f(?:\d+[rv]\d*|Ros))>\s+(.+)$")
MULTI = re.compile(r"cth|ckh|cfh|cph|ch|sh|[a-z]")
PDF_BLOCKS = re.compile(
    r"BLOCK 1 ORIGINAL\s*\([^)]*\)\s*(.*?)\s*BLOCK 2 REVERSE\s*\([^)]*\)\s*(.*?)\s*BLOCK 3 CYRILLIC\b",
    re.S
)

def checked(f, d):
    b = Path(f).read_bytes()
    if hashlib.sha256(b).hexdigest() != d:
        raise ValueError(f"File hash mismatch: {f}")
    return b.decode("utf-8",errors="surrogateescape")

def words(s):
    s = html.unescape(s).strip().split()
    if not all(PLAIN.fullmatch(w) for w in s):
        raise ValueError("document boundary or unusual token")
    return s

def author(raw):
    groups = PDF_BLOCKS.findall(raw)
    assert len(groups)==3
    out = {f: (words(src), words(rv)) for f,(src,rv) in zip(SELECTED,groups)}
    short = {}
    scripts = (
       ("EVAnamed",r"Transliteration of the original:\s*(.*?)\s*Option A"),
       ("FSGnamed",r"FSG System \(First Study Group\).*?Original:\s*(.*?)\s*Reverse:"),
       ("Curriernamed",r"Currier System One of the oldest systems.*?Original:\s*(.*?)\s*Reverse:"),
    )
    # Search exactly characters or whitespace irrespective of visual wraps and remove HTML entities.
    flat = " ".join(html.unescape(raw).split())
    for key,pattern in scripts:
        m=re.search(pattern,flat,re.S)
        if not m:
            # Raw PDF text layer sometimes uses a dash or an item ordinal in the name.
            e={"EVAnamed":"Transliteration of the original:", "FSGnamed":"FSG System (First Study Group)",
               "Curriernamed":"Currier System One of the oldest systems"}[key]
            raise ValueError(f"Short example not extracted: {e}")
        short[key]=words(m[1])
    sh=re.search(r"mirror reflection of the line and search for Slavic roots:\s*(.*?)\s*Line-by-line reconstruction:",flat,re.I)
    assert sh
    return out, short, words(sh[1])

def tline(raw, comma="retain"):
    # Preserve angle-marked drawing interruptions as a boundary. Remove text editor's metadata.
    raw=re.sub(r"<-[^<>]*>",".",raw)
    raw=re.sub(r"<[^<>]*>","",raw).replace("!","")
    raw=re.sub(r"\[[^\[\]]*\]", lambda m:m[0].replace(".","·").replace(",","‚"),raw)
    raw=re.sub(r"\s+","",raw)
    if comma=="split":
        raw=raw.replace(",",".")
    if comma=="joined":
        raw=raw.replace(",","")
    return [w for w in raw.split(".") if w]

def load_roman(t):
    m, r = {}, {}
    for l in t.splitlines():
        if (q:=ROW.match(l)):
            f,i,role,kind,raw=q.groups()
            slot=f,int(i)
            if slot in r:
                raise ValueError(f"duplicate locus: {slot}")
            r[slot]=(kind,raw)
        elif (q:=SHEET.match(l)):
            f, val=q.groups()
            m[f]=dict(re.findall(r"\$([A-Z])=([^\s!>]+)",val))
    return m,r

def key_reverse(source, reported):
    w = [a[::-1] for a in source]
    def against(v):
        return {
            "positions_equal":sum(a==b for a,b in zip(v,reported)),
            "exact_entire":v==reported,
            "multiset_matches":sum((Counter(v)&Counter(reported)).values())
        }
    return {"n_src":len(source),"n_rev":len(reported),"word-internal":against(w),
            "whole-order-reversed":against(w[::-1]),
            "sha_input_words":serial_sha(source),"sha_reported_rev":serial_sha(reported)}

def serial_sha(words):
    return hashlib.sha256((" ".join(words)+"\n").encode()).hexdigest()

def phrase_compare(printed, actual):
    wordrun=[0]*(len(actual)+1)
    best=0
    locs=set()
    for i,w in enumerate(printed,start=1):
        buf=[0]*(len(actual)+1)
        for j,v in enumerate(actual,start=1):
            if w==v:
                n=wordrun[j-1]+1
                buf[j]=n
                if n>best:
                    best=n
                    locs=set()
                if n==best:
                    locs.add((i-n+1,j-n+1))
        wordrun=buf
    return {"printed_tokens":len(printed),"MS_slots":len(actual),"MS_plain":sum(bool(PLAIN.fullmatch(w)) for w in actual),
            "longest_consecutive_exact":best,"longest_positions_first8":sorted(locs)[:8],
            "multiset_upper":sum((Counter(printed)&Counter(actual)).values()),
            "longest_position_matched_prefix":next((n for n,(x,y) in enumerate(zip(printed,actual)) if x!=y),min(len(printed),len(actual))),
            "full_exact":printed==actual}

def freq(r,m,packing,filter_rows,scope):
    letters=Counter()
    kinds=Counter()
    excluded=0
    distinct=set()
    extra=set()
    per_base={}
    for (f,i),(kind,raw) in r.items():
        if not filter_rows(f,kind,m.get(f,{})):
            continue
        dm=re.match(r"f(\d+)",f)
        ident=dm[1] if dm else f
        if dm:
            distinct.add(int(ident))
        else:
            extra.add(f)
        p=per_base.setdefault(ident,Counter())
        kinds[kind]+=1
        w=tline(raw,scope)
        excluded+=sum(not bool(PLAIN.fullmatch(x)) for x in w)
        for x in w:
            if PLAIN.fullmatch(x):
                c=list(x) if packing=="literal" else MULTI.findall(x)
                letters.update(c)
                p.update(c)
    n=sum(letters.values())
    markers={c:letters[c] for c in CLAIMS}
    vs={q: [sum(p.values()),p["d"],p["y"]] for q,p in per_base.items() if sum(p.values())}
    med={}
    for i,k in enumerate(("d","y"),start=1):
        d=sorted(v[i]/v[0] for v in vs.values())
        med[k]=(d[(len(d)-1)//2]+d[len(d)//2])/2 if d else None
    return {"folios":len(distinct),"non_numbered_locus_panels":sorted(extra),"unit_medians_unweighted":med,"locus_count":sum(kinds.values()),"locus_kinds":dict(sorted(kinds.items())),
            "uncertain_word_slots":excluded,"total_units":n,"counts":markers,
            "fractions":{**{c:markers[c]/n if n else None for c in "dypof"},
                          "combined":sum(markers.values())/n if n else None}}

def compare_section(r,m,filter_type):
    groups={}
    def leaf(f):
        m=re.match(r"f(\d+)",f)
        return int(m[1]) if m else 0
    specs = {
      "all": (lambda f,k,z: True),
      "bath": (lambda f,k,z:75<=leaf(f)<=84),
      "other_than_bath": (lambda f,k,z:not(75<=leaf(f)<=84)),
      "pharma": (lambda f,k,z:87<=leaf(f)<=102),
      "other_than_pharma": (lambda f,k,z:not(87<=leaf(f)<=102)),
      "bath_B2": (lambda f,k,z:75<=leaf(f)<=84 and (z.get("L"),z.get("H"))==("B","2")),
      "other_than_bath_B2": (lambda f,k,z:not(75<=leaf(f)<=84) and (z.get("L"),z.get("H"))==("B","2")),
      "herbal_B2": (lambda f,k,z:z.get("I")=="H" and (z.get("L"),z.get("H"))==("B","2")),
      "pharma_B": (lambda f,k,z:87<=leaf(f)<=102 and z.get("L")=="B"),
      "rest_B": (lambda f,k,z:not(87<=leaf(f)<=102) and z.get("L")=="B"),
      "pharma_A1_posthoc": (lambda f,k,z:87<=leaf(f)<=102 and (z.get("L"),z.get("H"))==("A","1")),
      "other_than_pharma_A1_posthoc": (lambda f,k,z:not(87<=leaf(f)<=102) and (z.get("L"),z.get("H"))==("A","1")),
    }
    for name, flt in specs.items():
        pred=lambda f,k,z:flt(f,k,z) and (filter_type=="all" or k=="P0")
        groups[name]={}
        for packing, scope in (("literal","retain"),("clusters","retain"),("literal","split"),("literal","joined")):
            groups[name][packing+"_"+scope]=freq(r,m,packing,pred,scope)
    return groups

def reversal_entropy(r):
    w=[v for kind,raw in r.values() if kind=="P0" for v in tline(raw) if PLAIN.fullmatch(v)]
    rev=[v[::-1] for v in w]
    def g(w,n, across=False):
        w=["".join(w)] if across else w
        return Counter(v[i:i+n] for v in w for i in range(len(v)-n+1))
    def h(c):
        n=sum(c.values())
        return round(-sum(k/n*math.log2(k/n) for k in sorted(c.values())),12)
    d={"tokens": len(w),"word_frequency_histograms_equal":sorted(Counter(w).values())==sorted(Counter(rev).values())}
    for n in (1,2,3):
        a,b=g(w,n),g(rev,n)
        d[n]=dict(within_word_opps=sum(a.values()),within_word_permutes_identity=a==Counter({u[::-1]:c for u,c in b.items()}),
                  within_word_forward_H=h(a),within_word_reverse_H=h(b),
                  full_stream_forward_H=h(g(w,n,True)),full_stream_reverse_H=h(g(rev,n,True)))
    return d

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("part1",type=Path)
    ap.add_argument("--workspace",type=Path,default=Path(__file__).resolve().parents[2])
    a=ap.parse_args()
    inputs={k:checked(a.workspace/p,d) for k,(p,d) in FILES.items()}
    auth,short,short_rev=author(checked(a.part1,PART1))
    ret={
       "part1_internal_reverse":{f:key_reverse(v,z) for f,(v,z) in auth.items()},
       "part1_EVA_short_reverse":key_reverse(short["EVAnamed"],short_rev),
       "part1_posthoc_cross_leaf_printed_original_comparison":{} ,
       "part2_claimed": {"ordered_counts":CLAIMS,"sum":sum(CLAIMS.values()),"n":170000,
                         "fraction":sum(CLAIMS.values())/170000},
       "part1_f1r_first_line":{},
       "transcription_tests":{},
    }
    def other_pairs(x):
        pairs=((SELECTED[0],SELECTED[1]),(SELECTED[0],SELECTED[2]),(SELECTED[1],SELECTED[2]))
        return {f"{p} x {q}":phrase_compare(x[p],x[q]) for p,q in pairs}
    ret["part1_posthoc_cross_leaf_printed_original_comparison"]=other_pairs({k:a for k,(a,b) in auth.items()})
    lsi={}
    for code in "HFC":
        m=re.search(r"^<f1r\.1,@P0;"+code+r">\s+(.+)$",inputs["LSI0d"],re.M)
        assert m
        lsi[code]=tline(m[1], comma="split")
    for code,ver in (("EVAnamed","H"),("FSGnamed","F"),("Curriernamed","C")):
        ret["part1_f1r_first_line"][code]=dict(
             lsi_EVA=phrase_compare(short[code],lsi[ver]), mapped_version="LSI0d;"+ver,
             lsi_first_line_sha=serial_sha(lsi[ver]), published_first_line_sha=serial_sha(short[code]))
    for key in ("FSG-native","CD-native"):
        _,r=load_roman(inputs[key])
        w=tline(r[("f1r",1)][1],comma="split")
        ret["part1_f1r_first_line"][key]={"native_not_EVA":True,"attested_slots":len(w),"first_line_sha":serial_sha(w)}
    for k in ("ZL3b","IT2a"):
        m,r = load_roman(inputs[k])
        j={}
        for f,(print_tokens,rev) in auth.items():
            rs=[(i,kind,raw) for (f0,i),(kind,raw) in r.items() if f0==f]
            j[f]={"record_kinds":dict(Counter(kind for _,kind,_ in rs)),"unique_row_numbers":len({i for i,_,_ in rs}),"tests":{}}
            layer=[(i,raw) for i,kind,raw in rs if kind in ("P0","Pt","Pb")]
            for mode in ("retain","split","joined"):
                q=dict()
                for scop in ("all_paragraph_types","P0_only") + (("first_36_paragraph_rows",) if f=="f58r" else ()):
                    match=(layer if scop=="all_paragraph_types" else
                           [(i,raw) for i,kd,raw in rs if kd=="P0"] if scop=="P0_only" else layer[:36])
                    w=[x for i,t in match for x in tline(t,mode)]
                    q[scop]=phrase_compare(print_tokens,w)
                j[f]["tests"][mode]=q
        targets=V1_WORDS+V2_WORDS
        j["fixed_word_transfer"]={}
        for mode in ("retain","split","joined"):
            allw=[(f,i,pos,w) for (f,i),(kind,t) in r.items() if kind=="P0"
                  for pos,w in enumerate(tline(t,mode),1)]
            ss=[v for v in allw if v[0] in FRESH]
            j["fixed_word_transfer"][mode]={
                 "selected_slots_by_leaf":{f:sum(v[0]==f for v in ss) for f in FRESH},
                 "selected_hits": {word:[v[:3] for v in ss if v[3]==word] for word in targets},
                 "whole_P0_posthoc_hit_counts":{word:sum(v[3]==word for v in allw) for word in targets},
                 "whole_P0_posthoc_loci_first10":{word:[v[:3] for v in allw if v[3]==word][:10] for word in targets},
            }
        j["posthoc_cross_leaf_manuscript_comparison"]=other_pairs({
            f:[w for (p, n), (kind,raw) in r.items() if p==f and kind in ("P0","Pt","Pb") for w in tline(raw)]
            for f in SELECTED
        })
        j["part2_all_locus_types"]=compare_section(r,m,"all")
        j["part2_paragraph_P0_only"]=compare_section(r,m,"P0")
        j["posthoc_entropy_invariance_of_reversal"]=reversal_entropy(r)
        ret["transcription_tests"][k]=j
    print(json.dumps(ret,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
