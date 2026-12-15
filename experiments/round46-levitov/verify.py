#!/usr/bin/env python3
"""Exact version replay. Inputs are local copies of the source files in sources.json."""
from __future__ import annotations
from collections import Counter
import hashlib, json, re, sys
from pathlib import Path

EXPECTED = {
    "ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "ocr": "54e94f86c45877a10fe86a05f91bad3b5d14157e0703856013763ecdacb197f7",
}
BLOCKS = {1: (1,4), 2: (5,9), 7: (22,26), 11: (36,38)}
# Read author manuscript-copy page by physical print rows, not by inferred source rows.
COPY_170_FOUR_SIGN_COUNTS = {1:[2,0,1,3],2:[3,2,2,3,2],7:[0,0,1,2,0],11:[5,3,2]}
LINES = re.compile(r"^<(f[0-9]+[rv][0-9]*\.[0-9]+),.P0>\s*(.*)$")
NOTES = re.compile(r"<[^>]*>")
BRACKET = re.compile(r"\[[^\]]*\]")

def read_inputs(path: str, key: str) -> str:
    data = Path(path).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sha != EXPECTED[key]:
        raise ValueError(f"{key} is {sha}, need exact frozen input {EXPECTED[key]}")
    # decode losslessly for one-byte source markup; reported scores use ASCII
    return data.decode("latin1")

def p0_rows(s: str) -> dict[str, str]:
    d = {}
    current = ""
    for physical in s.splitlines():
        m = LINES.fullmatch(physical)
        if m:
            current, raw = m.groups()
            if current in d:
                raise ValueError(current)
            d[current] = raw
        elif physical.lstrip().startswith("/") and current:
            tail = physical.lstrip().lstrip("/").lstrip()
            if not tail.startswith(("#", "<f")):
                d[current] = d[current].rstrip("/") + tail
        else:
            current = ""
    return d

def remove_markup(s: str) -> str:
    return NOTES.sub("", s).replace("!", "").replace("{", "").replace("}", "").strip().lower()

def clean_groups(s: str, comma_split: bool) -> list[str]:
    s = BRACKET.sub("?", remove_markup(s)) # do not count either guessed alternative
    s = s.replace(",", "." if comma_split else "")
    return [w for w in s.split(".") if re.fullmatch("[a-z]+", w)]

def lexical(rows: dict[str, str], face: bool, comma_split: bool) -> dict:
    subset = {k: v for k,v in rows.items() if not face or k.startswith("f81r.")}
    tokens = {loc: clean_groups(raw, comma_split) for loc, raw in subset.items()}
    table = Counter(w for line in tokens.values() for w in line)
    pairs = {w:n for w,n in sorted(table.items()) if len(w)==4 and w[:2]==w[2:] and w[0]!=w[1]}
    return {
        "P0_lines": len(subset),
        "clean_tokens": sum(table.values()),
        "clean_4char_tokens": sum(n for w,n in table.items() if len(w)==4),
        "exact_eses": table.get("eses",0),
        "eses_loci": [[loc, ws.count("eses")] for loc,ws in tokens.items() if "eses" in ws],
        "ABAB_types":len(pairs),"ABAB_tokens":sum(pairs.values()),"ABAB_frequencies":pairs,
    }

def roman(ocr: str) -> dict:
    # Count only an exact page of archive OCR; all reported F totals, starts and page
    # loci were manually checked against the scan. Word counts are not paired into a key.
    p = ocr[ocr.index("Transliteration of Lines 1, 2, 7, and 11"):]
    p = p[p.index("THVITECH"):p.index("\n176")]
    chunks = [x for x in re.split(r"\n\s*\n",p.strip()) if re.search("[A-Z]",x)]
    assert len(chunks) == 4
    out = {}
    for (n,p) in zip(BLOCKS,chunks):
        words = re.findall(r"[A-Z][A-Z’'()]*",p)
        indices = [i for i,w in enumerate(words,1) if w.startswith("F")]
        assert len(indices) == p.count("F")
        out[n]={"Roman_tokens":len(words),"initial_F_indices_1based":indices,"F_all_chars":p.count("F")}
    return out

def evaluate(args: list[str]) -> dict:
    tables = {k:p0_rows(read_inputs(s,k)) for k,s in zip(("ZL3b","IT2a"),args[:2])}
    exp = roman(read_inputs(args[2],"ocr"))
    result = {"source_f81r_6":{}, "corpus":{}, "source_f104r_against_author":{}}
    for key, rows in tables.items():
        result["source_f81r_6"][key]= remove_markup(rows["f81r.6"])
        result["corpus"][key] = {
            ("f81r_" if face else "all_P0_")+("split_comma" if split else "join_comma"):
            lexical(rows,face,split) for face in (False, True) for split in (False, True)
        }
    for n,(a,b) in BLOCKS.items():
        copies = COPY_170_FOUR_SIGN_COUNTS[n]
        record = {"f104r_lines":[a,b],"p170_four_sign_counts_print_rows":copies,
                  "p170_four_sign_total":sum(copies), "p176":exp[n], "EVA":{}}
        for key,table in tables.items():
            raw = [remove_markup(table[f"f104r.{i}"]) for i in range(a,b+1)]
            for item in raw:
                assert not any("q" in v for v in BRACKET.findall(item))
            counts = [x.count("q") for x in raw]
            record["EVA"][key]={"q_by_physical_row":counts, "q_total":sum(counts)}
        result["source_f104r_against_author"][str(n)] = record
    # a unit-level positive and failing synthetic control for the counter rules
    test="eses.chol,eses.ayay.ayax.e[ses:yea].ok!aiin"
    assert clean_groups(test,True)==["eses","chol","eses","ayay","ayax","okaiin"]
    assert clean_groups(test,False)==["eses","choleses","ayay","ayax","okaiin"]
    assert "eses"[0:2]*2=="eses" and "ayax"[0:2]*2!="ayax"
    result["synthetic_split_controls_ok"]=True
    return result

if __name__ == "__main__":
    if len(sys.argv)!=4:
        sys.exit("Usage: python3 verify.py ZL3b-n.txt IT2a-n.txt levitov-author-ocr.txt")
    print(json.dumps(evaluate(sys.argv[1:]),ensure_ascii=False,indent=2))
