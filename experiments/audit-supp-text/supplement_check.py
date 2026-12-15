#!/usr/bin/env python3
"""Post-hoc independent checks on the two frozen supplements, no downloaded code execution.
Printed evidence is inspected separately. Results are diagnostics, not translations or p-values.
"""
import argparse
import ast
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from html.parser import HTMLParser
from itertools import combinations, groupby, product
import json
from pathlib import Path
import re
import sqlite3
import zipfile

PIN = {
    "round40-banasik": "d96cde53ba757e8acd2c7e929ab501397731da033005d51f997d619f46bcfdf5",
    "round31-BM": "50273053d7caec9c4d2efc6574a127a4d42caa9233598a6236f018bd7bd05430",
}

def hashed(path, expect):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expect:
        raise ValueError(f"checksum mismatch: {path}")
    return data

def manifest(folder):
    lines = hashed(folder/"SHA256SUMS",PIN[folder.name]).decode().splitlines()
    for line in lines:
        h,f = line.split(maxsplit=1)
        hashed(folder/f,h)
    return len(lines)

def tsv(path):
    with path.open(encoding="utf-8",newline="") as s:
        return list(csv.DictReader(s,delimiter="\t"))

class StolfiTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.rows = []

    def handle_starttag(self,tag,attrs):
        if tag=="tr":
            self.stack.append([])
        if tag=="td" and self.stack:
            self.stack[-1].append("")
        if tag=="br" and self.stack and self.stack[-1]:
            self.stack[-1][-1] += "\n"

    def handle_data(self,data):
        if self.stack and self.stack[-1]:
            self.stack[-1][-1] += data

    def handle_endtag(self,tag):
        if tag=="tr" and self.stack:
            row = [s.strip() for s in self.stack.pop()]
            if row:
                self.rows.append(row)

def btab(src):
    p = StolfiTable()
    p.feed(src.split("<h2>Page f1r</h2>",1)[1])
    by_line, block = {}, {}
    for row in p.rows:
        if row[0] in ("EVA","ZBA","MCH","ENG"):
            block[row[0]] = row[1:]
        elif row[0].isdigit() and len(row)>=2 and "MCH" in block:
            by_line[int(row[0])] = (row[1],block)
            block = {}
    assert set(by_line)==set(range(1,29)), sorted(by_line)
    return by_line

def ivt(src):
    p = re.compile(r"^<(f[^>]+\.\d+),.P.>\s*(.+)$")
    out = {}
    for s in src.splitlines():
        if m:=p.fullmatch(s):
            assert m[1] not in out
            out[m[1]] = m[2].strip()
    return out

def tri(src, split):
    # Commit to literal lowercase words, with inscription boundaries kept.
    txt = re.sub(r"<![^>]*>|<[%$]>","",src)
    for seg in txt.split("<->"):
        words = seg.replace(",", "." if split else "").strip(".").split(".")
        for i in range(len(words)-2):
            motif = tuple(words[i:i+3])
            if all(re.fullmatch(r"[a-z]+",w) for w in motif):
                yield motif

