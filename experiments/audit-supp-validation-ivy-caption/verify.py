#!/usr/bin/env python3
"""Independently audit the fixed bytes, IVTFF literal comparisons, and gate tallies."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

ROOT_SHA = "23cd6d4890780fe3949b17b259e6af2ad0b311ded01f322ad23ab2b4be575e6b"
MASK_SHA = "719dc29122b7ddb9c315735be19cc820eda442d127f88f210cd5ad9850dd29a2"
NEAR = ("f89r2.2", "f89r2.3", "f89r2.4", "f89r2.5")
NAMES = ("ZL3b-n.txt", "IT2a-n.txt")

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def clear_tags(s):
    out = bytearray()
    i = 0
    while i < len(s):
        if s[i] == ord("<"):
            j = s.find(b">", i + 1)
            if j != -1:
                i = j + 1
                continue
        out.append(s[i])
        i += 1
    return bytes(out).strip()

def table(p):
    out = {}
    for s in p.read_bytes().splitlines():
        tag, sep, after = s.partition(b">")
        if not (sep and tag.startswith(b"<f") and b"," in tag):
            continue
        key, roles = tag[1:].split(b",", 1)
        assert b"." in key and len(roles) == 3
        key = key.decode("ascii")
        assert key not in out
        out[key] = (roles[1:].decode("ascii"), clear_tags(after))
    return out

def tokens(value):
    return value.split(b".")

def literal(path, n):
    rows = table(path)
    f35roles = Counter(k for p, (k, _) in rows.items() if p.startswith("f35v."))
    lead = tokens(rows["f35v.1"][1])[:n]
    middle = tokens(rows["f89r2.4"][1])
    probe = sorted(set(lead + middle + [b"".join(lead), b"".join(middle)]))
    values = {s.decode("ascii"): {"corpus_exact_tokens": 0, "f35v_exact_tokens": 0,
                   "whole_single_token_label_rows": []} for s in probe}
    for p, (role, val) in rows.items():
        ws = tokens(val)
        for word in probe:
            d = values[word.decode("ascii")]
            d["corpus_exact_tokens"] += ws.count(word)
            if p.startswith("f35v."):
                d["f35v_exact_tokens"] += ws.count(word)
            if role.startswith("L") and ws == [word]:
                d["whole_single_token_label_rows"].append(p)
    near_words = {p: tokens(rows[p][1]) for p in NEAR}
    matched = {p: {"first_component": lead[0] in ws,
                  "any_of_fixed_opening_components": bool(set(lead).intersection(ws)),
                  "full_cluster_no_dots": b"".join(lead) == b"".join(ws)}
               for p, ws in near_words.items()}
    assert f35roles == {"P0":21} and all(rows[k][0] == "Lf" for k in NEAR)
    assert all(not any(m.values()) for m in matched.values())
    return {"unique_loci": len(rows), "f35v_roles":dict(f35roles),
            "f35v_fixed_opening":".".join(x.decode("ascii") for x in lead),
            "fixed_label_rows":{p:rows[p][1].decode("ascii") for p in NEAR},
            "surrogate_alignment":matched,"fixed_forms":values}

def read_tsv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def main(a, raw, ivtff, mask):
    assert digest(a/"SHA256SUMS") == ROOT_SHA
    for row in (a/"SHA256SUMS").read_text().splitlines():
        h,f = row.split("  ")
        assert digest(a/f) == h
    for row in (a/"PLAN-LOCK").read_text().splitlines():
        h,f = row.split("  ")
        assert digest(a/f) == h
    sources = read_tsv(a/"sources.tsv")
    assert len(sources)==10
    for s in sources:
        f = s["file"]
        p = raw/f if f.endswith(".jpg") else ivtff/f
        assert digest(p) == s["sha256"]
    assert digest(mask) == MASK_SHA
    obs = {r["id"]:r for r in read_tsv(a/"observations.tsv")}
    assert len(obs)==11
    sets={"external_named":Counter(),"external_foil":Counter()}
    native={}
    for i, row in obs.items():
        # Tally the frozen physical ratings, not independent automated botany.
        w = row["W_reader1"]
        other = row["W_masked"]
        if other not in ("-",w):
            w = "?"
        assert row["W_final"] == w
        first = row["A"]
        leaf = (row["P"],row["B"])
        if first=="Y" and w=="Y" and "Y" in leaf:
            code = "shown"
        elif "N" in (first,w) or leaf==("N","N"):
            code = "not_shown"
        else:
            code = "uncertain"
        if row["set"].startswith("external_"):
            sets[row["set"]][code] += 1
        else:
            native[i]=code
    assert sets["external_named"] == {"shown":3,"not_shown":1,"uncertain":1}
    assert sets["external_foil"] == {"not_shown":3}
    assert native == {"Yale-f35v":"uncertain","Yale-f89r2-fragment35":"not_shown",
                      "Yale-f29r":"not_shown"}
    by_ed = {name: literal(ivtff/name,j+1) for j,name in enumerate(NAMES)}
    n1 = by_ed[NAMES[0]]["fixed_forms"]["saloiinsheol"]
    n2 = by_ed[NAMES[1]]["fixed_forms"]
    assert n1["corpus_exact_tokens"]==1 and n1["whole_single_token_label_rows"]==["f89r2.4"]
    assert n2["saloiin"]["corpus_exact_tokens"]==1
    assert n2["sheol"]=={"corpus_exact_tokens":113,"f35v_exact_tokens":0,
                         "whole_single_token_label_rows":["f73v.7","f89v2.5"]}
    # Independent visual admissions, for this one frozen comparison only.
    # The second has a nearby written slot but its referent or naming role is unknown.
    slots = {"Yale-f35v":"not_located","Yale-f89r2-fragment35":"referent_unestablished"}
    admitted = all(native[k] == "shown" and v == "confirmed_object_name_slot"
                   for k,v in slots.items())
    print(json.dumps({"source_hashes_verified":len(sources),"blind_sheet_hash_verified":True,
         "frozen_manifest_sha":ROOT_SHA,"external_panel_tallies":sets,"native_gate":native,
         "native_name_slot_status":slots,"licensed_name_trials":int(admitted),
         "independent_literal_check":by_ed},ensure_ascii=False,sort_keys=True,indent=2))

if __name__ == "__main__":
    main(*map(Path,sys.argv[1:5]))
