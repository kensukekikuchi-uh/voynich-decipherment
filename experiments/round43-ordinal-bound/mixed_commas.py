from pathlib import Path
from itertools import product
import argparse
import json
from read_number_bounds import (PAGES, RAW_DIGESTS, EXTRA_UNKNOWN, native_labels, capacity, forms)

def all_forms(text):
    chunks=text.split(",")
    if len(chunks) > 12:
        raise ValueError("unexpected excess of uncertain commas")
    seen=set()
    for variant in product(("", "."), repeat=len(chunks)-1):
        trial="".join(a+b for a,b in zip(chunks,variant+("",)))
        x=forms(trial,"split")
        if x is not None:
            seen.add(x)
    return seen

def possible(data, sign):
    atoms, entire, unknown = {}, {}, set()
    for panel, expected in PAGES[sign].items():
        rows=data[panel]
        if len(rows)>expected:
            raise ValueError("excess opportunities")
        for j in range(expected-len(rows)):
            unknown.add(f"{panel}.missing-{j+1}")
        for locus,value in rows.items():
            variants=all_forms(value)
            if locus in EXTRA_UNKNOWN.get(sign,set()) or not variants:
                unknown.add(locus)
                continue
            atoms[locus]=tuple(sorted({t for option in variants for t in option}))
            entire[locus]=tuple(sorted({".".join(option) for option in variants}))
    return atoms,entire,len(unknown)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir",type=Path)
    args=parser.parse_args()
    out={}
    for file in RAW_DIGESTS:
        data=native_labels(args.input_dir/file)
        stat={}
        for a,b in (("Aries","Taurus"),("Cancer","Leo")):
            a_tokens,a_whole,ua=possible(data,a)
            b_tokens,b_whole,ub=possible(data,b)
            tok=capacity(a_tokens,b_tokens)
            wh=capacity(a_whole,b_whole)
            stat[f"{a}/{b}"]={
                "unknown_a":ua,"unknown_b":ub,
                "known_full_label_distinct":wh["distinct_token_capacity"],
                "known_standalone_distinct":tok["distinct_token_capacity"],
                "standalone_upper_bound_with_unknown":min(30,ua+ub+tok["distinct_token_capacity"]),
                "full_label_upper_bound_with_unknown":min(30,ua+ub+wh["distinct_token_capacity"]),
            }
        out[file]=stat
    print(json.dumps(out, indent=2))

if __name__=="__main__":
    main()
