#!/usr/bin/env python3
"""Recheck fixed text/count inputs independently; does not attempt readings."""
import hashlib
import csv
import json
from pathlib import Path
import string
import sys

H = "cb14d776fa6a752afa4a29f97725819c91f5b7b21b87973d4a0d711e8399c0df"
HOLD = set("f1v f2r f2v f3r f4r f5r f8r f9r f16r f40v".split())
ANCHOR = ("f1r",3)
WSFILES = {
    "Yale1r": "voy_marginal/m39_1r_original.jpg", "ZL3b":"voynich-decipherment/ZL3b-n.txt",
    "IT2a":"voynich-decipherment/calendar/IT2a-n.txt",
    "YaleIIIF":"voynich-decipherment/calendar/yale-manifest.json",
}
CACHEFILES = {
    "Lunazzi5":"luna5.html","Lunazzi5Figure8":"l5f008.jpg","Lunazzi24":"luna24.html",
    "Lunazzi24Thumb13":"l24p13.jpg","YaleCollation":"yale-collation.html",
    "Malermi":"malermi.json","Malermi75":"m75.jpg","Gloss-e":"gloss50.html","Gerson":"gerson.html",
}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def loci(path):
    out={}
    for raw in path.read_text(encoding="utf-8").splitlines():
        tag, sep, tail=raw.partition(">")
        if not (sep and tag.startswith("<f") and tag.endswith("P0") and "," in tag):
            continue
        loc, role=tag[1:].split(",",1)
        leaf, ordinal=loc.rsplit(".",1)
        if not leaf[1:2].isdigit():
            continue
        key=(leaf,int(ordinal))
        assert key not in out
        out[key]=tail.strip()
    return out

def words(txt, mode):
    # Scan actual character structure instead of the original substitutions.
    blocks=[]
    word=[]
    bracket=False
    i=0
    while i < len(txt):
        c=txt[i]
        if c == "<":
            j=txt.index(">",i)
            brk=txt[i+1:i+2]=="-"
            i=j
            if brk and word:
                blocks.append("".join(word))
                word.clear()
        elif c == "[":
            bracket=True
            word.append(c)
        elif c == "]":
            bracket=False
            word.append(c)
        elif c in ".," and not bracket:
            if c == "." or mode == "split":
                if word:
                    blocks.append("".join(word))
                    word.clear()
            elif mode == "hold":
                word.append(c)
        elif not c.isspace():
            word.append(c)
        i+=1
    if word:
        blocks.append("".join(word))
    return blocks

def run(path):
    found=loci(path)
    exact={}
    for mode in ("hold","split","join"):
        anchor=words(found[ANCHOR],mode)
        assert anchor[3:6] == ["ykaiin","shod","cthoary"]
        references=[words(text,mode) for (leaf,_),text in found.items() if leaf in HOLD]
        exact[mode]={"retained_text_rows":len(references),
                "slots":sum(len(row) for row in references),
                "exact_hits":sum(row.count("shod") for row in references)}
    assert exact["hold"]["retained_text_rows"] == 128
    hits=[]
    for (leaf,line),v in found.items():
        if (leaf,line)==ANCHOR:
            continue
        for j,w in enumerate(words(v,"hold"),1):
            if w=="shod":
                hits.append([leaf,line,j])
    assert len(hits)==10
    return {"same_anchor":words(found[ANCHOR],"hold"),"held_loci":exact,
            "posthoc_exact_token_positions":hits}

def label_numbers(line):
    grabbed=set()
    for word in line.translate(str.maketrans({c:" " for c in "()[]"})).split():
        pre=""
        for c in word:
            if c in string.digits:
                pre+=c
            else:
                break
        if pre and word[len(pre):len(pre)+1] in ("r","v") and \
             all(k in string.digits for k in word[len(pre)+1:]):
            grabbed.add(int(pre))
    return grabbed

def main(package, workspace, cache):
    assert digest(package/"SHA256SUMS")==H
    for line in (package/"SHA256SUMS").read_text().splitlines():
        h,p=line.split("  ")
        assert digest(package/p)==h
    with (package/"sources.tsv").open() as f:
        ss={row["label"]:row for row in csv.DictReader(f,delimiter="\t")}
    paths={n:workspace/p for n,p in WSFILES.items()} | {n:cache/p for n,p in CACHEFILES.items()}
    for name,p in paths.items():
        assert digest(p)==ss[name]["observed_snapshot_SHA256_if_frozen"]
    results={k:run(paths[k]) for k in ("ZL3b","IT2a")}
    expected={
      "ZL3b":{"hold":828,"split":897,"join":828},
      "IT2a":{"hold":884,"split":884,"join":884},
    }
    for k,modes in expected.items():
        for mode,n in modes.items():
            assert results[k]["held_loci"][mode] == {"retained_text_rows":128,"slots":n,"exact_hits":0}
    assert results["ZL3b"]["posthoc_exact_token_positions"]==results["IT2a"]["posthoc_exact_token_positions"]
    data=json.loads(paths["YaleIIIF"].read_bytes())
    labels=[item["label"]["none"][0] for item in data["items"]]
    counts=[label_numbers(label) for label in labels]
    union=set().union(*counts)
    assert (len(labels),sum(bool(c) for c in counts),len(union),max(union))==(213,204,102,116)
    no=sorted(set(range(1,117))-union)
    assert no==[12,59,60,61,62,63,64,74,91,92,97,98,109,110]
    dual=sorted(label for label,ids in zip(labels,counts) if ids=={85,86})
    assert len(dual)==2
    # Parsing digital labels says nothing about the number of physical leaves.
    numbering={"manifest_total_canvases":len(labels),"identified_foliation_canvases":sum(bool(c) for c in counts),
              "distinct_numbers_in_canvas_labels":len(union),"max_label_number":max(union),
              "missing_number_labels":no,"foldout_85_86_has_two_ids_in_each_of":dual}
    print(json.dumps({"frozen_manifest_sha":H,"input_files_from_original_pins":len(paths),
         "numeral_occurrence_checks":results,"numbering_only":numbering},indent=2,sort_keys=True,ensure_ascii=False))

if __name__ == "__main__":
    main(*map(Path,sys.argv[1:4]))
