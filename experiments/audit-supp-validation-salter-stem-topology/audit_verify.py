"""Read-only audit: independently count IVTFF roles and rebuild the peer panel in memory."""
import argparse
from collections import Counter
import csv
import hashlib
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, __version__ as PIL_VERSION

EXPECTED = "a4c559e175f7a2accb418a48186f439fbb1615c9196779c41fb19d3bd6a934a7"


def digest(data):
    return hashlib.sha256(data).hexdigest()


ap = argparse.ArgumentParser()
for arg in ("freeze", "voy-images", "comparisons", "transcriptions", "reader-panel"):
    ap.add_argument("--" + arg, type=Path, required=True)
args = ap.parse_args()
root = args.freeze
manifest = (root / "SHA256SUMS").read_bytes()
assert digest(manifest) == EXPECTED
for line in manifest.decode().splitlines():
    d, fn = line.split(maxsplit=1)
    assert digest((root / fn).read_bytes()) == d, fn
for k in ("PLAN", "METADATA", "CAPTION"):
    d, fn = (root / (k + "-LOCK")).read_text().split()
    assert digest((root / fn).read_bytes()) == d
with (root / "SOURCES.tsv").open(encoding="utf8") as f:
    sources = {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}

order = ("VOY_MAIN", "VOY_BACK", "VOY_NEXT", "TECH_TAC", "TECH_GAR",
         "PLANT_BNF", "PLANT_MOR", "ZL", "IT", "RF", "READER_PANEL")
paths = {}
for k in order:
    r = sources[k]
    if k == "READER_PANEL":
        p = args.reader_panel
    else:
        d = (args.voy_images if k.startswith("VOY_") else
             args.transcriptions if k in ("ZL", "IT", "RF") else args.comparisons)
        p = d / r["local_file"]
    assert digest(p.read_bytes()) == r["sha256"], k
    paths[k] = p
print(f"freeze manifest {EXPECTED}; {len(manifest.splitlines())} files, 3 locks, {len(paths)} input hashes")
for k in order[:7]:
    with Image.open(paths[k]) as im:
        print(k, *im.size)
print("edition\tfolio\tloci\t@P0\t+P0\t+Pc\tother")
seen = []
for k in ("ZL", "IT", "RF"):
    lines = paths[k].read_bytes().splitlines()
    for face, n in (("f22r", 13), ("f22v", 16), ("f23r", 11)):
        prefix = ("<" + face + ".").encode()
        vals = {}
        for line in lines:
            if line.startswith(prefix):
                number, role = line[len(prefix):].split(b">", 1)[0].split(b",")
                i = int(number)
                assert i not in vals
                vals[i] = role.decode()
        assert list(vals) == list(range(1, n+1))
        c = Counter(vals.values())
        kinds = ("@P0", "+P0", "+Pc")
        ns = (n, *(c[x] for x in kinds), n - sum(c[x] for x in kinds))
        seen.append((k, face, *map(str, ns)))
        print(k, face, *ns, sep="\t")
with (root / "ROLE_COUNTS.tsv").open() as f:
    expected = list(csv.reader(f, delimiter="\t"))[1:]
assert [list(row) for row in seen] == expected

base = Image.new("RGB", (2100, 1590), "white")
draw = ImageDraw.Draw(base)
for i, (k, where) in enumerate((
       ("VOY_NEXT", (335, 1420, 2410, 3300)),
       ("TECH_GAR", (175, 420, 815, 1095)),
       ("VOY_MAIN", (1255, 1860, 2335, 3450)),
       ("PLANT_MOR", (55, 48, 385, 315)),
       ("VOY_BACK", (1250, 1520, 2740, 3340)))):
    with Image.open(paths[k]) as im:
        crop = im.convert("RGB").crop(where)
    crop.thumbnail((665, 740), Image.Resampling.LANCZOS)
    px = i % 3 * 700 + 10
    py = i // 3 * 795 + 28
    base.paste(crop, (px + (670 - crop.width) // 2, py))
    draw.text((px + 6, py - 18), "ABCDE"[i], fill="black")
buf = BytesIO()
base.save(buf, format="PNG", optimize=True)
panel_hash = digest(buf.getvalue())
with Image.open(paths["READER_PANEL"]) as old:
    pixel_delta = ImageChops.difference(base, old.convert("RGB")).getbbox()
assert panel_hash == sources["READER_PANEL"]["sha256"] and pixel_delta is None
print(f"anonymous panel deterministic in Pillow {PIL_VERSION}: {panel_hash}; no pixel delta")
print("No visual or semantic judgement counted by this code.")
