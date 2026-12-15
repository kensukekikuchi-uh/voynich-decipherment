#!/usr/bin/env python3
"""Order-free upper bounds for a shared standalone ordinal marker. Not the paper's z-tests."""
from pathlib import Path
import argparse
from collections import Counter, defaultdict, deque
import csv
import hashlib
import json
import re

BASE = Path(__file__).resolve().parent
PAGES = {"Aries": {"f70v1":15,"f71r":15}, "Taurus": {"f71v":15,"f72r1":15},
         "Cancer":{"f72r3":30}, "Leo":{"f72v3":30}}
EXTRA_UNKNOWN = {
    "Cancer":{"f72r3.13","f72r3.25","f72r3.32"},
    "Leo":{"f72v3.9","f72v3.17","f72v3.19","f72v3.32"},
}
RAW_DIGESTS = {
    "ZL3b-n.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
LOC_RE = re.compile(r"^<(f[0-9]+[rv][0-9]*[.][0-9]+),.Lz>\s*(.*)$")
TAG_RE = re.compile(r"<[^<>]*>")
GOOD_LIGATURE = re.compile(r"\{([a-z]+)\}")
CLEAR_FORM = re.compile(r"[a-z]+(?:\.[a-z]+)*")


def require(cond, detail):
    if not cond:
        raise ValueError(detail)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def native_labels(p):
    raw = p.read_bytes()
    require(sha256(raw) == RAW_DIGESTS[p.name], p.name + " hash mismatch")
    trans = raw.decode("utf-8-sig")
    by_page = defaultdict(dict)
    allowed = {page for folios in PAGES.values() for page in folios}
    for line in trans.splitlines():
        m = LOC_RE.match(line)
        if not m:
            continue
        loc, value = m.groups()
        page = loc.split(".")[0]
        if page not in allowed:
            continue
        require(loc not in by_page[page], "duplicate original label id: " + loc)
        by_page[page][loc] = value
    return by_page


def forms(s, comma_mode):
    # Balanced, recognized inline IVTFF tags and unambiguous ligature braces.
    cleaned = TAG_RE.sub("", s).strip()
    cleaned = GOOD_LIGATURE.sub(r"\1", cleaned)
    cleaned = cleaned.replace(",", "." if comma_mode == "split" else "")
    if not CLEAR_FORM.fullmatch(cleaned):
        return None
    return tuple(cleaned.split("."))


def build_chart(raw, sign, comma_mode):
    parsed, unknown, reason, sizes = {}, set(), {}, {}
    for f, expected in PAGES[sign].items():
        rows = raw[f]
        sizes[f] = len(rows)
        require(len(rows) <= expected, f"Too many eligible labels for physical site count: {f}")
        for i in range(expected - len(rows)):
            miss = f"{f}.missing-{i + 1}"
            unknown.add(miss)
            reason[miss] = "transcription omitted"
        for loc, value in rows.items():
            cache = forms(value, comma_mode)
            if loc in EXTRA_UNKNOWN.get(sign,set()):
                unknown.add(loc)
                reason[loc] = ("uncertain physical association and unclear text" if cache is None
                               else "uncertain physical association")
            elif cache is None:
                unknown.add(loc)
                reason[loc] = "uncertain/non-basic glyph, mixed case, or malformed separator"
            else:
                parsed[loc] = cache
    require(len(parsed) + len(unknown) == 30, sign)
    return parsed, reason, sizes


def capacity(a, b):
    """Build and solve integer unit-capacity left–type–right network."""
    a_tokens, b_tokens = defaultdict(list), defaultdict(list)
    for location, tokens in sorted(a.items()):
        for token in sorted(set(tokens)):
            a_tokens[token].append(location)
    for location, tokens in sorted(b.items()):
        for token in sorted(set(tokens)):
            b_tokens[token].append(location)
    root, exit_node = ("source", ""), ("sink", "")
    net = defaultdict(dict)
    edges = []
    def add(x, y):
        require(y not in net[x], (x,y))
        net[x][y], net[y][x] = 1, 0
        edges.append((x,y))
    for l in sorted(a):
        add(root, ("A", l))
    for r in sorted(b):
        add(("B", r), exit_node)
    common = sorted(a_tokens.keys() & b_tokens.keys())
    for token in common:
        tin, tout = ("in",token), ("out",token)
        add(tin,tout)
        for l in a_tokens[token]:
            add(("A",l),tin)
        for r in b_tokens[token]:
            add(tout,("B",r))
    flow = 0
    while True:
        prev = {root:None}
        todo = deque([root])
        while todo and exit_node not in prev:
            node = todo.popleft()
            for nxt, v in net[node].items():
                if v and nxt not in prev:
                    prev[nxt] = node
                    todo.append(nxt)
        if exit_node not in prev:
            cut = sum(x in prev and y not in prev for x,y in edges)
            require(flow == cut, ("verified cut", flow, cut))
            break
        flow += 1
        cursor = exit_node
        while prev[cursor] is not None:
            last = prev[cursor]
            net[last][cursor] -= 1
            net[cursor][last] += 1
            cursor = last
    chosen = []
    for token in common:
        tin,tout = ("in",token), ("out",token)
        if not net[tin][tout]:
            left = [row for row in a_tokens[token] if not net[("A",row)][tin]]
            right = [row for row in b_tokens[token] if not net[tout][("B",row)]]
            require(len(left) == len(right) == 1, token)
            chosen.append([left[0],token,right[0]])
    require(len(chosen) == flow, "network optimum extraction")
    require(len({r[0] for r in chosen}) == len({r[2] for r in chosen}) == flow, "reused label")
    return {"distinct_token_capacity":flow, "cut_certificate_capacity":cut,
            "common_token_types":len(common), "one_maximal_witness_not_an_order_guess":chosen}


def score_chart(a, b, unknown_a, unknown_b):
    c = (Counter(a.values()) & Counter(b.values()))
    cap = capacity(a,b)
    bonus = len(unknown_a)+len(unknown_b)
    pairs = sum(c.values())
    return {
        "whole_label_pairs_with_multiplicity":pairs,
        "whole_label_distinct_forms":len(c),
        "whole_label_distinct_upper_bound_including_unknown":min(30,len(c)+bonus),
        "whole_label_overlap_forms":[".".join(label) for label in sorted(c)],
        **cap,
        "unknown_a":unknown_a,
        "unknown_b":unknown_b,
        "standalone_token_upper_bound_including_unknown":min(30,cap["distinct_token_capacity"]+bonus),
    }


def control(reference):
    ordinal = defaultdict(list)
    with reference.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            ordinal[row["sign"]].append(int(row["degree"]))
    a,b = (ordinal[s] for s in ("Aries","Taurus"))
    require(a == b == list(range(1,31)), "positive numbered witness coverage")
    def labels(values, func, prefix):
        return {f"{prefix}{i}":func(number) for i,number in enumerate(values,1)}
    def f(k): return (str(k),)
    def split(s): return lambda k:(s,str(k))
    def join(s): return lambda k:(s+str(k),)
    a_map = str.maketrans("0123456789","abcdefghij")
    b_map = str.maketrans("0123456789","klmnopqrst")
    def enc(m): return lambda k:(str(k).translate(m),)
    check = {"number_as_written_normalized":(a,b,f,f,30),
             "known_ordinal_reversed_order":(a,list(reversed(b)),f,f,30),
             "sign_badge_separately_written_synthetic":(a,b,split("♈"),split("♉"),30),
             "sign_badge_fused_synthetic":(a,b,join("♈"),join("♉"),0),
             "sign_badge_fused_known_key_readback":(a,b,lambda k:(join("♈")(k)[0][1:],),
                                                        lambda k:(join("♉")(k)[0][1:],),30),
             "sign_specific_alphabets_synthetic":(a,b,enc(a_map),enc(b_map),0),
             "sign_specific_alphabets_known_key_readback":(
                 a,b,lambda k:(enc(a_map)(k)[0].translate(str.maketrans("abcdefghij","0123456789")),),
                     lambda k:(enc(b_map)(k)[0].translate(str.maketrans("klmnopqrst","0123456789")),),30),
             "same_mark_for_thirty_positions":(a,b,lambda _:("X",),lambda _:("X",),1)}
    result = {}
    for mode,(ax,bx,fa,fb,expected) in check.items():
        al,bl=labels(ax,fa,"a"),labels(bx,fb,"b")
        scores=score_chart(al,bl,{},{})
        found=scores["distinct_token_capacity"]
        require(found==expected,(mode,"control",found,expected))
        result[mode]={"distinct_token_capacity":found,
                      "whole_label_pairs_with_reuse":scores["whole_label_pairs_with_multiplicity"]}
    return result


def report(input_dir, ref):
    result={
        "published_z_statistics_or_detection_rate_reproduced": False,
        "original_named_holdout": "blocked: f72v1 is Libra, not Leo; not scored",
        "historical_and_constructed_controls":control(ref),
        "native": {},
    }
    for name in RAW_DIGESTS:
        data=native_labels(input_dir/name)
        d={}
        for mode in ("split","join"):
            pairs={}
            for sa,sb in (("Aries","Taurus"),("Cancer","Leo")):
                a,ua,cnt_a=build_chart(data,sa,mode)
                b,ub,cnt_b=build_chart(data,sb,mode)
                pairs[sa + "/" + sb] = {
                    "association_scope":"primary atlas/opportunity" if sa=="Aries" else
                       "secondary corrected folio; catalogue count and conservative geometry flags",
                    "a_label_records":cnt_a, "b_label_records":cnt_b,
                    **score_chart(a,b,ua,ub),
                }
            d[mode]=pairs
        result["native"][name]=d
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir",type=Path,help="Exact official ZL3b-n and IT2a-n files")
    p.add_argument("--reference",type=Path,default=BASE/"reference-degrees.tsv")
    args=p.parse_args()
    print(json.dumps(report(args.input_dir,args.reference),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
