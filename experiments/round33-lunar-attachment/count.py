"""Literal local ring and caption audit. Python 3.10+ standard library.
No image objects or full transcriptions are written by this program.
"""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import re

PINNED = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("structure/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}
HEAD = re.compile(r"<(f\d+[rv]\d*\.\d+),.(\w+)>\s*(.*)")
LEGAL = re.compile("[a-z]+")
F68 = {"f68r1","f68r2","f68r3"}
MOON2 = ["f68r1.37", "f68r2.6"]
MOON3 = MOON2 + ["f68r3.22"]  # geometric supplementary round face
SUN68 = ["f68r1.5","f68r1.6","f68r1.7","f68r2.31"]
SUN70 = "f70r2.19"             # on a different membrane, negative graphic control
SMALL = [f"f67r2.{j}" for j in range(52,64)]

def sha(bs):
    return hashlib.sha256(bs).hexdigest()

def load(base, name):
    path, h = PINNED[name]
    bs = (base/path).read_bytes()
    if sha(bs) != h:
        raise ValueError(f"input revision differs: {path}")
    res={}
    for s in bs.decode("latin1").splitlines():
        if not (m:=HEAD.fullmatch(s)):continue
        loc, cat, txt=m.groups()
        if loc in res:raise ValueError(f"nonunique locus {loc}")
        res[loc]=(cat,txt)
    return res

def parse(t, mode):
    # IVTFF plaintext annotations are not EVA; figure interruption is a separator.
    # Replace the entirety of a bracketed alternative before working on boundaries.
    t=t.replace("<->",".")
    t=re.sub("<[^>]*>","",t)
    t=re.sub(r"\[[^]]*\]|@\d+;","?",t)
    if mode == "split":t=t.replace(",",".")
    if mode == "join": t=t.replace(",","")
    parts=re.split(r"(\.|,)",t)
    words=[];masked=0
    for i in range(0,len(parts),2):
        tx=parts[i].strip()
        if not tx:
            continue
        avoid=(mode=="strict" and ((i>0 and parts[i-1]==",") or (i+1<len(parts) and parts[i+1]==",")))
        if avoid or not LEGAL.fullmatch(tx):
            masked+=1
        else:
            words.append(tx)
    return words,masked

def threshold(seq):
    return {w for w in seq if len(w)>=4}

def control(moons, suns, stars):
    return sorted(set.intersection(*(threshold(m)for m in moons))-threshold(suns)-threshold(stars))

def ranges(records, mode):
    actual={}
    idx={}
    for l in MOON3+[SUN70]+SUN68+SMALL:
        c,t=records[l]
        idx[l]=c
        actual[l]=parse(t,mode)
    assert [idx[l]for l in MOON3+[SUN70]]==["Cc"]*4
    assert idx[SUN68[-1]]=="Cc" and all(idx[l]=="Pb"for l in SUN68[:-1])
    assert all(idx[l]=="Ls"for l in SMALL)
    stellar=[(l,t)for l,(c,t)in records.items()if c=="Ls"and l.split(".")[0]in F68]
    sun=list(itertools.chain.from_iterable(actual[l][0]for l in SUN68))
    star=list(itertools.chain.from_iterable(parse(t,mode)[0]for l,t in stellar))
    one=[actual[l][0]for l in MOON3]
    pairs={"/".join(k):sorted(threshold(a)&threshold(b))
           for (k0,a),(k1,b) in itertools.combinations(zip(MOON3,one),2)for k in [(k0,k1)]}
    same3=set.intersection(*(set(s)for s in one))
    same2=set(one[0])&set(one[1])
    candidate=control(one,sun,star)
    # Artificial positive and its foil: unseen sentinel already excluded from all data.
    w="zzorbl"
    assert not any(w in h for h in [*one,sun,star])
    assert w in control([q+[w]for q in one],sun,star)
    assert w not in control([q+[w]for q in one],sun+[w],star)
    byword=Counter()
    enabled=0
    uncertain=set()
    byword_set={}
    for l in SMALL:
        aw,u=actual[l]
        ws=threshold(aw)
        enabled+=bool(aw)
        if u or not aw:uncertain.add(l)
        byword.update(ws)
        for w in ws:byword_set.setdefault(w,set()).add(l)
    M=max(byword.values(),default=0)
    # Favorable upper bound: every obscured/blank count could conceal the same
    # candidate, avoiding duplicate credits for a visible hit in that field.
    U=max([len(uncertain)]+[len(uncertain|v)for v in byword_set.values()])
    return {"moon_counts_tokens_masked":{l:[len(actual[l][0]),actual[l][1]]for l in MOON3},
            "sun_counts_tokens_masked":{l:[len(actual[l][0]),actual[l][1]]for l in SUN68+[SUN70]},
            "native_stellar_label_opportunities":len(stellar),"legible_native_stellar_words":len(star),
            "literal_pairs_min4":pairs,
            "literal_three_common_no_size_cut":sorted(same3),
            "literal_two_common_no_size_cut":sorted(same2),
            "counterfactual_three_filter_results":candidate,
            "counterfactual_two_filter_results":control(one[:2],sun,star),
            "small_faces_upper_bound":{
               "loci_including_border_and_unlocalized":len(SMALL),"loci_with_any_legal_word":enabled,
               "loci_uncertain":sorted(uncertain),"max_observed_single_word_slots_min4":M,
               "words_sharing_observed_max_if_tied":sum(v==M for v in byword.values()),
               "max_even_if_every_uncertain_slot_conceals_same_word":U},
            "exact_shape_eligibility_count_discovery":2,
            "primary_candidate_gate":"NOT_ENTERED (third annulus is not a tapered crescent)"}

def selftest():
    assert parse("aa.<!09:30>ab,cd.fgh.[xx:yy].@172;yo.zry","strict")==(["aa","fgh","zry"],4)
    assert parse("aa.ab,cd.fgh","split")==(["aa","ab","cd","fgh"],0)
    assert parse("aa.ab,cd.fgh","join")==(["aa","abcd","fgh"],0)
    assert parse("ab.{cd}.ef","strict")==(["ab","ef"],1)
    assert parse("aw..ol<->ch","strict")==(["aw","ol","ch"],0)

if __name__=="__main__":
    selftest()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("research",type=Path)
    a=p.parse_args()
    out={}
    for key in PINNED:
        raw=load(a.research,key)
        out[key]={mode:ranges(raw,mode)for mode in ("strict","split","join")}
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False))
