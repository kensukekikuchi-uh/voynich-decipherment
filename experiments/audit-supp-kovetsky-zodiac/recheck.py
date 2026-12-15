#!/usr/bin/env python3
"""Independent read-only audits of two frozen tests. No original analysis imported."""
import argparse
import csv
import hashlib
import io
import itertools
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

MANIFESTS = {
    "round29-kovetsky": "203bb965abb2d54a9b0b1204527543934019d7328a587885d126668f44f459c0",
    "round41-zodiac-degrees": "ae6f98a1718a1394c4615c2ed4e7609fc84f9c9721f5c217bf10b8fed92fef89",
}
ED = {
    "IT": ("structure/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "RF": ("structure/RF1b-e.txt", "e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782"),
    "RFr": ("calendar/RF1b-er.txt", "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
}
LAYOUT = {
    "lines": ("round3-star-geometry/lines.json", "9494babd0998c404ee29e285b2e7f9cfeb67ccec5fedf4fba5c0010f9b068c1b"),
    "margins": ("round3-star-geometry/margins.json", "7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6"),
    "completeness": ("round3-star-geometry/completeness.json", "f1be75eaa4a31b70e33e20726a6f4a2059733052656dd70307b2e5cf65c245fc"),
    "selection": ("round28-montiel/endings.json", "97d9714a8974ca36bdd33274b78e971bb779035aafdfda1371a0badea0df54d6"),
}
DIGIT = re.compile(r"^<(?P<p>f[^. >]+)\.(?P<n>[0-9]+),(?P<kind>[^;>]+)(?:;(?P<scribe>\w))?>\s*(?P<body>.*)$")
ONLY_EVA = re.compile(r"^[a-z]+$")
Q = ["daiin", "ordaiin", "oeedy", "cheodeey"]

def verified(p, expected):
    data = p.read_bytes()
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{p}: changed bytes")
    return data

def entries(root, text):
    files = {}
    for row in text.splitlines():
        if not row.strip():
            continue
        want, rel = row.split(maxsplit=1)
        rel = rel.strip()
        files[rel] = verified(root / rel, want)
    return files

def table(raw, sep=","):
    return list(csv.DictReader(io.StringIO(raw), delimiter=sep))

def loci(raw):
    out = defaultdict(lambda: defaultdict(dict))
    for row in raw.decode("latin1").splitlines():
        m = DIGIT.fullmatch(row)
        if m:
            p, n, kind, s, body = m.groups()
            n = int(n)
            assert n not in out[s][p], (s, p, n)
            out[s][p][n] = (kind, body)
    return out

def plain(body):
    return re.sub(r"<[^>]*>", "", body.replace("<->", ".").replace("<~>", ".")).replace("!","").lower().strip()

def dot_words(body):
    return list(filter(None, plain(body).split(".")))

def forms(body):
    s = re.sub(r"@[0-9]+;", "?", plain(body)).translate(str.maketrans("", "", "{}'.,"))
    lex = re.split(r"\[([^\[\]]+)\]", s)
    return ("".join(a) for a in itertools.product(*(part.split(":") if i % 2 else [part] for i, part in enumerate(lex))))

def permissive(fragment, prefix=False):
    return re.compile(("^" if prefix else "") + "".join(f"[{c}?]" for c in fragment))

def any_form(body, rx):
    return any(rx.search(s) for s in forms(body))

def any_permissive_order(body):
    pattern = re.compile(".*".join("".join(f"[{c}?]" for c in part) for part in Q))
    return any_form(body, pattern)

def exact_order(words, force_adjacent):
    for i, w in enumerate(words):
        if w != Q[0]:
            continue
        seconds = [j for j, v in enumerate(words) if j > i and v == Q[1] and (not force_adjacent or j == i+1)]
        for j in seconds:
            if any(Q[3] in words[k+1:] for k in range(j+1,len(words)) if words[k] == Q[2]):
                return True
    return False

def kovetsky(root, kinputs, frozen):
    manifest_p = root / "round29-kovetsky" / "INPUT.sha256"
    public = entries(kinputs, manifest_p.read_text())
    assert public["README_TRANSLATION.md"] == public["early-README_TRANSLATION.md"]
    assert public["eva_ivtff.txt"] == public["early-eva_ivtff.txt"]
    archive = loci(public["eva_ivtff.txt"])
    editions = {e:loci(verified(root / rel, sha))[None] for e, (rel, sha) in ED.items()}
    geo = {k:json.loads(verified(root / rel, sha)) for k,(rel,sha) in LAYOUT.items()}
    lines, stars, holes = geo["lines"]["lines"], geo["margins"], geo["completeness"]["uncertain"]
    selection = geo["selection"]["held"]

    literal_output = json.loads(frozen["literal.json"])
    slot_output = json.loads(frozen["slots.json"])
    h, starts, src = archive["H"], set(), []
    for p, blocks in h.items():
        if not re.fullmatch(r"f1(?:0[3-8]|1[1-6])[rv]", p):
            continue
        after_close = True
        for n, (_, b) in blocks.items():
            # CSV's archived operation splits at first angle closure, then first
            # whitespace/dot. It does not strip embedded IVTFF comments.
            remainder = b.partition(">")[0]
            value = re.split(r"[.\s]", remainder)[0]
            assert value != "" or b.startswith((" ", "\t")), (p,n,b)
            if after_close:
                starts.add((p, n))
            src.append((p, n, value))
            after_close = "<$>" in b
    csv_rows = [(r["folio"], int(r["index"]), r["word"]) for r in table(public["recipe_starters.csv"].decode())]
    assert src == csv_rows and len({(p,n) for p,n,_ in src}) == len(src)
    daiin_hits = {(p,n) for p,n,w in csv_rows if w == "daiin"}
    strip_hits = {(p,n) for p,n,w in csv_rows if w.replace("!", "") == "daiin"}
    assert daiin_hits == strip_hits and not daiin_hits & starts

    # Anchor comparisons use only P0 rows in each fixed edition.
    iv = {e:{p:{n:b for n,(k,b) in editions[e][p].items() if k.endswith("P0")}
             for p in lines} for e in ["IT", "ZL"]}
    unique_IT, same_zl, editor_opening, near_44 = 0,0,Counter(),[]
    def matched_stars(p, ratio, exclusive=False):
        row_mid = {n:y for n,y,*_ in lines[p] if y}
        adj = [b[1]-a[1] for a,b in zip(lines[p], lines[p][1:]) if a[1] and b[1] and b[1] > a[1]]
        gate = ratio * median(adj)
        assigned = set()
        for sy in stars[p]:
            ds = sorted((abs(y - sy), k) for k,y in row_mid.items())
            if ds[0][0] <= gate and (not exclusive or ds[0][0] != ds[1][0]):
                assigned.add(ds[0][1])
        return assigned
    for p,n in sorted(daiin_hits):
        I,Z = iv["IT"][p], iv["ZL"][p]
        raw = plain(h[p][n][1])
        ms = [m for m,s in I.items() if plain(s) == raw]
        assert ms == [n] and tuple(I)==tuple(Z)==tuple(q[0] for q in lines[p]), (p,n)
        unique_IT += 1
        same_zl += dot_words(Z[n])[0] == "daiin"
        for e in iv:
            editor_opening[e] += "<%>" in iv[e][p][n]
        if n in matched_stars(p,.60):
            near_44.append(f"{p}.{n}")
    assert (unique_IT,same_zl) == (44,44) and sum(editor_opening.values()) == 0

    unmatched = [p for p in selection if not (tuple(iv["IT"][p])==tuple(iv["ZL"][p])==tuple(q[0] for q in lines[p]))]
    first_relaxed = permissive("daiin", True)
    def tally(items):
        out = Counter(n=0, clear=0, exact=0, relaxed=0)
        for b in items:
            words = dot_words(b)
            w = words[0] if words else ""
            out["n"] += 1
            out["clear"] += bool(ONLY_EVA.fullmatch(w))
            out["exact"] += (w == "daiin")
            out["relaxed"] += any_form(b, first_relaxed)
        return dict(out)
    # Note conditions "aligned geometry", adjacent numeric previous locus, both
    # independent editorial boundary tags, and the same physical-star association.
    def positions(ratio, unique_stars=False):
        classes = {k:[] for k in ["star", "star_and_agreed_open", "no_evidence", "both_boxes_complete"]}
        for p in selection:
            if p in unmatched:
                continue
            N = matched_stars(p, ratio, unique_stars)
            for n in iv["IT"][p]:
                if n in N:
                    classes["star"].append((p,n))
                if n-1 not in iv["IT"][p]:
                    continue
                left = ["<$>" in iv[e][p][n-1] for e in iv]
                right = ["<%>" in iv[e][p][n] for e in iv]
                if n in N and all(left+right):
                    classes["star_and_agreed_open"].append((p,n))
                    if n not in holes[p] and n-1 not in holes[p]:
                        classes["both_boxes_complete"].append((p,n))
                if n not in N and not any(left+right):
                    classes["no_evidence"].append((p,n))
        return {k:{e:tally(iv[e][p][n] for p,n in items) for e in iv} for k,items in classes.items()}

    slots = positions(.60)
    heads = {e:tally(b for p in selection for n,b in iv[e][p].items() if "<%>" in b) for e in iv}
    soft_heads = {e:[f"{p}.{n}" for p in selection for n,b in iv[e][p].items() if "<%>" in b and any_form(b, first_relaxed)] for e in iv}
    embedded_open = {e:[f"{p}.{n}" for p in selection for n,b in iv[e][p].items()
                         if "<%>" in b and plain(b.split("<%>",1)[0])] for e in iv}
    groups = {"star":"nearstar","star_and_agreed_open":"strong","no_evidence":"negative","both_boxes_complete":"boxes_ok"}
    for e in iv:
        all_sections = [(heads[e], slot_output["checks"][e]["groups"]["opening"])] + [
          (slots[k][e], slot_output["checks"][e]["groups"][v]) for k,v in groups.items()]
        for alt, old in all_sections:
            assert [alt[k] for k in ["n","clear","exact","relaxed"]] == [old[k] for k in ["n","clear","hard","prefix"]], (e, alt, old)

    # Independent direct pattern check: archived line in 5 streams and 4
    # editions, then whole-face exact. Full-face permissive is reproduced by
    # the original run but is intentionally not implemented here.
    editions_at_29 = {"Guide_"+s:v for s,v in archive.items() if 29 in v.get("f114r",{})} | editions
    assert set(editions_at_29) == {"Guide_H","Guide_F","Guide_G","Guide_m","Guide_c","IT","ZL","RF","RFr"}
    procedures = {}
    for e, D in editions_at_29.items():
        raw = D["f114r"][29][1]
        w = dot_words(raw)
        words = [v for _,b in D["f114r"].values() for v in dot_words(b)]
        x = dict(first=w[0], term_positions={q:[i for i,t in enumerate(w,1) if t==q] for q in Q},
                 line_all_gaps_permissive=any_permissive_order(raw),
                 whole_face_exact_with_adjacent_first_pair=exact_order(words,True),
                 whole_face_exact_all_gaps=exact_order(words,False))
        assert not any([x[k] for k in x if isinstance(x[k],bool)]), (e,x)
        report_e = e if e!="RFr" else "RFred"
        if report_e in literal_output["editions"]:
            y = literal_output["editions"][report_e]["procedure"]
            assert x["line_all_gaps_permissive"] == y["claimed_line"]["relaxed"]["all_gaps_allowed"]
        procedures[e] = x

    pair = {}
    for e, D in {"Guide_"+s:v for s,v in archive.items() if 1 in v.get("f71r",{})}.items():
        # Restrict below to the archived streams explicitly identified in the report.
        if e not in {"Guide_H","Guide_U","Guide_m","Guide_c"}:
            continue
        words = dot_words(D["f71r"][1][1])
        pair[e] = {q:[i for i,w in enumerate(words,1) if w==q] for q in ["ald","choly"]}
        tail_words=words[-8:]
        pair[e]["left_boundary"] = ("split" if "ald" in tail_words else "uncertain"
                                     if any(",ald" in v for v in tail_words) else "not classified")
    for e in editions:
        words = dot_words(editions[e]["f71r"][1][1])
        pair[e] = {q:[i for i,w in enumerate(words,1) if w==q] for q in ["ald","choly"]}
        pair[e]["left_boundary"] = ("split" if "ald" in words else "joins_longer"
                                    if any(v.endswith("ald") for v in words) else "not classified")
    assert pair["Guide_H"]["ald"]==pair["IT"]["ald"]==[35] and pair["Guide_H"]["choly"]==pair["IT"]["choly"]==[38]
    assert all(not pair[e]["ald"] for e in ["Guide_U","Guide_m","Guide_c","ZL","RF","RFr"])

    p="f114r"
    pair_mid={n:y for n,y,*_ in lines[p] if n in [28,29]}
    sy = stars[p][8]
    line_separation = {
        "star_index_1_based":9, "star_y":sy,
        "row_mids":pair_mid, "row_distances":{n:round(abs(sy-y),3) for n,y in pair_mid.items()},
        "nearest_row_among_all":min((abs(sy-y),n) for n,y,*_ in lines[p] if y)[1],
        "editor_opening":{e:{n:"<%>" in iv[e][p][n] for n in [28,29]} for e in iv},
    }
    assert line_separation["nearest_row_among_all"]==29 and line_separation["editor_opening"]=={e:{28:True,29:False} for e in iv}
    return {
      "placement_example_f114r_28_29":line_separation,
      "archive": {"faces":len({p for p,_,_ in src}), "csv_rows":len(src),"H_editor_proxy_heads":[len(starts),len(daiin_hits & starts)],
                  "H_other_rows":[len(src)-len(starts),len(daiin_hits - starts)],"44_hit_unique_alignment":unique_IT,
                  "44_hit_ZL_same_first":same_zl,"44_hit_editor_openings":dict(editor_opening),"44_hit_near_star":near_44},
      "same_20_face_editor_starts":heads,"permissive_editor_start_loci":soft_heads,"editor_start_tag_after_visible_body":embedded_open,
      "excluded_unaligned":unmatched, "main_position_counts":slots,
      "star_distance_post_hoc_sensitivity":{str(q):{k:v for k,v in positions(q).items() if k in ["star","star_and_agreed_open"]}
                                             for q in [.35,.50,.60,.75,1.00]},
      "exact_distance_ties_removed_at_point_60":positions(.60,True)["star_and_agreed_open"],
      "stated_f114r_29":procedures, "stated_f71r_1":pair,
    }

def zodiac(known):
    loc = table(known["locations.tsv"].decode(), "\t")
    rows = table(known["reference.tsv"].decode(), "\t")
    counts = Counter()
    panels = {}
    for r in loc:
        p = r["panel"]
        panels.setdefault(p,Counter())[r["local_station"].split("-")[0]] += 1
        counts[(r["sign"],r["body_H_U_N"])] += 1
    for n in panels.values():
        assert n==Counter(outer=10,inner=5)
    assert len(loc)==60 and len({(r["scan"],r["approx_native_x"],r["approx_native_y"]) for r in loc})==60
    scores = json.loads(known["result.json"])
    out = {}
    for sign in ["Aries","Taurus"]:
        ref = [r for r in rows if r["sign"]==sign]
        zeros = {w:{int(r["degree"]) for r in ref if r["human_body_"+w]=="0"} for w in ["bsb","cpg"]}
        assert sorted(int(r["degree"]) for r in ref)==list(range(1,31))
        # Reversal plus each cyclic shift as explicit ordered permutations.
        base = list(range(1,31))
        orbits = set()
        for orientation in [base,base[::-1]]:
            for i in range(len(orientation)):
                orbits.add(tuple(orientation[i:]+orientation[:i]))
        assert len(orbits)==60
        same = zeros["bsb"] & zeros["cpg"]
        incorrect = [len(zeros["bsb"].intersection(permutation[d-1] for d in zeros["cpg"]))
                     for permutation in orbits if permutation!=tuple(base)]
        assert len(same)==scores[sign]["reference_positive_control"]["same_degree_overlap"]
        assert max(incorrect)==scores[sign]["reference_positive_control"]["best_nonidentity_overlap"]
        n,u,h = [counts[sign,s] for s in ["N","U","H"]]
        animal = len(same - ({"Aries":{26},"Taurus":{27,30}}[sign]))
        assert h == scores[sign]["native_human"] and len(same)-n-u==scores[sign]["minimum_unmatched_nonhuman_required_positions_even_under_any_permutation"]
        out[sign] = {
          "reference_shared_no_body":sorted(same), "wrong_alignment_best":max(incorrect),
          "wrong_alignment_n":len(incorrect),"native_H_N_U":[h,n,u],
          "original_forced_gap":max(0,len(same)-n-u),"animal_only_forced_gap":max(0,animal-n-u),
          # Sensitivity only: allow two center emblems and one other uncertain object
          # to replace human slots, keeping denominator 30 and making the hypothesis
          # as permissive as possible. These are not observed series identities.
          "two_extra_centers_allowance_gap":max(0,len(same)-n-u-2),
          "two_extra_centers_and_one_questionable_allowance_gap":max(0,len(same)-n-u-3),
        }
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path, help="directory with original round folders and IVTFF data")
    ap.add_argument("kov_raw", type=Path, help="directory matching round29-kovetsky/INPUT.sha256")
    a=ap.parse_args()
    frozen={}
    for name, sha in MANIFESTS.items():
        pkg=a.project/name
        manifest=verified(pkg/"SHA256SUMS",sha).decode()
        frozen[name]=entries(pkg,manifest)
    out={"manifests":MANIFESTS,"package_payloads_verified":{k:len(v) for k,v in frozen.items()},
         "Kovetsky":kovetsky(a.project,a.kov_raw,frozen["round29-kovetsky"]),
         "zodiac":zodiac(frozen["round41-zodiac-degrees"])}
    print(json.dumps(out, indent=2, sort_keys=True))

if __name__=="__main__":
    main()
