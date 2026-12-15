#!/usr/bin/env python3
"""Read-only audit: explicit cuts, and order-free necessary head capacities."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import hashlib
from html.parser import HTMLParser
import io
import itertools as it
import json
from pathlib import Path
import re

MANIFEST="7ffd1fbca37c2a01a4e2c693ad38fddeac169ed0353a86a96c48228eb49459a1"

def checked(path, expected):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==expected,path
    return data

def fread(package):
    out={}
    for s in checked(package/"SHA256SUMS",MANIFEST).decode().splitlines():
        sha,name=s.split(maxsplit=1)
        out[name.strip()]=checked(package/name.strip(),sha)
    return out

class Plain(HTMLParser):
    """Parse text nodes rather than locating the raw HTML slice."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tokens=[]
        self.ignored=0
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style"}:
            self.ignored+=1
    def handle_endtag(self,tag):
        if tag in {"script","style"} and self.ignored:
            self.ignored-=1
    def handle_data(self,data):
        if not self.ignored:
            self.tokens.extend(re.findall(r"[A-Za-z]+",data))

def words(doc):
    p=Plain()
    p.feed(doc.decode())
    w=p.tokens
    index=[i for i in range(len(w)-2) if w[i:i+3]==["Vertical","Marginalia","Latin"]]
    assert len(index)==1
    a=index[0]+3
    out=tuple(w[a:w.index("English",a)])
    special=[i for i,v in enumerate(out,1)if v=="Talis"]
    t=tuple(v if v=="Talis" else v.lower() for v in out)
    assert len(t)==36 and special==[10,25,34] and t[34]=="talis" and t[8]=="liber"
    return t

def source_marks(payload):
    data={}
    for line in payload.decode("latin1").splitlines():
        if not line.startswith("<f66r."):
            continue
        header,_,body=line.partition(">")
        label,_,tag=header[1:].partition(",")
        if tag not in {"@L0","+L0"}:
            continue
        n=int(label.partition(".")[2])
        assert n not in data
        data[n]=(tag,re.sub(r"<![^>]*>","",body).strip())
    assert list(data)==list(range(1,50))
    assert [i for i,(tag,_)in data.items() if tag=="@L0"]==[1,16]
    return {i:body for i,(_,body) in data.items()}

def raw_state(body):
    return body if re.fullmatch(r"(?:[a-z]+|@[0-9]+;)",body) else None

def alternatives(body):
    parts=re.split(r"\[([^\]]+)\]",body)
    return {"".join(s) for s in it.product(*(s.split(":") if i%2 else (s,) for i,s in enumerate(parts)))}

def exact_cuts_once(marks, words0):
    """Explicit 1–3 cuts, n=34,m=36: pick the extra positions as a multiset."""
    hits=0
    q=len(marks)
    tested=0
    assert (q,len(words0))==(34,36)
    for a,b in it.combinations_with_replacement(range(q),2):
        phrases={}
        pointer=0
        ok=True
        for i,mark in enumerate(marks):
            n=1+(i==a)+(i==b)
            p=words0[pointer:pointer+n]
            if mark in phrases and phrases[mark]!=p:
                ok=False
                break
            phrases[mark]=p
            pointer+=n
        tested+=1
        hits+=ok
    return {"cuts":tested,"fits":hits}

@lru_cache(None)
def composition_count(n,residue,mx,empty_cap):
    if n==0:
        return int(residue==0)
    if residue>n*mx or residue<max(0,n-empty_cap):
        return 0
    return sum(composition_count(n-1,residue-b,mx,empty_cap-int(not b))
               for b in range(0 if empty_cap else 1,min(residue,mx)+1))

def head_packing_bound(counts,capacity):
    """Minimum silent-position budget in a RELAXATION, not a decoder.

    For each repeated sign class, allocate its frequency as a single load:
    every occurrence of its fixed nonempty expansion uses the same first
    word. Distinct occurrences consume distinct positions in the published
    text, even if two classes use the same first word. We ignore order,
    suffix words, and singleton signs, so a fit here is only necessary.
    A wholly silent class spends its full frequency in the original units.
    """
    bins0=tuple(sorted(capacity,reverse=True))
    items=tuple(sorted((n for n in counts if n>1),reverse=True))
    @lru_cache(None)
    def best(i, bins):
        if i==len(items):
            return 0
        w=items[i]
        answer=w+best(i+1,bins)
        tried=set()
        for j,slot in enumerate(bins):
            if slot<w:
                break
            if slot in tried:
                continue
            tried.add(slot)
            b=list(bins)
            b[j]-=w
            answer=min(answer,best(i+1,tuple(sorted(b,reverse=True))))
        return answer
    return best(0,bins0)

