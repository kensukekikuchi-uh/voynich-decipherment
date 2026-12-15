#!/usr/bin/env python3
"""Independent calculations on the pinned public f49v data, not third-party code."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
import hashlib
import json
import math
from pathlib import Path
import random
import re
from zipfile import ZipFile

A = argparse.ArgumentParser()
A.add_argument("assets", type=Path, help="directory containing pinned archive and Attack 37 files")
args = A.parse_args()
pins = {
    "m43repo.zip": "19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870",
    "m47p37.json": "478b63926aecb9669daf435602ce9c8dce400e76184227949da0c6cdd86c6438",
    "m47p37.py": "9a1d0b398978d03b8812677d117e2f0bc65f5902feb8ddf2e9c262c7f02534ea",
}
for file, digest in pins.items():
    assert hashlib.sha256((args.assets / file).read_bytes()).hexdigest() == digest, file

archives = ZipFile(args.assets / "m43repo.zip")
original = json.loads((args.assets / "m47p37.json").read_bytes())["f49v_acrostic_and_key_analysis"]
source_text = (args.assets / "m47p37.py").read_text(encoding="utf8")
assert "5.42 ± 1.88" in source_text and "p = 0.0008" in source_text
assert "strict" in source_text and "two 3-line" in source_text

def words(s, comma_split=False, alt_last=False):
    s = re.sub(r"<[^>]+>", "", s).strip()
    s = re.sub(r"\[([^\[\]]+)\]", lambda m: m[1].split(":")[-1 if alt_last else 0], s)
    items = re.split(r"[.,\s]+" if comma_split else r"[.\s]+", s)
    return [t for i in items if (t := i.translate(str.maketrans("", "", "?!*[]',")))]

def onset(w):
    return {"qo": "qo-", "ch": "ch-", "sh": "sh-"}.get(
        w[:2], {one: one + "-" for one in "ody"}.get(w[:1], "G-" if w[:1] in tuple("ktpf") else "OTHER")
    )

def f49v(edition):
    suffix = "/data/corpus/" + edition + ".txt"
    entry = next(n for n in archives.namelist() if n.endswith(suffix))
    data = archives.read(entry)
    loci = {}
    for line in data.decode("latin-1").splitlines():
        if not line.startswith("<f49v."):
            continue
        label, _, body = line.partition(">")
        key, role = label[6:].split(",")
        loci[int(key)] = (role, body.strip())
    assert list(loci) == list(range(1, 53))
    assert all(loci[i][0].endswith("L0" if i % 2 else "P0") for i in loci)
    margin = [""] + [loci[i][1] for i in range(1, 53, 2)]
    prose = [""] + [loci[i][1] for i in range(2, 53, 2)]
    return data, margin, prose

def base_stats(c):
    return [
        sum(a == b for a, b in zip(c[1:], c[2:])),
        sum(a == b for a, b in zip(c[1:], c[4:])),
        sum(a == b for a, b in zip(c[18:27], ("qo-", "ch-", "o-") * 3)),
        sum(a == b for a, b in zip(c[18:24], c[21:27])),
    ]

expected = ["qo-", "ch-", "o-", "qo-"]
ref_range = range(18, 22)
other = [range(3, 7), range(11, 15)]
comparison = [list(zip(inds, ref_range)) for inds in other]
first_cycles = [1, 9, 16]
phase_pattern = ["ch-", "o-", "qo-"] * 2

def transfer(vec):
    return [[int(vec[a] == vec[b]) for a, b in pairs] for pairs in comparison]

def calculate(edition):
    data, left, body = f49v(edition)
    w = [""] + [words(s)[0] for s in body[1:]]
    c = list(map(onset, w))
    assert c[18:22] == expected
    cl, wo = transfer(c), transfer(w)
    assert base_stats(c) == [0, 7, 8, 5]
    assert cl == [[0, 0, 0, 1], [0, 0, 0, 0]] and wo == [[0]*4]*2
    if edition == "ZL3b-n":
        assert w[1:] == [p["w1"] for p in original["pairs"]]
        assert c[1:] == original["w1_onset_sequence"]
        assert left[1:] == [p["margin_glyph"] for p in original["pairs"]]
    alternative = {}
    for cut, last in [(True, False), (False, True), (True, True)]:
        ww = [""] + [words(s, comma_split=cut, alt_last=last)[0] for s in body[1:]]
        cc = list(map(onset, ww))
        assert c == cc and transfer(ww) == wo
        alternative[f"cutcomma={cut},lastalt={last}"] = [i for i in range(1, 27) if ww[i] != w[i]]
    literal = [int(c[a] == c[b]) for pairs in comparison for a, b in pairs
               if left[a] == left[b] and left[a] in {"y", "e"}]
    assert literal == [0,0,0,0]
    all_phases = [[sum(a == b for a, b in zip(c[j:j+6], phase_pattern[k:]+phase_pattern[:k]))
                   for k in range(3)] for j in first_cycles]
    assert all_phases == [[1,3,0],[0,4,0],[4,0,0]]
    alternative_phase = sum(a == b for a, b in zip(c[10:15], ("qo-", "ch-", "o-")*2))
    assert alternative_phase == 3
    return {
        "edition_source_sha256": hashlib.sha256(data).hexdigest(),
        "onsets": c[1:],
        "main_rows": [{"ordinal": i, "margin_locus": 2*i-1, "prose_locus":2*i, "margin": left[i], "first": w[i], "onset": c[i]}
                for group in (*other, ref_range) for i in group],
        "counts_adjacent_of_25_lag3_of_23_p3_fit_of_9_p3_lag3_of_6": base_stats(c),
        "transfer_class": cl,
        "transfer_whole_word": wo,
        "exclude_r_vs_192_transfer_class_of_7": sum(cl[0][1:]) + sum(cl[1]),
        "literal_y_e_transfer_only": [sum(literal),len(literal)],
        "all_phases_per_group": all_phases,
        "block1_phase_attempt_on_block2": [alternative_phase,5],
        "word_changed_but_class_and_transfer_unchanged": alternative,
    }

results = {e: calculate(e) for e in ("ZL3b-n", "IT2a-n", "RF1b-e")}
c = results["ZL3b-n"]["onsets"]

# Recompute publisher's shuffle without executing the upstream program.
rng = random.Random(42)
N = 5000
null = []
for _ in range(N):
    t = c.copy()
    rng.shuffle(t)
    null.append(sum(a == b for a,b in zip(t,t[1:])))
mean = sum(null)/N
sd = math.sqrt(sum((x-mean)**2 for x in null)/N)
sim = {"draws": N, "at_or_below_observed": null.count(0), "mean": round(mean,3),
       "pop_sd": round(sd,3), "z": round(-mean/sd,2), "p": null.count(0)/N}
assert [sim[k] for k in ("mean","pop_sd","z","p")] == [
    original[k] for k in ("null_adjacent_same_mean","null_adjacent_same_std","adjacent_repulsion_z_score","adjacent_repulsion_p_value")]
freq = list(Counter(c).values())

@cache
def no_repeat(last, left):
    if not any(left):
        return 1
    return sum(no_repeat(u, left[:u]+(cu-1,)+left[u+1:])
               for u,cu in enumerate(left) if cu>0 and u!=last)

assert sum(freq) == 26
denom = math.factorial(len(c)) // math.prod(math.factorial(x) for x in freq)
numer = no_repeat(-1,tuple(freq))
p = Fraction(numer,denom)
results["adjacent_shuffles_of_one_looked_at_folio_only"] = {
    "initial_freqs": Counter(c), "simulated": sim, "exact": {
        "label_arrangements": denom, "arrangements_with_zero_repeats": numer,
        "mean": str(Fraction(sum(x*(x-1) for x in freq), len(c))),
        "p_fraction": str(p), "p_decimal": float(p)},
    "source_comment_literal": {"mean":5.42,"pop_sd":1.88,"z":-2.88,"p":0.0008},
}
print(json.dumps(results, ensure_ascii=False, indent=2))
