#!/usr/bin/env python3
"""Independent exact ordinal-bound audit; not the authors' z-statistic."""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import hashlib
import io
from itertools import product
import json
from pathlib import Path
import re

MANIFEST="441c61d1a18d44802c2d1f56b81c209f0d7c131f69b4329ebf1eb74953a07bbb"
EARLIER="ae6f98a1718a1394c4615c2ed4e7609fc84f9c9721f5c217bf10b8fed92fef89"
PAGES={"Aries":("f70v1","f71r"),"Taurus":("f71v","f72r1"),"Cancer":("f72r3",),"Leo":("f72v3",)}
EDITIONS=("ZL3b-n.txt","IT2a-n.txt")
GROUPS=(("Aries","Taurus"),("Cancer","Leo"))

def checked(p, sha):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha,p
    return b

def manifest(folder,sha):
    m={}
    for row in checked(folder/"SHA256SUMS",sha).decode().splitlines():
        h,n=row.split(maxsplit=1)
        m[n.strip()]=checked(folder/n.strip(),h)
    return m

def tab(x):
    return list(csv.DictReader(io.StringIO(x.decode()),delimiter="\t"))

def read_labels(data):
    chart=defaultdict(dict)
    keep=set(p for pages in PAGES.values() for p in pages)
    for row in data.decode("utf-8-sig").splitlines():
        if not row.startswith("<f"):
            continue
        right=row.index(">")
        h, sep, kind=row[1:right].partition(",")
        if kind not in ["@Lz","&Lz"]:
            continue
        f=h.split(".",1)[0]
        if f not in keep:
            continue
        assert h not in chart[f]
        val=re.sub(r"<![^>]*>","",row[right+1:].strip())
        val=re.sub(r"\{([a-z]+)\}",r"\1",val).strip()
        chart[f][h]=val
    assert set(chart)==keep
    return chart

def candidates(text, mode):
    # Split raw alternatives only after contextual IVTFF annotation is removed.
    chunks=text.split(",")
    opts=it_choices(len(chunks)-1,mode)
    out=set()
    for vector in opts:
        v="".join(piece+c for piece,c in zip(chunks,vector+("",)))
        groups=tuple(v.split("."))
        if all(re.fullmatch(r"[a-z]+",x) for x in groups):
            out.add(groups)
    return out

def it_choices(k, mode):
    if mode in ["split","join"]:
        return [("." if mode=="split" else "",)*k]
    assert mode=="mixed"
    return product(("", "."),repeat=k)

def create(all_labels, sign, md, blocked):
    known,unknown={},set()
    for p in PAGES[sign]:
        expected=15 if len(PAGES[sign])==2 else 30
        source=all_labels[p]
        assert len(source)==expected
        for k,v in source.items():
            opts=candidates(v,md)
            if not opts or k in blocked[sign]:
                unknown.add(k)
            else:
                known[k]=opts
    assert len(known)+len(unknown)==30
    return known,unknown

def variants(table, whole=False):
    if whole:
        return {k:{".".join(v) for v in options} for k,options in table.items()}
    return {k:{t for v in options for t in v} for k,options in table.items()}

def distinct_triplets(left,right):
    # An alternative to a residual flow network. List options for each token
    # class, then visit any at most once with used label bitmaps.
    a=list(left); b=list(right)
    common=set().union(*left.values()) & set().union(*right.values())
    picks=[]
    for v in sorted(common):
        av=[i for i,x in enumerate(a)if v in left[x]]
        bv=[j for j,y in enumerate(b)if v in right[y]]
        picks.append((v,av,bv))
    picks.sort(key=lambda x:(len(x[1])*len(x[2]),x[0]))
    @lru_cache(None)
    def best(k,A,B):
        if k>=len(picks):
            return ()
        max_tail=min(len(picks)-k,len(a)-A.bit_count(),len(b)-B.bit_count())
        if max_tail==0:
            return ()
        top=()
        token,aidx,bidx=picks[k]
        for i in aidx:
            if (1<<i)&A:
                continue
            for j in bidx:
                if (1<<j)&B:
                    continue
                sol=((a[i],token,b[j]),)+best(k+1,A|(1<<i),B|(1<<j))
                if len(sol)>len(top):
                    top=sol
                    if len(top)>=max_tail:
                        return top
        skip=best(k+1,A,B)
        return skip if len(skip)>len(top) else top
    triplets=best(0,0,0)
    assert len({x[0] for x in triplets})==len({x[1]for x in triplets})==len({x[2]for x in triplets})==len(triplets)
    return {"known_distinct":len(triplets),"shared_token_types":len(common),"one_witness":triplets}

