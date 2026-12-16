"""Aggregate-only cross-check; no manuscript or edition assets."""
import json
from pathlib import Path

if not __debug__:
    raise SystemExit("Requires assertions")
T = json.loads(Path(__file__).with_name("counts.json").read_text())
J, C = T["J"], T["C"]
assert len(J) == 38 and len(C) == 6
assert sum(row["graph"][3] for row in J.values()) == 2248
for k, row in J.items():
    ref, query, lane, mode = k.split("-")
    n, q, m = row["N"]
    v, e, r, z = row["graph"]
    lo, hi = row["held"]
    assert m == {"Brn": 338, "D": 360}[ref] and r <= min(v, n, m)
    assert e <= v * (v-1)//2 and z >= 1
    assert all(x <= y for x, y in zip(lo, hi))
    for w in (lo, hi):
        assert q >= w[0] >= w[1] >= w[2] >= w[3]
        assert (w[3] == -1) == (query in {"ZL", "IT", "RF"})
    if query in {"Brn", "D"}:
        assert r >= 8 and lo[3] >= 4
        assert (n, q, r, z, lo[3], hi[3]) == {
            "Brn": (63, 37, 25, 32, 18, 20),
            "D": (57, 47, 20, 8, 12, 17),
        }[ref]
    else:
        assert hi[1] == hi[2] == 0
        if lane == "a":
            assert (e, r) == (0, 1)
for case, rows in C.items():
    assert set(rows) == set("FLRU")
    for ind in (0, 1, 2):
        assert rows["F"][ind] <= rows["L"][ind] <= rows["U"][ind]
        assert rows["R"][ind] <= rows["U"][ind]
    assert rows["U"][0] == rows["L"][0] + rows["R"][0]
    assert rows["U"][2] == (4 if case == "ZL-G" else 5)
print("Verified aggregate relationships: 38 ordered / 24 relaxed")