def allocated_title(path,lens):
    intervals=list(it.accumulate(lens,initial=0))
    return [path[next(i for i in range(len(path)) if intervals[i]<x<=intervals[i+1])] for x in [9,10]]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("package",type=Path)
    p.add_argument("raw",type=Path)
    a=p.parse_args()
    M=fread(a.package)
    for loc in ["LOCK","SUP_LOCK","ALIGN_LOCK","PSALM_LOCK"]:
        sha,kind=M[loc].decode().split()
        assert hashlib.sha256(M[kind]).hexdigest()==sha
    source=json.loads(M["sources.json"])
    data={n:checked(a.raw/n,v["sha256"]) for n,v in source["inputs"].items()}
    assert all(len(data[n])==v["bytes"] for n,v in source["inputs"].items())
    w=words(data["author-feb.html"])
    equal_class=tuple(w.index(y)+1 for y in w)
    old=json.loads(M["alignment.json"])
    assert list(equal_class)==old["equal_word_class_code"]
    rawz,rawi=(source_marks(data[f]) for f in ("ZL3b-n.txt","IT2a-n.txt"))
    joint_outer={k:alternatives(rawz[k])|alternatives(rawi[k]) for k in range(1,16)}
    assert all(not joint_outer[j]&joint_outer[k] for j,k in it.combinations(joint_outer,2))
    zl,it2=(tuple(raw_state(src[k])for k in range(1,50)) for src in (rawz,rawi))
    agree=tuple(x if x==y else None for x,y in zip(zl,it2))
    assert [i for i,x in enumerate(agree,1) if x is None]==old["disagreeing_or_uncertain_loci"]
    O={}
    cap=sorted(Counter(equal_class).values(),reverse=True)
    without_case=sorted(Counter(x.lower()for x in w).values(),reverse=True)
    for name,raw in [("ZL3b",zl),("IT2a",it2),("same_reading_only",agree)]:
        c=tuple(x if x is not None else f"local-{i}" for i,x in enumerate(raw,1))
        inner,outer=c[15:],c[:15]
        counts=Counter(inner)
        assert len(set(outer))==15 and {k:counts[k] for k in "oydf"}=={"o":5,"y":4,"d":4,"f":4}
        certificate=head_packing_bound(counts.values(),cap)
        assert certificate>=4
        possibilities=[exact_cuts_once(inner[::step], w) for step in [1,-1]]
        assert possibilities==[{"cuts":595,"fits":0}]*2
        scored=old["readings"][name]
        modes=["1..1; empties<=0","1..3; empties<=0","0..3; empties<=2"]
        checks={}
        for col in ["inside","outside"]:
            checks[col]={}
            for order in ["topdown","bottomup"]:
                rows=[v for v in scored["physical_columns"] if v["direction"]==f"{col}_{order}"]
                assert len(rows)==3 and [r["mode"] for r in rows]==modes
                assert [r["fit"] for r in rows]==[False, col=="outside", col=="outside"]
                assert [r["scoreable_without_length_failure"] for r in rows]==[False,True,True]
                checks[col][order]=[v.get("title_word_group_positions") for v in rows]
        W=scored["combined_columns_weak_control"]
        assert len(W)==24 and len({x["direction"] for x in W})==8
        assert all(not v["fit"] and not v["scoreable_without_length_failure"] for v in W)
        O[name]=dict(inner_distinct=len(counts), outer_distinct=len(set(outer)),high_group_sizes={k:counts[k] for k in "oydf"},
            exact_no_null_compositions_both_directions=possibilities,
            silent_units_lower_bound_head_packing_only=certificate,
            same_if_special_talis_cases_collapsed_head_packing_only=head_packing_bound(counts.values(),without_case),
            original_title_placement_by_mode=checks, combined_directed_column_orderings=8)
    # A text-independent witness: any 36 successive positions can be grouped
    # into six 3-word and nine 2-word chunks in either order. Since all 15
    # signs are distinct, assign each its chunk; output need not be injective.
    n2,n3=9,6; lens=[3]*n3+[2]*n2
    assert sum(lens)==36
    alt=[2]*n2+[3]*n3
    assert sum(alt)==36 and len(lens)==len(alt)==15
    assert max(cap)==6 and sum(x>=4 for x in cap)==3
    # With the author's distinct Talis vs talis, none of the four high
    # groups may be silent if cap <=3. Two groups cannot share a word with
    # at most 6 occurrences, because each would consume >=4 positions.
    pure_bounds=dict(top_latin_multiplicities=cap[:4], latin_types_at_least_4=sum(x>=4 for x in cap),
        high_inner_groups_all_editions=4, unconditionally_excluded_null_caps_within_fixed_expansion=[0,1,2,3],
        applies_to_arbitrary_slot_order_and_output_length=True,
        original_is_not_about_the_entire_proposal=True)
    assert pure_bounds["latin_types_at_least_4"]==3
    stats=dict(article_36_words_verified_without_publishing_text=len(w),
          Talis_positions=[10,25,34],talis_position=35,title_positions=[9,10],
          outside_slots=15,inside_slots=34, available_primary_inputs=len(data),payload_count=len(M),
          r41_frozen_manifest=MANIFEST, per_edition=O, head_bound=pure_bounds,
          slot_counts_before_requiring_equal_words={
              "inside_any_width_1_to_3_no_empty":composition_count(34,36,3,0),
              "inside_width_0_to_3_up_to_two_empty":composition_count(34,36,3,2),
              "outside_width_1_to_3_no_empty":composition_count(15,36,3,0),
              "outside_width_0_to_3_up_to_two_empty":composition_count(15,36,3,2),
              "combined_minimum_nonempty_with_two_nulls":47,
          },
          independent_outer_title_group_choices={
              "topdown_3_then_2":allocated_title(list(range(1,16)),lens),
              "topdown_2_then_3":allocated_title(list(range(1,16)),alt),
              "bottomup_3_then_2":allocated_title(list(range(15,0,-1)),lens),
              "bottomup_2_then_3":allocated_title(list(range(15,0,-1)),alt),
          },
          cross_edition_bracket_options_pairwise_disjoint_for_outer_slots=True,
          exact_author_figure_per_mark_assignment_unavailable=True,
          native_f116v_not_scored_by_segment_algorithm=True)
    print(json.dumps(stats,indent=2,ensure_ascii=False,sort_keys=True))

if __name__=="__main__":
    main()