def label_pairing_cap(left,right):
    # Bipartite matching allowing a common token type across several pairs.
    match={}
    def augment(l,seen):
        for r in right:
            if r in seen or not left[l]&right[r]:
                continue
            seen.add(r)
            if r not in match or augment(match[r],seen):
                match[r]=l
                return True
        return False
    return sum(augment(l,set()) for l in left)

def evaluate(A,B):
    a,ua=A; b,ub=B
    left,right=variants(a),variants(b)
    a_wh,b_wh=variants(a,True),variants(b,True)
    out=distinct_triplets(left,right)
    bonus=len(ua)+len(ub)
    out.update(unknown_a=sorted(ua),unknown_b=sorted(ub),standalone_upper=min(30,out["known_distinct"]+bonus),
            no_token_type_cap_upper=min(30,label_pairing_cap(left,right)+bonus),
            whole_known_distinct=distinct_triplets(a_wh,b_wh)["known_distinct"],
            whole_multiplicity_exact_choices=label_pairing_cap(a_wh,b_wh))
    return out

def geometry(by,native):
    C=json.loads(by["f72r3.json"]); L=json.loads(by["f72v3.json"])
    c={row[0]:row[3] for row in C["lines"]}
    l={row[0]:row[3] for row in L["lines"]}
    no_box=set(C["off_image_lines"])
    assert no_box=={"f72r3.13","f72r3.25","f72r3.32"} and all(c[k]is None for k in no_box)
    k1,k2,k3,k4=[f"f72v3.{i}" for i in [9,17,19,32]]
    assert l[k1][2]<l[k2][0]
    assert l[k3][0]<=l[k4][0]<l[k4][2]<=l[k3][2]
    assert l[k3][1]<=l[k4][1]<l[k4][3]<=l[k3][3]
    pairs=[v for v in L["label_links"] if v[0].rsplit(".",1)[0] in {k1,k2,k3,k4}]
    assert len(pairs)==4 and len({x[1]for x in pairs})==1 and all(x[2]=="low" for x in pairs)
    geo_rows=tab(native["locations.tsv"])
    count=Counter((r["panel"],r["local_station"].split("-")[0])for r in geo_rows)
    for p in PAGES["Aries"]+PAGES["Taurus"]:
        assert count[p,"outer"]==10 and count[p,"inner"]==5
    assert len(geo_rows)==60 and len({(r["scan"],r["approx_native_x"],r["approx_native_y"])for r in geo_rows})==60
    assert (C["folio"],L["folio"])==("f72r3","f72v3")
    assert C["canvas"].endswith("/1006203") and L["canvas"].endswith("/1006204")
    assert C["leaf"]==L["leaf"]=="Kz"
    return {"Aries":set(),"Taurus":set(),"Cancer":no_box,"Leo":{k1,k2,k3,k4}},dict(
         earlier_visual_opportunities={p:[count[p,"outer"],count[p,"inner"]] for p in PAGES["Aries"]+PAGES["Taurus"]},
         secondary_off_image_in_geometry_index=sorted(no_box),
         secondary_suspect_leo_boxes={k:l[k] for k in sorted([k1,k2,k3,k4])},
         secondary_leo_pointed_to_same_low_confidence_drawing_count=len(pairs),
         secondary_scope="catalogue and two physical panels; not blind re-identification of all label-to-figure placements")

