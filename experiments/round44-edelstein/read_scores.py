"""Summarize manual observations, never estimate historical prevalence or detect glyphs."""
import argparse, csv, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("scores", nargs="?", default=Path(__file__).with_name("SCORES.tsv"))
a = ap.parse_args()
with open(a.scores, encoding="utf-8", newline="") as f:
    rows = {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}
assert set(rows) == {"VMS-CAN","BERN","H4","H2","W1","BASEL","VMS-PIS","BNF-PIS","BNF-CAN","FRANK"}
b = [rows[k] for k in ("H4", "H2", "W1")]
a_b = [rows["BERN"]] + b
def strict(row):
    traits = [row[k] for k in ("stack_opp","post_first","post_second","strict_mouth_line")]
    if all(x == "1" for x in traits):
        return "confirmed"
    if "0" in traits:
        return "rubric_mismatch"
    return "unresolved"
out = {
    "primary_images_inspected": [r["id"] for r in rows.values() if r["state"] == "primary"],
    "held_out_named_fable_images": len(b),
    "held_out_opp_stack": sum(r["stack_opp"] == "1" for r in b),
    "held_out_confirmed_full_cluster": sum(strict(r) == "confirmed" for r in b),
    "held_out_confirmed_one_or_more_posterior": [r["id"] for r in b if "1" in (r["post_first"], r["post_second"])],
    "held_out_possible_posterior_ambiguity": [r["id"] for r in b if "?" in (r["post_first"], r["post_second"])],
    "same_fable_known_images_with_confirmed_posterior": [r["id"] for r in a_b if "1" in (r["post_first"], r["post_second"])],
    "strict_model_vs_Bern_and_heldouts": {r["id"]: strict(r) for r in a_b},
    "native_baseline_strict_certainty": strict(rows["VMS-CAN"]),
    "exploratory_positive_non_fable": rows["FRANK"]["post_first"] == "1",
    "not_scored_images": [r["id"] for r in rows.values() if r["state"] != "primary"],
    "verified_words": 0,
}
print(json.dumps(out, indent=2))
