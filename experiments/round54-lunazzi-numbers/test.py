#!/usr/bin/env python3
"""Reruns fixed physical-line and exact-shape envelope; no external modules.
Usage: python3 test.py --workspace /workspace/scratch/8b115cbb0687
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import re

HOLDOUT = ("f1v", "f2r", "f2v", "f3r", "f4r", "f5r", "f8r",
           "f9r", "f16r", "f40v")
INPUTS = {
    "ZL3b": ("voynich-decipherment/ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT2a": ("voynich-decipherment/calendar/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "yale_original": ("voy_marginal/m39_1r_original.jpg", "d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf"),
    "yale_manifest": ("voynich-decipherment/calendar/yale-manifest.json", "317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309"),
}
LOCUS = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.(\d+),([^<>]*)P0>\s+(.*)$")
PLAIN = re.compile(r"[a-z]+")
N = 5

def anchor_rows(text):
    d = {}
    for l in text.splitlines():
        m = LOCUS.match(l)
        if not m:
            continue
        fol, line, locus, raw = m.groups()
        assert (fol, line) not in d
        marked = re.sub(r"<-[^<>]*>", ".", raw)
        marked = re.sub(r"<[^<>]*>", "", marked)
        # Dot inside an alternative in square brackets is a suppressed boundary.
        marked = re.sub(r"\[[^\[\]]+\]", lambda m: m[0].replace(".", "·").replace(",", "‚"), marked)
        marked = re.sub(r"\s", "", marked)
        d[fol, line] = raw, marked
    return d

def all_slots(marked, mode):
    if mode == "split":
        marked = marked.replace(",", ".")
    if mode == "join":
        marked = marked.replace(",", "")
    return [s for s in marked.split(".") if s]

def image_manifest(path):
    data = json.loads(path.read_text())
    labels = [a["label"]["none"][0] for a in data["items"]]
    leaf_in_label = [
        set(int(m) for m in re.findall(r"\b([1-9][0-9]{0,2})[rv]\d*(?![A-Za-z0-9])", l)) for l in labels
    ]
    leaves = set.union(*leaf_in_label)
    return {
       "manifest_ID": data["id"],
       "all_canvases": len(labels),
       "folio_numbered_canvases": sum(bool(ms) for ms in leaf_in_label),
       "distinct_Arabic_folio_numbers": len(leaves),
       "largest_number": max(leaves),
       "unrepresented_1_to_116": sorted(set(range(1,117)) - leaves),
       "labels_without_a_folio_number": [l for l, ms in zip(labels, leaf_in_label) if not ms],
       "catalog_folding_leaves": dict(double=5, triple=3, quadruple=1, sextuple=1),
       "additional_panels_if_counted_as_uniform_fold_width_one_side": (5*1 + 3*2 + 1*3 + 1*5),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    paths = {}
    for key, (p, h) in INPUTS.items():
        paths[key] = a.workspace / p
        if hashlib.sha256(paths[key].read_bytes()).hexdigest() != h:
            raise ValueError(f"{key} input hash mismatch")
    manuscript = {}
    anchor = set()
    for k in ("ZL3b", "IT2a"):
        d = anchor_rows(paths[k].read_text(encoding="utf-8"))
        raw, t = d["f1r", "3"]
        panel = {m: all_slots(t, m) for m in ("conservative", "join", "split")}
        for m, words in panel.items():
            assert PLAIN.fullmatch(words[N-1])
            anchor.add(words[N-1])
        manuscript[k] = {"f1r.3": {"raw_after_locator": raw, "full_groups": panel, "ordinal": N}}
    assert len(anchor) == 1
    token = next(iter(anchor))
    for k in ("ZL3b", "IT2a"):
        d = anchor_rows(paths[k].read_text(encoding="utf-8"))
        man = manuscript[k]
        for mode in ("conservative", "join", "split"):
            lines = Counter()
            slots = Counter()
            simple = Counter()
            positives = []
            for (leaf, line), (_, marked) in d.items():
                if leaf not in HOLDOUT:
                    continue
                lines[leaf] += 1
                v = all_slots(marked, mode)
                for pos, w in enumerate(v, start=1):
                    slots[leaf] += 1
                    simple[leaf] += bool(PLAIN.fullmatch(w))
                    if w == token:
                        positives.append((leaf, int(line), pos))
            assert set(lines) == set(HOLDOUT)
            man[mode] = dict(
                n_lines=sum(lines.values()), slots=sum(slots.values()), plain=sum(simple.values()),
                by_leaf={leaf: [lines[leaf], slots[leaf], simple[leaf]] for leaf in HOLDOUT}, exact=positives
            )
        man["posthoc_all_P0_exact_conservative_excluding_training"] = [
            (leaf, int(line), pos, len(v), v[max(0, pos-2):pos+1])
            for (leaf, line), (_, marked) in d.items()
            if (leaf,line) != ("f1r", "3")
            for v in [all_slots(marked,"conservative")]
            for pos, w in enumerate(v,start=1) if w == token
        ]
    for version in manuscript.values():
        version["f1r.3"]["anchored_token"] = token
    print(json.dumps(
        dict(manuscript=manuscript, catalog=image_manifest(paths["yale_manifest"])),
        indent=2, ensure_ascii=False
    ))
if __name__ == "__main__":
    main()
