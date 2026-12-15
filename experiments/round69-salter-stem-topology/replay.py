"""Check image and transcription bytes; reproduce metadata counts, not visual or semantic judgements."""
import argparse
import collections
import csv
import hashlib
import pathlib
import re

P = pathlib.Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--voy-images", required=True, type=pathlib.Path)
parser.add_argument("--comparison-images", required=True, type=pathlib.Path)
parser.add_argument("--transcriptions", required=True, type=pathlib.Path)
parser.add_argument("--reader-panel", type=pathlib.Path)
args = parser.parse_args()

def dict_rows(name):
    with (P / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

by_ids = {r["id"]: r for r in dict_rows("SOURCES.tsv")}
regex = re.compile(rb"^<(f(?:22r|22v|23r))\.([^>,]+),([^>]+)>")
roles = ("@P0", "+P0", "+Pc")
seen_rows = []
img_n = 0
for tag in ("VOY_MAIN", "VOY_BACK", "VOY_NEXT", "TECH_TAC", "TECH_GAR",
            "PLANT_BNF", "PLANT_MOR", "ZL", "IT", "RF", "READER_PANEL"):
    row = by_ids[tag]
    if tag == "READER_PANEL":
        if args.reader_panel is None:
            continue
        src = args.reader_panel
    elif tag in ("ZL", "IT", "RF"):
        src = args.transcriptions / row["local_file"]
    elif tag.startswith("VOY_"):
        src = args.voy_images / row["local_file"]
    else:
        src = args.comparison_images / row["local_file"]
    content = src.read_bytes()
    assert hashlib.sha256(content).hexdigest() == row["sha256"], f"source hash differs: {tag}"
    if tag not in ("ZL", "IT", "RF"):
        img_n += 1
        continue
    counts = collections.defaultdict(collections.Counter)
    loci = collections.defaultdict(list)
    for line in content.splitlines():
        if (m := regex.match(line)):
            face, locus, role = (s.decode("ascii") for s in m.groups())
            loci[face].append(int(locus))
            counts[face][role] += 1
    for face, n in (("f22r", 13), ("f22v", 16), ("f23r", 11)):
        assert loci[face] == list(range(1,n+1)), (tag, face, loci[face])
        c = counts[face]
        k = sum(c.values())
        seen_rows.append(dict(zip(("edition", "folio", "rows", *roles, "other"),
                                  (tag, face, str(k), *(str(c[r]) for r in roles),
                                   str(k-sum(c[r] for r in roles))))))
assert seen_rows == dict_rows("ROLE_COUNTS.tsv"), (seen_rows, "IVTFF header counts differ")
print(f"{img_n} image hashes, 3 transcription hashes; 3×3 physical page header counts reproduced.")
print("No text body is read by the header regex; no attached labels or visual decisions are produced by this code.")
