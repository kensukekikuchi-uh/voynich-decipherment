#!/usr/bin/env python3
"""Verify fixed photos/edition bytes, replay the frozen observation ledger and IVTFF role counts."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

def heading_parse(path, faces):
    pattern = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.(\d+),.([A-Za-z][A-Za-z0-9]*)>\s*(.*)$")
    loci = defaultdict(list)
    seen = set()
    for line in path.read_text(encoding="latin-1").splitlines():
        m = pattern.fullmatch(line)
        if not m:
            continue
        face, num, role, data = m.groups()
        if face not in faces:
            continue
        loc = face, int(num)
        if loc in seen:
            raise ValueError(f"duplicate locus {loc} in {path.name}")
        seen.add(loc)
        loci[face].append((int(num), role, data))
    if set(loci) != set(faces):
        raise ValueError(f"missing specified face(s) in {path.name}: {set(faces) - set(loci)}")
    return {
        face: {
            "roles": dict(Counter(role for _, role, _ in rows)),
            "plant_fragment_labels": {
                f"{face}.{num}": re.sub(r"<![^>]*>", "", data).strip()
                for num, role, data in rows if role == "Lf"
            }
        } for face, rows in loci.items()
    }

def state(row):
    # Infer strict-vector result, not identification of the animal or plant.
    statuses = [row["animal_one"], row["mouth_leaf"], row["root_contact"], row["root_is_body"]]
    goals = ("yes", "yes", "yes", "no")
    comparable = ["yes" if a == "yes_visual" else a for a in statuses]
    if any(a != "?" and a != b for a, b in zip(comparable, goals)):
        return "inconsistent"
    if "?" in statuses:
        return "unresolved"
    return "compatible"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", required=True, type=Path)
    p.add_argument("--text-only", action="store_true", help="skip hash verification of images and their source manifest")
    a = p.parse_args()
    meta = json.loads((HERE/"sources.json").read_text(encoding="utf-8"))
    with (HERE/"observations.tsv").open(newline="", encoding="utf-8") as f:
        ledger = list(csv.DictReader(f, delimiter="\t"))
    faces = [row["id"] for row in ledger]
    if len(set(faces)) != len(ledger):
        raise ValueError("Duplicate observation")
    roles = {}
    for item in meta["content"]:
        if a.text_only and item["type"] != "transcription":
            continue
        file = a.inputs/item["file"]
        got = hashlib.sha256(file.read_bytes()).hexdigest()
        if got != item["sha256"]:
            raise ValueError(f"{item['id']}: SHA256 {got} != {item['sha256']}")
        if item["type"] == "transcription":
            roles[item["id"]] = heading_parse(file, faces)
    strict = {row["id"]: state(row) for row in ledger}
    heldout = [row for row in ledger if row["set"] == "heldout"]
    anchor_disc = [row["id"] for row in ledger if row["set"] == "discovery" and row["anchor"] == "A"]
    anchor_held = [row["id"] for row in heldout if row["anchor"] == "A"]
    result = {
        "source_method": "fixed handwriting/photo observation ledger, not automated morphology recognition",
        "mnhn_fixed_missing_not_scored": [item["id"] for item in meta["unavailable_primary"] if item["stage"]=="main_external_comparison"],
        "fixed_strict_contact_vector": strict,
        "heldout_leaf_contact": {
            "faces": len(heldout),
            "decidable_at_evaluated_figure": sum(row["mouth_leaf"] != "?" for row in heldout),
            "yes_visual": sum(row["mouth_leaf"] in {"yes","yes_visual"} for row in heldout),
            "undecidable_faces": [row["id"] for row in heldout if row["mouth_leaf"] == "?"],
            "unknown_other_figure": ["f102r2"]
        },
        "lexical_transfer": {
            "anchors_A_discovery": anchor_disc, "anchors_A_heldout": anchor_held,
            "scorable": bool(anchor_disc and anchor_held),
            "interpretation": "no eligible alignment, not a failed word prediction"
        },
        "transcription_roles": roles
    }
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))

if __name__ == "__main__":
    main()
