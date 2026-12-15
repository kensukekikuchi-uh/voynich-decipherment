#!/usr/bin/env python3
"""Read frozen manual observations. No network, OCR, or glyph decoding."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
COURSE = ("Aries", "Taurus")
SCAN_DIMENSIONS = {"127": (2979, 3700), "128": (2793, 3762), "129": (8865, 3018)}
START = {"Aries": (94, 80), "Taurus": (102, 88)}
PANEL_ORDER = ("f70v1", "f71r", "f71v", "f72r1")
NON_ANIMAL = {"Aries": {26}, "Taurus": {27, 30}}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def rows(name):
    with (BASE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def read_reference():
    reference = {name: {"bsb": set(), "cpg": set()} for name in COURSE}
    seen = set()
    for r in rows("reference.tsv"):
        sign, deg = r["sign"], int(r["degree"])
        require(sign in COURSE and 1 <= deg <= 30 and (sign, deg) not in seen, (sign, deg))
        seen.add((sign, deg))
        page, slot = (0, ("LL", "LR")[deg - 1]) if deg <= 2 else (
            1 + (deg - 3) // 4, ("UL", "UR", "LL", "LR")[(deg - 3) % 4]
        )
        require(tuple(int(r[f"{w}_scan"]) for w in ("bsb", "cpg")) ==
                tuple(x + page for x in START[sign]), (sign, deg, "page"))
        require(r["slot_in_both"] == slot, (sign, deg, "box"))
        for w in ("bsb", "cpg"):
            code = r[f"human_body_{w}"]
            require(code in {"0", "1"}, (sign, deg, "unexpected reference state"))
            if code == "0":
                reference[sign][w].add(deg)
        require((r["shared_diagnostic_motif"] != "-") ==
                (deg in (reference[sign]["bsb"] & reference[sign]["cpg"])),
                (sign, deg, "unsupported shared motif"))
    require(len(seen) == 60, "incomplete reference")
    return reference


def shift_diagnostic(ref, manuscript):
    overlap = []
    for direction in (1, -1):
        for shift in range(30):
            permuted = {(direction * (d - 1) + shift) % 30 + 1 for d in manuscript}
            overlap.append((len(ref & permuted), direction, shift))
    identity = overlap[0][0]
    nonidentity = overlap[1:]
    best_other = max(s for s, _, _ in nonidentity)
    return {
        "same_degree_overlap": identity,
        "nonidentity_opportunities": len(nonidentity),
        "best_nonidentity_overlap": best_other,
        "nonidentity_phases_tying_or_beating_identity": sum(s >= identity for s, _, _ in nonidentity),
        "nonidentity_overlap_histogram": dict(sorted(Counter(s for s, _, _ in nonidentity).items())),
        "positive_check": identity >= 4 and identity > best_other,
    }


def read_panels():
    obs = {}
    for filename in ("aries-view.json", "taurus-view.json"):
        for key, data in json.loads((BASE / filename).read_text()).items():
            panel = data["panel"]
            require(panel not in obs, f"Duplicate panel {panel}")
            scan = data.get("scan", key)
            iw, ih = SCAN_DIMENSIONS[scan]
            x, y, w, h = data["crop_xywh"]
            tw, th = data["preview_wh"]
            require(0 <= x < x+w <= iw and 0 <= y < y+h <= ih and tw > 0 and th > 0,
                    (panel, "crop"))
            n, u = set(data.get("nonhuman", [])), set(data.get("unknown", []))
            require(not (n & u), (panel, "two states"))
            names, pixels, marks = set(), set(), []
            for band in ("outer", "inner"):
                for j, (px, py) in enumerate(data[band], 1):
                    label = f"{band}-{j:02d}"
                    require(0 <= px < tw and 0 <= py < th and (px, py) not in pixels,
                            (panel, label, "preview"))
                    pixels.add((px, py))
                    names.add(label)
                    marks.append((scan, panel, data["sign"], label, px, py,
                                  x + round(px*w/tw), y + round(py*h/th),
                                  "N" if label in n else "U" if label in u else "H"))
            require((n | u) <= names, (panel, "unlocated classification"))
            obs[panel] = (len(data["outer"]), len(data["inner"]), marks)
    require(set(obs) == set(PANEL_ORDER), "missing or extra panel")
    return obs


def summarize(reference, panels):
    result = {}
    for sign, names in zip(COURSE, (PANEL_ORDER[:2], PANEL_ORDER[2:])):
        positions = []
        for panel in names:
            outer, inner, raw = panels[panel]
            require(all(r[2] == sign for r in raw), (panel, "wrong sign"))
            positions.extend(raw)
        counts = Counter(r[-1] for r in positions)
        bsb, cpg = reference[sign]["bsb"], reference[sign]["cpg"]
        common = bsb & cpg
        n = len(common)
        sensitivity_n = len(common - NON_ANIMAL[sign])
        capacity = counts["N"] + counts["U"]
        diag = shift_diagnostic(bsb, cpg)
        require(sum(outer + inner for outer, inner, _ in (panels[p] for p in names))
                == len(positions), (sign, "record count"))
        require(len({(r[0], r[6], r[7]) for r in positions}) == len(positions),
                (sign, "duplicate raw point"))
        adequate = len(positions) == 30
        result[sign] = {
            "reference_bsb_no_human_degrees": sorted(bsb),
            "reference_cpg_no_human_degrees": sorted(cpg),
            "reference_shared_no_human_degrees": sorted(common),
            "reference_positive_control": diag,
            "native_panel_counts": {p: {"outer": panels[p][0], "inner": panels[p][1]} for p in names},
            "native_total_stations": len(positions),
            "native_human": counts["H"],
            "native_nonhuman": counts["N"],
            "native_unknown": counts["U"],
            "capacity_including_unknown": capacity if adequate else None,
            "nonhuman_degree_positions_required_by_both_sources": n,
            "minimum_unmatched_nonhuman_required_positions_even_under_any_permutation":
                max(0, n - capacity) if adequate else None,
            "strictly_animal_nonhuman_positions_required_in_both": sensitivity_n,
            "strictly_animal_minimum_unmatched": max(0, sensitivity_n - capacity) if adequate else None,
            "result": ("blocked_incomplete_native_opportunities" if not adequate
                       else "literal_retention_fails_necessary_condition" if capacity < n
                       else "necessary_condition_not_failed_no_mapping_demonstrated"),
        }
    return result


def verify_raw(folder):
    checked, failed = 0, []
    for r in rows("sources.tsv"):
        expected = r["sha256"]
        if not expected:
            continue
        p = folder / r["name"]
        if not p.is_file():
            failed.append(f"missing {p.name}")
            continue
        with p.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual == expected:
            checked += 1
        else:
            failed.append(f"mismatch {p.name}")
    require(not failed, f"Raw checksum failure ({checked} valid): {'; '.join(failed)}")
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locations", type=Path, help="Write native photo-coordinate TSV to this path")
    parser.add_argument("--verify-originals", type=Path, help="Require raw checksums from a folder of listed basenames")
    args = parser.parse_args()
    panel_obs = read_panels()
    if args.verify_originals:
        print(f"Verified {verify_raw(args.verify_originals)} raw hashes.", file=__import__("sys").stderr)
    if args.locations:
        with args.locations.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("scan", "panel", "sign", "local_station", "preview_x", "preview_y",
                             "approx_native_x", "approx_native_y", "body_H_U_N"))
            for panel in PANEL_ORDER:
                writer.writerows(panel_obs[panel][2])
    print(json.dumps(summarize(read_reference(), panel_obs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