def controls(table,new,earlier):
    assert new["reference-degrees.tsv"]==earlier["reference.tsv"]
    tokens={sign:[int(r["degree"]) for r in tab(new["reference-degrees.tsv"]) if r["sign"]==sign]
            for sign in ["Aries","Taurus"]}
    assert tokens["Aries"]==tokens["Taurus"]==list(range(1,31))
    left,right=tokens.values()
    numbered={f"a{i}":{str(x)}for i,x in enumerate(left,1)}
    reversed_={f"b{i}":{str(x)}for i,x in enumerate(right[::-1],1)}
    with_badge=lambda D,b:{k:v|{b} for k,v in D.items()}
    fused=lambda D,b:{k:{b+w for w in v} for k,v in D.items()}
    alpha="qwertyuiop"
    rho="asdfghjklz"
    assert not set(alpha)&set(rho)
    # Different bijections than the frozen example: same test property.
    local_cipher=lambda D,s:{k:{x.translate(str.maketrans("0123456789",s)) for x in v} for k,v in D.items()}
    local_lookup=lambda D,s:{k:{x.translate(str.maketrans(s,"0123456789")) for x in v} for k,v in D.items()}
    A,B=local_cipher(numbered,alpha),local_cipher(reversed_,rho)
    variants0={
      "historical_order_invariant":(numbered,reversed_,30,30),
      "synthetic_badge_separate":(with_badge(numbered,"AR"),with_badge(reversed_,"TA"),30,30),
      "synthetic_badge_attached":(fused(numbered,"AR"),fused(reversed_,"TA"),0,0),
      "synthetic_badge_known_normalization":({k:{a[2:]for a in s}for k,s in fused(numbered,"AR").items()}, 
                   {k:{a[2:]for a in s}for k,s in fused(reversed_,"TA").items()},30,30),
      "synthetic_sign_specific_alphabet":(A,B,0,0),
      "synthetic_sign_specific_known_inverse":(local_lookup(A,alpha),local_lookup(B,rho),30,30),
      "repeat_same_mark":({k:{"X"}for k in numbered},{k:{"X"}for k in reversed_},1,30)}
    F={}
    for mode,(a,b,k,m) in variants0.items():
        d=distinct_triplets(a,b)["known_distinct"]; x=label_pairing_cap(a,b)
        assert [d,x]==[k,m]
        F[mode]=[d,x]
    assert table["same_mark_for_thirty_positions"]["whole_label_pairs_with_reuse"]==30
    return F

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("native_images_and_transcriptions",type=Path)
    p.add_argument("numbered_witness_images",type=Path)
    a=p.parse_args()
    M=manifest(a.original,MANIFEST)
    earlier=manifest(a.original.parent/"round41-zodiac-degrees",EARLIER)
    for path in ["PLAN-LOCK","COVERAGE-LOCK","METHOD-LOCK","MIXED-LOCK"]:
        for row in M[path].decode().splitlines():
            h,n=row.split()
            assert hashlib.sha256(M[n]).hexdigest()==h
    by={}
    for row in tab(M["SOURCES.tsv"]):
        if not row["sha256"]:
            continue
        n=row["resource"]
        where=a.numbered_witness_images if n.startswith("bsb-") else a.native_images_and_transcriptions
        by[n]=checked(where/n,row["sha256"])
    old=json.loads(M["result.json"])
    mix=json.loads(M["result-mixed.json"])
    assert not old["published_z_statistics_or_detection_rate_reproduced"]
    sources={e:read_labels(by[e])for e in EDITIONS}
    for pg in sources[EDITIONS[0]]:
        assert set(sources[EDITIONS[0]][pg])==set(sources[EDITIONS[1]][pg])
    blocked,geo=geometry(by,earlier)
    dig={}
    for e in EDITIONS:
        stats={}
        for mode in ["split","join","mixed"]:
            stats[mode]={}
            for s1,s2 in GROUPS:
                cap=evaluate(create(sources[e],s1,mode,blocked),create(sources[e],s2,mode,blocked))
                k=f"{s1}/{s2}"
                if mode=="mixed":
                    B=mix[e][k]
                    assert cap["known_distinct"]==B["known_standalone_distinct"] 
                    assert cap["whole_known_distinct"]==B["known_full_label_distinct"]
                    assert cap["standalone_upper"]==B["standalone_upper_bound_with_unknown"]
                    assert [len(cap["unknown_"+z])for z in "ab"]==[B["unknown_"+z]for z in "ab"]
                else:
                    B=old["native"][e][mode][k]
                    assert cap["known_distinct"]==B["distinct_token_capacity"]==B["cut_certificate_capacity"]
                    assert cap["known_distinct"]+len(cap["unknown_a"])+len(cap["unknown_b"])==B["standalone_token_upper_bound_including_unknown"]
                    assert cap["whole_multiplicity_exact_choices"]==B["whole_label_pairs_with_multiplicity"]
                    assert cap["whole_known_distinct"]==B["whole_label_distinct_forms"]
                    assert all(cap["unknown_"+z]==sorted(B["unknown_"+z])for z in "ab")
                stats[mode][k]=cap
        dig[e]=stats
    # Post-hoc robust envelope, not a reading: allow either edition and any
    # comma interpretation separately at every common Lz location. If
    # either calls a slot unreadable or weakly located, make it unknown.
    def cross(sign):
        A,ua=create(sources[EDITIONS[0]],sign,"mixed",blocked)
        B,ub=create(sources[EDITIONS[1]],sign,"mixed",blocked)
        both={k:A[k]|B[k] for k in A.keys()&B.keys()}
        assert len(both)+len(ua|ub)==30
        return both,ua|ub
    crosscheck={f"{a_}/{b_}":evaluate(cross(a_),cross(b_)) for a_,b_ in GROUPS}
    result=dict(manifest=MANIFEST,files=len(M),pinned_primary_or_geometry_files=len(by),
         earlier_comparator_manifest=EARLIER,
         counts={f:{pg:len(v)for pg,v in D.items()} for f,D in sources.items()},
         geometry=geo, independent_scores=dig, posthoc_cross_edition_and_space_envelope=crosscheck,
         independent_controls=controls(old["historical_and_constructed_controls"],M,earlier),
         published_z_or_detection_reproduced=False)
    print(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True))

if __name__=="__main__":
    main()