def banasik(r,base):
    import xlrd
    m = tsv(r/"inputs.tsv")
    def get(name):
        matches = [x for x in m if x["local_name"]==name]
        assert len(matches)==1
        return hashed(base/name,matches[0]["sha256"])
    for x in m:
        assert len(x["sha256"])==64
        hashed(base/x["local_name"],x["sha256"])
    ed = btab(get("f1r-reading.html").decode("latin-1"))
    sheet = xlrd.open_workbook(file_contents=get("source-f1r-translation-2.xls")).sheet_by_index(0)
    index = {}
    for i in range(sheet.nrows):
        x,y = (str(q).strip() for q in sheet.row_values(i)[:2])
        if re.fullmatch(r"(?:I|II|III|IV)/\d+/\d+",x):
            assert x not in index
            index[x] = (i+1,y)
    def resolve(pos):
        visited=set()
        while pos in index and pos not in visited:
            visited.add(pos)
            i,x = index[pos]
            if x.startswith("see "):
                pos = x[4:]
            else:
                return i,x
        return None, ""
    # Candidates are the frozen editor windows, not new hypothesized readings.
    eligible = tsv(r/"results"/"source.tsv")
    ws = [ivt(get(f"{x}-via.txt").decode("latin-1")) for x in ("ZL","IT")]
    z = {"frozen_R40_sources": len(m), "IVTFF_paragraph_lines": [len(w) for w in ws]}
    basic = Counter()
    for lid,b in ed.values():
        for e,mch in zip(b["EVA"],b["MCH"]):
            basic["all_nonboundary"] += int(e!="=")
            basic["nonempty_MCH_nonboundary"] += int(e!="=" and mch not in {"-",""})
            basic["multiline_alternatives_html"] += int(e!="=" and "\n" in mch)
    z["editor_cells"] = dict(basic)
    for policy in ["join","split"]:
        sg, external = defaultdict(set),set()
        for w in ws:
            for loc,txt in w.items():
                if not loc.startswith("f1r."):
                    external.update(tri(txt, policy=="split"))
        for loc,txt in ws[0].items():
            if loc.startswith("f1r.") and loc in ws[1]:
                sg[loc] = set(tri(txt,policy=="split")) & set(tri(ws[1][loc],policy=="split"))
        U = set().union(*sg.values())
        selected, reservations = [], defaultdict(list)
        by_xls = defaultdict(list)
        locator_checks = {}
        example_excluded=set()
        for row in eligible:
            if row["comma_policy"]!=policy:continue
            loc,j,s = row["line"],int(row["editor_cell"]),tuple(row["trigram"].split("."))
            assert int(s in sg[loc])==(int(row["in_ZL_at_line"]) and int(row["in_IT_at_line"]))
            if s in sg[loc]:
                selected.append(s); reservations[loc].append(j)
                if loc=="f1r.24":example_excluded.add(s)
                l,b = ed[int(loc.rsplit(".",1)[-1])]
                assert tuple(b["EVA"][j-1:j+2])==s
                for off in range(3):
                    k=j+off
                    primary,head=resolve(f"{l}/{k}")
                    by_xls[primary].append((loc,k,head))
                    form = re.sub(r"\s*(?:\(\*\)|\*)$","",head)
                    locator_checks[(loc,k)]=(primary,form==b["MCH"][k-1])
        n_disjoint=0
        for starts in reservations.values():
            prev=-3
            for start in sorted(starts):
                if start>=prev+3:
                    n_disjoint+=1; prev=start
        S=set(selected)
        S_minus=U-S
        assert len(selected)==len(S)
        z[policy]={"conditional_types":len(S),"conditional_with_external_literal_repeats":len(S&external),
            "f1r_rows_with_conditional_windows":len(reservations),"max_non_overlapping_editor_windows":n_disjoint,
            "distinct_editor_cells_used":len({(loc,k) for entries in by_xls.values() for loc,k,_ in entries}),
            "distinct_XLS_rows_reached_by_same_number_only":len(set(by_xls)-{None}),
            "same_number_XLS_head_mismatch_after_removing_star_only":sorted(f"{loc}#{k}" for (loc,k),(i,match) in locator_checks.items() if i is not None and not match),
            "drop_editor_resegmented_f1r24_window":{"remaining":len(S-example_excluded),"other_folio_repeats":len((S-example_excluded)&external)},
            "editor_cells_with_unresolved_XLS_locator":[f"{loc}#{k}" for loc,k,_ in by_xls.get(None,[])],
            "complement_types":len(S_minus),"complement_types_with_external_literal_repeats":len(S_minus&external)}
    # A positive row-number coincidence alone is not a correspondence.
    # The raw source shows editorial resegmentation: an original combined slot.
    for loc,n in {"IV/3/9":116,"IV/3/9+10":117,"IV/3/11":120}.items():
        assert sheet.cell_value(n-1,0).strip()==loc
    z["f1r24"]={"editor_slots":[8,9,10], "original_compound_locator":"IV/3/9+10",
                "original_XLS_row_numbers":[116,117,120]}
    return z

