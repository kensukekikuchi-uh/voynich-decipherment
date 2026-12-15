#!/usr/bin/env python3
"""Frozen position-transfer test of M2's air/ain spelling split; not a key."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import argparse
import json
import math
import random
import re

PIN = {
    "RF1b-er": ("calendar/RF1b-er.txt", "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
    "ZL3b-n": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT2a-n": ("calendar/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}
LOC=re.compile(r"^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.(..)>[ \t]*(.*)$")
HEAD=re.compile(r"^<(f(?:\d+[rv]\d*|Ros))>[ \t]*<!(.*)>")
SURFACE=re.compile("[a-z]+")
NORMAL=str.maketrans({"g":"y","j":"d","x":"s","v":"a","z":"ch","u":"an","b":"y"})
NOTES=re.compile(r"<[~-]>|<[^>]*>")
PRI='m2-rn-2026-12-16|'
PHOTOS=("f7r","f31v","f57r","f77v","f82r","f104v","f112r")
PAIR=re.compile(r"([a-z]*)ai([rn])$")
M2_FIN=re.compile(r"(i*)([rn])$")

def blocks(w):
    i=0
    for j,c in enumerate(w[:-1],1):
        d=w[j]
        if c in "lmnr" or c=="i" and d not in "ilmnr" or c in "oay" and d not in "ilmnrktfp" and c+d!="oe":
            yield (i,j,w[i:j])
            i=j
    yield(i,len(w),w[i:])

def parse(text):
    headers={}
    for line in text.splitlines():
        m=HEAD.match(line)
        if m:
            p,t=m.groups()
            headers[p]={k:v for k,v in re.findall(r"\$([A-Z])=([A-Za-z0-9]+)",t)}
            continue
        m=LOC.match(line)
        if m:
            p,i,t,body=m.groups()
            txt=NOTES.sub(lambda m:"." if m[0] in ("<~>","<->") else "",body)
            yield p,int(i),t,headers.get(p,{}),txt.strip()

def original_units(txt, mode):
    if mode=="canonical":
        txt=re.sub(r"\[([^]:]+)[^]]*\]",r"\1",txt)
        txt=txt.replace("{","").replace("}","").replace("'","").lower().replace(",","")
    return [u for u in txt.split(".") if u]

def physical_leaf(face):
    if face.startswith(("f85","f86")) or face=="fRos":return "85/86"
    return re.match(r"f(\d+)",face)[1]

def fold(leaf):
    return sha256((PRI+leaf).encode()).digest()[0] % 2

@dataclass(frozen=True)
class Obs:
    face:str
    q:str
    idx:int
    pos:int
    last:bool
    w:str
    start:int
    stop:int
    block_index:int
    stem:str
    is_inner:int
    yn:int
    @property
    def leaf(self):return physical_leaf(self.face)

def sample(rows,mode):
    valid={}
    rawidx={}
    for f,i,t,h,tx in rows:
        if t!="P0":continue
        words=original_units(tx,mode)
        clean=[u.translate(NORMAL) if SURFACE.fullmatch(u) else "" for u in words]
        valid[f,i]=clean
        # The apparent last word is indexed before omitting ambiguous candidates.
        for ordinal,w in enumerate(clean,1):
            if not w:continue
            perword=list(blocks(w))
            for j,(l,r,b) in enumerate(perword,1):
                m=PAIR.fullmatch(b)
                if not m:continue
                x=Obs(f,h.get("Q","?"),i,ordinal,ordinal==len(words),w,l,r,j,b[:-1],int(j<len(perword)),int(b[-1]=="n"))
                rawidx[(f,i,ordinal,j)]=x
    return list(rawidx.values()),valid

def calibration(rows):
    types=Counter(u.translate(NORMAL) if SURFACE.fullmatch(u) else "?"
            for *_,txt in rows for u in original_units(txt,"canonical"))
    unknown=types.pop("?",0)
    number=Counter()
    suffixes=Counter()
    by_role=defaultdict(Counter)
    for w,n in types.items():
        bb=list(blocks(w))
        number[len(bb)]+=n
        for k,(_,_,b) in enumerate(bb):
            m=M2_FIN.search(b)
            if m:
                ilen=len(m[1])
                suffixes[ilen,m[2]]+=n
                section="written-end" if k+1==len(bb) else "inside"
                by_role[section][ilen,m[2]]+=n
    inprint=[[6819,140],[610,1729],[162,4148],[2,166]]
    assert (sum(types.values()),len(types),sum(k*n for k,n in number.items()),unknown)==(37760,8510,50183,88)
    assert number=={1:26747,2:9725,3:1174,4:106,5:8}
    joint=[[suffixes[i,g] for g in "rn"] for i in range(4)]
    # H(sign | i) for the author's Table 4, on covered classes only.
    z=sum(sum(n) for n in inprint)
    H=lambda v: -sum(c/sum(v)*math.log2(c/sum(v)) for c in v if c)
    return {"readable_written_words":sum(types.values()),"unreadable_written_words":unknown,"types":len(types),
        "block_tokens":sum(k*n for k,n in number.items()),"tokens_by_block_count":dict(sorted(number.items())),
        "paper_table4_r_n_by_i_0_to_3":inprint,"broad_all_M2_suffixes_r_n_by_i_0_to_3":joint,
        "broad_suffixes_4_and_over":{f"{i}{g}":n for (i,g),n in sorted(suffixes.items()) if i>=4},
        "broad_table_diff_vs_paper_unknown_validity": [[o-p for o,p in zip(obs,ref)] for obs,ref in zip(joint,inprint)],
        "author_table4_residual_sign_entropy_bits_per_observed_rn":sum(sum(v)*H(v) for v in inprint)/z,
        "author_table4_one_i_only_entropy_bits_per_observed_rn":H(inprint[1]),
        "broad_same_shape_after_0_1_2_3_i_by_role":{s:[[c[i,g] for g in "rn"] for i in range(4)] for s,c in by_role.items()}
    }

def base_fit(data):
    whole=(sum(r.yn for r in data)+.5)/(len(data)+1)
    stem=defaultdict(Counter); qs=defaultdict(Counter)
    for r in data:
        stem[r.stem][r.yn]+=1
        qs[(r.q,r.stem)][r.yn]+=1
    def logit_base(r):
        a=stem.get(r.stem,{})
        p=(a.get(1,0)+4*whole)/(sum(a.values())+4)
        b=qs.get((r.q,r.stem),{})
        p=(b.get(1,0)+6*p)/(sum(b.values())+6)
        return math.log(p/(1-p))
    return logit_base

def logistic(x):
    if x>=0:return 1/(1+math.exp(-x))
    z=math.exp(x)
    return z/(1+z)

def off(train,baseline,role):
    b=[(baseline(r),r.yn) for r in train if r.is_inner==role]
    if not b:return 0.0
    left,right=-30.0,30.0
    for _ in range(70):
        mid=(left+right)*.5
        dl=sum(y-logistic(x+mid) for x,y in b)-5*mid
        if dl>0:left=mid
        else:right=mid
    return (left+right)*.5

def counts(data):
    return {"n":sum(r.yn for r in data),"r":sum(1-r.yn for r in data),"count":len(data)}

def by_cell(data):
    return {"inside":counts([r for r in data if r.is_inner]),"written_end":counts([r for r in data if not r.is_inner])}

def summary_gain(gains):
    byleaf=defaultdict(lambda:[0.,0])
    for leaf,b,n in gains:
        byleaf[leaf][0]+=b
        byleaf[leaf][1]+=n
    values=list(byleaf.values())
    if not values:return (None,[None,None],0)
    s=sum(x[0] for x in values)/sum(x[1] for x in values)
    rng=random.Random(581609)
    ci=[]
    for _ in range(2000):
        z=rng.choices(values,k=len(values))
        ci.append(sum(x[0] for x in z)/sum(x[1] for x in z))
    ci.sort()
    return (s,[ci[49],ci[1949]],len(values))

def held(data,bootstrap=True):
    outputs=[]; gains=[]; other=defaultdict(list)
    for hold in (0,1):
        dev=[r for r in data if fold(r.leaf)!=hold]
        test=[r for r in data if fold(r.leaf)==hold]
        assert {r.leaf for r in dev}.isdisjoint(r.leaf for r in test)
        base=base_fit(dev)
        delta=[off(dev,base,role) for role in (0,1)]
        before=after=0.
        for r in test:
            x=base(r)
            v=logistic(x)
            z=logistic(x+delta[r.is_inner])
            lb=math.log2(v if r.yn else 1-v)
            la=math.log2(z if r.yn else 1-z)
            before+=lb
            after+=la
            tup=(r.leaf,la-lb,1)
            gains.append(tup)
            other["line_end" if r.last else "line_interior"].append(tup)
        outputs.append({"held_fold":hold,"dev_count":len(dev),"held_count":len(test),
         "held_rates":by_cell(test),"fitted_logodds_added_written_end_inside":delta,
         "logloss_base_bits_per_item":-before/len(test),"logloss_full_bits_per_item":-after/len(test),
         "mean_gain_bits_per_item":(after-before)/len(test)})
    gain,bounds,leaves=summary_gain(gains)
    ds=[r["fitted_logodds_added_written_end_inside"] for r in outputs]
    out={"folds":outputs,"all_mean_gain_bits_per_item":gain,"whole_leaf_cluster_bootstrap_ci95":bounds,
         "leaves":leaves,"partition":by_cell(data),
         "locked_gain_gate_without_matched_effect":gain>=.01 and bounds[0]>0 and min(f["mean_gain_bits_per_item"] for f in outputs)>0 and (ds[0][1]-ds[0][0])*(ds[1][1]-ds[1][0])>0}
    if bootstrap:
        out["frozen_predictions_scored_by_written_line_position"]={k:summary_gain(v) for k,v in other.items()}
    return out

def matched(data):
    strata=defaultdict(Counter)
    for r in data:strata[r.face,r.stem][r.is_inner,r.yn]+=1
    tested=0; n0=n1=0; obs=ex=lo=hi=0.
    for t in strata.values():
        a,b,c,d=(t[1,1],t[1,0],t[0,1],t[0,0])
        if not (a+b and c+d and a+c and b+d):continue
        t=a+b+c+d
        tested+=1
        n0+=c+d
        n1+=a+b
        obs+=a
        ex+=(a+b)*(a+c)/t
        lo+=a*d/t
        hi+=b*c/t
    return {"informative_face_x_stem_strata":tested,"matched_inside":n1,"matched_written_end":n0,
        "observed_inside_has_n":obs,"expected_inside_has_n_given_margins":ex,
        "common_odds_ratio_inside_to_written_end":lo/hi if hi else None}

def synth(k):
    rng=random.Random(831609)
    seq=[]
    for leaf in range(1,61):
        for i in range(50):
            j=i%2
            yy=rng.random()<(.2+.6*j if k else .55)
            seq.append(Obs(f"f{leaf}r",chr(65+leaf%6),i+1,1,False,"-",0,1,1,"s"+str(i%5),j,int(yy)))
    return held(seq,bootstrap=False)

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("repo",type=Path)
    arg.add_argument("--addresses",type=Path)
    o=arg.parse_args()
    data={}
    sight={}
    overall={}
    for name,(p,digest) in PIN.items():
        b=(o.repo/p).read_bytes()
        assert sha256(b).hexdigest()==digest, name
        rows=list(parse(b.decode("latin-1")))
        if name=="RF1b-er":overall=calibration(rows)
        for mode in ("strict","canonical") if name=="RF1b-er" else ("strict",):
            rows2,words=sample(rows,mode)
            data[name,mode]=rows2
            sight[name,mode]=words
    res={f"{sn}_{mode}":{"prediction":held(d),"matched":matched(d)} for (sn,mode),d in data.items()}
    primary=res["RF1b-er_strict"]
    offsets=[f["fitted_logodds_added_written_end_inside"] for f in primary["prediction"]["folds"]]
    cond=primary["matched"]["observed_inside_has_n"]-primary["matched"]["expected_inside_has_n_given_margins"]
    primary["combined_gate"]=bool(primary["prediction"]["locked_gain_gate_without_matched_effect"] and
                                 all((inside-end)*cond>0 for end,inside in offsets))
    reference_pool=[k for k in data["RF1b-er","strict"] if k.face in PHOTOS]
    common=[]
    for r in reference_pool:
        ids=[sight[k,"strict"].get((r.face,r.idx),[]) for k in PIN]
        # No reindex into a different ordinal if written-word boundaries disagree between editions.
        if all(len(z)==len(ids[0]) and z[r.pos-1]==r.w for z in ids):
            common.append(r)
    by={}
    order=lambda v: (PHOTOS.index(v.face),v.idx,v.pos,v.block_index)
    for loc in (0,1):
        for y in (0,1):
            opts=sorted((k for k in common if k.yn==y and k.is_inner==loc),key=order)
            key=("inside" if loc else "terminal")+"-"+("n" if y else "r")
            by[key]={"eligible_total":len(opts),"first_options":[vars(v) for v in opts[:8]]}
    if o.addresses:o.addresses.write_text(json.dumps(by,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({"fixed_controls":{"known_positional_dependency":synth(True),"known_no_positional_dependency":synth(False)},
        "calibration":overall,"prediction_tests":res,"image_address_candidates":by},indent=2,ensure_ascii=False))

if __name__=="__main__":main()
