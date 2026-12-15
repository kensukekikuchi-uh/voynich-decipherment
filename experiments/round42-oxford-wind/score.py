import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SIDES = ("top", "right", "bottom", "left")
AXIS = {"top": 0, "right": 90, "bottom": 180, "left": 270}
REGIONS = ("pre", "between", "post")
YALE_CENTER = 1234, 1758


def require(ok, err):
    if not ok:
        raise ValueError(err)


def docs(name):
    with (BASE / name).open(newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def circle(a, r):
    theta = math.radians(int(a))
    return [round(YALE_CENTER[0]+int(r)*math.sin(theta)),
            round(YALE_CENTER[1]-int(r)*math.cos(theta))]


def is_local(deg, side):
    return abs((int(deg)-AXIS[side]+180)%360-180) <= 45


def refs():
    require(0 < len((BASE / "OXFORD-LOCI.tsv").read_bytes()) < 8000, "source unexpectedly empty")
    ref = {}
    for r in docs("OXFORD-LOCI.tsv"):
        key = (r["side_of_page"], r["order_around_cardinal"])
        require(key not in ref, f"source slot is duplicated: {key}")
        label = r["f40v_principal_or_first_name"]
        point = [int(r["approx_visible_crop_x"]), int(r["approx_visible_crop_y"])]
        info = r["status_in_f7v_same_side"]
        require(label and 0 <= point[0] < 833 and 0 <= point[1] < 850, key)
        ref[key] = (label, point, not info.startswith("not seen"))
    return ref


def calc():
    ref = refs()
    expected = {(side, group) for side in SIDES for group in REGIONS}
    require(set(ref) == expected, "not exactly four reference triples")
    partial_names, established, uncertain, used, competitors, checks = [], [], [], set(), set(), []
    for r in docs("YALE-LOCI.tsv"):
        key = side, reg = r["side_of_page"], r["order_around_cardinal"]
        status = r["strict_status"]
        a, radius = r["candidate_angle_deg"], r["candidate_radius_px"]
        require(key in expected and key not in used and is_local(a, side), key)
        require(status in {"0", "1", "M", "U"}, key)
        used.add(key)
        point = circle(a, radius)
        require(0 <= point[0] < 2793 and 0 <= point[1] < 3763, (key, point))
        partial_names.append(point)
        alt = r["competing_outer_row_angle_deg"]
        other = None
        if alt != "-":
            require(is_local(alt, side), (key, alt))
            other = circle(alt, r["competitor_radius_px"])
            competitors.add(tuple(other))
        if status == "1":
            established.append(key)
        if status == "U":
            uncertain.append(key)
        label, source_point, _ = ref[key]
        checks.append({"side": side, "slot": reg, "source_label": label,
                       "source_xy_in_crop": source_point, "compatible_nearby_native_row_xy": point,
                       "nearby_extra_line_xy": other, "strict_geometric_membership": status})
    require(used == expected and len({tuple(x) for x in partial_names}) == 12, "not twelve distinct candidates")
    require(not ({tuple(x) for x in partial_names} & competitors), "competing row was reused")
    return {"oxford_f40v_name_compartments": len(ref),
            "oxford_f7v_named_memberships_confirmed_with_normalization": sum(row[2] for row in ref.values()),
            "native_well_bounded_cardinal_groups": sum(g == "between" for _, g in established),
            "native_unambiguous_placements_under_strict_rule": len(established),
            "native_ambiguous_flank_placements": len(uncertain),
            "native_nearby_rows_under_broad_nearest_text_description": len(partial_names),
            "native_other_recorded_nearby_rows_minimum": len(competitors),
            "native_holdout_f70r2_executed": False,
            "result": "strict_name_placement_unestablished_no_lexical_test",
            "slots": checks}


def verify(folder):
    total = 0
    for r in docs("sources.tsv"):
        with (folder / r["name"]).open("rb") as data:
            require(hashlib.file_digest(data, "sha256").hexdigest() == r["sha256"], r["name"])
        total += 1
    print(f"Verified {total} raw input identities.", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description="Recompute the frozen manual Oxford wind geometry only.")
    p.add_argument("--raw", type=Path)
    args = p.parse_args()
    if args.raw:
        verify(args.raw)
    print(json.dumps(calc(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