def basra(r,base):
    # Read each matched definition as a literal data value. Never import the archived script.
    verified = []
    for line in (r/"sources.txt").read_text().splitlines():
        _,loc,hashval,_ = line.split()
        hashed(base/loc,hashval)
        verified.append(loc)
    with zipfile.ZipFile(base/"m30kb4.zip") as z:
        a = z.read("teamb/scripts/formula_null_suite.py")
        db = z.read("translation/voynich_v20_corpus.db")
        db_paths = [n for n in z.namelist() if n.endswith(".db")]
    with zipfile.ZipFile(base/"m30kb2.zip") as z:
        ocr = z.read("references/medical_corpus/bhesajja_manjusa_reocr.txt")
    decl = next(x for x in ast.parse(a).body if isinstance(x,ast.Assign)
                and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id=="CONCEPTS")
    pat = {name:tuple([re.compile(q,re.I) for q in side] for side in words)
           for name,words in ast.literal_eval(decl.value).items()}
    allowed = re.compile(r"[^0-9a-zāīūṛṝḷḹṃṁḥṅñṭḍṇśṣ\-']+")
    @lru_cache(None)
    def tags(text,side):
        v=" ".join(allowed.sub(" ",text.lower()).split())
        return tuple(k for k,q in pat.items() if any(p.search(v) for p in q[side]))
    def ordered_units(units,side):
        return tuple(k for k,g in groupby(k for u in units for k in tags(u,side)))
    def udict(source,side,k):
        return set(combinations(sorted(tags(source,side)),k))
    def odict(units,side,k):
        s=ordered_units(units,side)
        return {s[j:j+k] for j in range(len(s)-k+1)}

    c=sqlite3.connect(":memory:")
    c.deserialize(db)
    c.execute("PRAGMA trusted_schema=OFF")
    c.execute("PRAGMA query_only=ON")
    V=defaultdict(list)
    for f,s,l,pa,idx,e,d,g1,g2,d17 in c.execute(
        "SELECT folio, section, line_no, paragraph, position, eva, "
        "coalesce(decoded_v20, decoded_v17, decoded_v15, ''), coalesce(meaning_fixed,''),"
        "coalesce(meaning,''), coalesce(decoded_v17,'') FROM tokens ORDER BY folio,line_no,position"
    ):
        V[(f,s,l)].append((pa,idx,e,d,g1,g2,d17))
    c.close()
    p=ocr.decode(errors="ignore")
    lines=p.splitlines()
    records=p.splitlines(keepends=True)
    assert len(records)==len(lines)
    raw_W={"source_line1":list(lines), "window3":[" ".join(lines[i:i+3]) for i in range(len(lines)-2)]}
    # A change in an OCR line count, not an assertion that lines equal verses.
    raw_W["window3_without_form_feed"] = [
        "" if any(x.endswith("\f") for x in records[i:i+2]) else s
        for i,s in enumerate(raw_W["window3"])
    ]
    S={"U4":(4,udict),"U5":(5,udict),"O3":(3,odict),"O4":(4,odict)}
    counts={}
    associations={}
    for wid,seq in raw_W.items():
        counts[wid]={}
        for check,(k,fn) in S.items():
            W=defaultdict(set)
            for i,s in enumerate(seq,1):
                if not s:continue
                for g in fn(s if check[0]=="U" else s.split(),1,k):
                    W[g].add(i)
            at_native = {}
            used_motifs=set()
            used_source_indices=set()
            for unit,rows in V.items():
                vwords=[" ".join(row[3:6]) for row in rows]
                q = fn(" ".join(vwords) if check[0]=="U" else vwords,0,k)&W.keys()
                if q:
                    ids=set().union(*(W[x] for x in q))
                    used_motifs.update(q)
                    used_source_indices.update(ids)
                    at_native[unit]=ids
            counts[wid][check]={"V_units":len(at_native),"V_volume_folios":len({f for f,s,l in at_native}),
                "distinct_motifs":len(used_motifs),"OCR_start_positions":len(used_source_indices)}
            if wid=="window3": associations[check]=at_native
    native=V[("f55r","HERBAL",11)]
    target=associations["U5"][("f55r","HERBAL",11)]
    assert target=={3092}
    wordset=set(tags(raw_W["window3"][3091],1))
    u=[(row[1]+1,set(tags(" ".join(row[3:6]),0))&wordset) for row in native]
    u=[(i,sorted(t)) for i,t in u if t]
    actual=set().union(*(set(t) for _,t in u))
    # Tiny brute force, count by token position, not concatenated annotation words.
    maximum=max(n for n in range(len(u)+1) if any(len(set(xs))==n
        for chosen in combinations(u,n) for xs in product(*(t for i,t in chosen))))
    j=json.loads((r/"replica.json").read_text())
    assert all(counts["window3"][check]["V_units"]==j["modes"]["archive"][check]["lines"] for check in S)
    absent=[a[0] for pair in j["pairs"] for a in pair if a[1]==0]
    assert len(absent)==2 and all(k not in tags(s,1) for k in absent for s in raw_W["window3"] if len(tags(s,1))>=2)
    return {"frozen_R31_sources":len(verified), "zip_DBs":db_paths, "old_zip_DB_SHA256":sha256(db).hexdigest(),
        "V_units":len(V),"V_tokens":sum(map(len,V.values())), "OCR_boundary_diagnostics":counts,
        "V7_count_reproduced":False, "f55r11_U5":{"positions_with_at_least_one_shared_label":u,
            "unique_shared_labels":len(actual),"max_shared_labels_on_distinct_V_slots":maximum,
            "OCR_start":list(target)},
        "pair_swap_labels_absent_from_BM_2plus_windows":absent,
        "full_pair_swap_assignments":4096,"pair_swap_assignments_after_dropping_inert_pair":2048}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    p.add_argument("banasik_cache",type=Path)
    p.add_argument("bm_cache",type=Path)
    a=p.parse_args()
    r40,r31=(a.root/k for k in PIN)
    meta={p.name:{"manifest_hash":PIN[p.name],"files":manifest(p)} for p in (r40,r31)}
    print(json.dumps({"frozen":meta,"R40":banasik(r40,a.banasik_cache),"R31":basra(r31,a.bm_cache)},indent=2,ensure_ascii=False,sort_keys=True))

