#!/usr/bin/env python3
"""Re-run the Banasik/Stolfi witness checks without executing downloaded code.
Images are hash-verified. Their palaeographic interpretation remains manual.
"""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import xlrd

ROOT = Path(__file__).resolve().parent
MODES = ("join", "split")


def retrieve(cache, fetch=False):
    with (ROOT / "inputs.tsv").open(encoding="utf-8") as f:
        files = list(csv.DictReader(f, delimiter="\t"))
    if fetch:
        cache.mkdir(parents=True, exist_ok=True)
    for item in files:
        target = cache / item["local_name"]
        if target.is_file():
            data = target.read_bytes()
        elif fetch:
            print("retrieving", target.name, file=sys.stderr)
            req = urllib.request.Request(item["public_url"], headers={"User-Agent": "VMS-letter-audit/1"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
        else:
            raise FileNotFoundError(target.name)
        digest = hashlib.sha256(data).hexdigest()
        if digest != item["sha256"]:
            raise ValueError(f"{target.name} SHA256 changed: {digest}; review rather than auto-replace")
        if not target.is_file():
            target.write_bytes(data)
    return len(files)


def read_stolfi(cache):
    # A line of his human-aligned table, NOT a row of the original author's XLS.
    raw = (cache / "f1r-reading.html").read_text(encoding="latin1").split("<h2>Page f1r</h2>", 1)[1]
    rows = {}
    for line in raw.splitlines():
        key = re.search(r"<td><b>(\d+)</b></td><td><b>(.*?)</b></td>", line)
        if key:
            i = int(key[1])
            rows[i] = {"line": key[2]}
        cells = [html.unescape(v.strip()) for v in re.findall(r"<td[^>]*>(.*?)</td>", line)]
        if cells and cells[0] in {"EVA", "ZBA", "MCH", "ENG"}:
            rows[i][cells[0]] = cells[1:]
    assert sorted(rows) == list(range(1, 29))
    for row in rows.values():
        assert len({len(row[key]) for key in ("EVA", "ZBA", "MCH", "ENG")}) == 1
    return rows


# Reformulated from Stolfi's splitting order. Scope: the observed f1r table.
# The split stage actually has eeh where the chart has ech. Do not invent the lost alignment.
UNIT = re.compile(r"c[fpkt]hh?|c[fp]y|i[kt]h|ihh?|ee[eh]|[sc]h|ee|de|e|ii?|[adfk-ty]|.")
BASE = dict(a="w", cfh="t", cfhh="th", cfy="t'", ch="š", ckhh="k_", ckh="gh", ikh="c",
            cph="d", cphh="dh", cpy="d'", cth="j", cthh="kh", d="b", de="bh", e="k",
            ee="θ", eee="t_", f="x", i="r", ih="z", ihh="z'", ii="η", ith="3", k="č",
            l="m", m="n", n="g", o="o", p="h", q="ñ", r="s", s="l", sh="ð", t="ħ", y="y")


def mechanical(eva):
    pieces = UNIT.findall(eva.replace(" ", ""))
    unknown = [u for u in pieces if u not in BASE]
    return "".join(BASE.get(u, "(*" + u + ")") for u in pieces), unknown


def fidelity(rows):
    tally, conflicts, unresolved = Counter(), [], []
    by_eva = defaultdict(lambda: defaultdict(list))
    for i, row in rows.items():
        for j, (eva, zba, mch) in enumerate(zip(row["EVA"], row["ZBA"], row["MCH"]), 1):
            if eva == "=":
                tally["boundary"] += 1
                continue
            tally["word_cells"] += 1
            if mch != "-":
                tally["editor_mch_not_dash"] += 1
            if not re.fullmatch("[a-z ]+", eva):
                tally["asterisk_or_other"] += 1
                continue
            if " " in eva:
                tally["word_cells_with_space"] += 1
            actual, unknown = mechanical(eva)
            if unknown:
                unresolved.append([i, j, eva, unknown, zba])
                tally["unassigned"] += 1
                continue
            tally["assigned"] += 1
            if zba == actual:
                tally["matches"] += 1
            else:
                conflicts.append([i, j, eva, zba, actual])
            if mch != "-" and " " not in eva:
                by_eva[eva][mch].append([i, j])
    return {"counts": dict(tally), "conflicts": conflicts, "unassigned": unresolved,
            "distinct_editor_forms_by_same_eva": {k: dict(v) for k, v in by_eva.items() if len(v) > 1}}


def read_ivtff(file):
    entries = {}
    for line in file.read_text(encoding="latin1").splitlines():
        m = re.fullmatch(r"<(f[^>]+\.\d+),.P.>\s+(.+)", line)
        if m:
            name, body = m.groups()
            assert name not in entries
            entries[name] = body.strip()
    return entries


def spans(content, mode):
    # Do not bridge illustrations, uncertain letters or alternative readings. Delete
    # commentary and paragraph flags only. Preserve uncertain or undecoded tokens.
    content = re.sub(r"<![^>]*>|<[%$]>", "", content)
    content = content.replace(",", "." if mode == "split" else "")
    for section in content.split("<->"):
        tokens = tuple(section.strip(".").split("."))
        if tokens and tokens != ("",):
            yield tokens


def windows(content, mode, size):
    for words in spans(content, mode):
        for i in range(len(words) - size + 1):
            yield words[i:i+size]


def at(raw, mode, seq):
    return any(w == tuple(seq) for w in windows(raw, mode, len(seq)))


def sites(rows, xls, witnesses):
    # Editor row, column, one-based XLS row, expected author locator and EVA.
    selected = [(8, 2, 35, "II/2/2", "shody"), (9, 4, 43, "II/3/4", "shody"),
                (26, 2, 124, "IV/5/2", "shody"), (26, 6, 127, "IV/5/6", "keey"),
                (26, 7, 129, "IV/5/7", "keey"), (27, 2, 132, "IV/6/2", "chol"),
                (27, 3, 133, "IV/6/3", "chok"), (27, 4, 138, "IV/6/4", "choty"),
                (27, 5, 139, "IV/6/5", "chotey")]
    out = []
    for i, j, r, author_id, eva in selected:
        row = rows[i]
        assert row["line"] + "/" + str(j) == author_id
        assert row["EVA"][j-1] == eva
        assert mechanical(eva) == (row["ZBA"][j-1], [])
        raw_id, stated = (s.strip() for s in xls.row_values(r-1)[:2])
        assert raw_id == author_id
        if r == 132:
            assert stated == "see III/4/3" and xls.cell_value(56, 0).strip() == "III/4/3"
            actual = xls.cell_value(56, 1).strip()
        else:
            actual = stated
        assert actual == row["MCH"][j-1]
        loc = f"f1r.{i}"
        out.append([loc, j, eva, row["ZBA"][j-1], r, raw_id, stated, actual,
                    *[w[loc] for w in witnesses.values()]])
    return out


def trigram_sources(rows):
    out = []
    for i, row in rows.items():
        for j in range(len(row["EVA"])-2):
            seq = tuple(row["EVA"][j:j+3])
            stated = row["MCH"][j:j+3]
            if all(re.fullmatch(r"[a-z]+", v) and not mechanical(v)[1] for v in seq) and \
                    not set(stated) & {"=", "-", ""}:
                out.append((f"f1r.{i}", j+1, seq))
    return out


def transfer(rows, witnesses, mode):
    tests = trigram_sources(rows)
    targets = {("shody",), ("keey", "keey"), ("chol", "chok"), ("chol", "chok", "choty"),
               ("chol", "chok", "choty", "chotey")} | {w for _, _, w in tests}
    n_sizes = sorted({len(w) for w in targets})
    occurrence = {}
    for tag, witness in witnesses.items():
        idx = {w: Counter() for w in targets}
        for loc, content in witness.items():
            if loc.startswith("f1r."):
                continue
            for n in n_sizes:
                for w in windows(content, mode, n):
                    if w in idx:
                        idx[w][loc] += 1
        occurrence[tag] = idx
    tests_out = []
    retained = set()
    for loc, j, tup in tests:
        screen = [int(at(w[loc], mode, tup)) for w in witnesses.values()]
        if all(screen):
            retained.add(tup)
        tests_out.append([mode, loc, j, ".".join(tup), *screen])
    result = []
    for tup in sorted(targets, key=lambda k: (len(k), k)):
        zl, it = (occurrence[tag][tup] for tag in witnesses)
        common = sorted(zl.keys() & it.keys())
        result.append([mode, ".".join(tup), int(tup in retained), sum(zl.values()), sum(it.values()),
                       len(common), ";".join(common)])
    stats = {"editor_windows": len(tests), "editor_types": len({seq for _, _, seq in tests}),
             "both_source_windows": sum(all(rec[-2:]) for rec in tests_out), "both_source_types": len(retained),
             "both_source_types_also_in_both_elsewhere": sum(rec[2] and rec[5] > 0 for rec in result),
             "both_source_types_in_either_elsewhere": sum(rec[2] and rec[3]+rec[4] > 0 for rec in result)}
    return stats, tests_out, result


def controls(witnesses, mode):
    # Baseline for rarity: all common f1r triples, without looking at translations.
    def grams(row):
        return {t for t in windows(row, mode, 3) if all(re.fullmatch("[a-z]+", u) for u in t)}
    source = defaultdict(set)
    for loc, row in witnesses["ZL"].items():
        if loc.startswith("f1r.") and loc in witnesses["IT"]:
            for seq in grams(row) & grams(witnesses["IT"][loc]):
                source[seq].add(loc)
    hits = {s: defaultdict(set) for s in witnesses}
    for s, ws in witnesses.items():
        for loc, row in ws.items():
            if loc.startswith("f1r."):
                continue
            for seq in grams(row) & source.keys():
                hits[s][seq].add(loc)
    resumed = []
    for seq, locs in sorted(source.items()):
        a, b = (hits[k][seq] for k in witnesses)
        if a or b:
            resumed.append([mode, ".".join(seq), ";".join(sorted(locs)),
                            ";".join(sorted(a)), ";".join(sorted(b)), ";".join(sorted(a & b))])
    return {"types":len(source), "elsewhere_either":len(resumed),
            "elsewhere_same_line":sum(bool(row[-1]) for row in resumed)}, resumed


def diagnostic_qod(witnesses):
    # Do not infer a pronunciation from the apostrophe. Test ALL full words selected
    # in IT without an apostrophe, not just photos that support the distinctive sign.
    def find(ws, mode, terms):
        return [(loc, u) for loc, row in ws.items() for (u,) in windows(row, mode, 1) if u in terms]
    result = []
    chosen = find(witnesses["IT"], "join", {"qod"})
    basic = find(witnesses["ZL"], "join", {"qod", "qo'd"})
    assert chosen == find(witnesses["IT"], "split", {"qod"})
    assert basic == find(witnesses["ZL"], "split", {"qod", "qo'd"})
    assert [i for i, _ in chosen] == [i for i, _ in basic]
    for (loc, it), (_, zl) in zip(chosen, basic):
        a, b = witnesses["ZL"][loc], witnesses["IT"][loc]
        line_end = list(windows(a, "join", 1))[-1][0] == zl
        result.append([loc, it, zl, int("'" in zl), int(line_end), a, b])
    return result


def table(target, headings, rows):
    with target.open("w", encoding="utf-8", newline="") as fp:
        writer = csv.writer(fp, delimiter="\t", lineterminator="\n")
        writer.writerow(headings.split())
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--out", required=True, type=Path)
    opts = parser.parse_args()
    out, cache = opts.out, opts.cache
    verified = retrieve(cache, opts.fetch)
    rows = read_stolfi(cache)
    sheet = xlrd.open_workbook(str(cache / "source-f1r-translation-2.xls")).sheet_by_index(0)
    witnesses = {s: read_ivtff(cache / (s + "-via.txt")) for s in ("ZL", "IT")}
    matched = sites(rows, sheet, witnesses)
    study = {"files_checked": verified, "p_rows": {s:len(w) for s, w in witnesses.items()},
             "f1r": fidelity(rows), "transfer": {}}
    out.mkdir(parents=True, exist_ok=True)
    table(out / "sites.tsv", "location editor_cell EVA ZBA XLS_row Banasik_id XLS_form resolved_MCH raw_ZL raw_IT", matched)
    trig, elsewhere, repeats = [], [], []
    for mode in MODES:
        report, source, other = transfer(rows, witnesses, mode)
        report["unconditioned_triples"], resumed = controls(witnesses, mode)
        repeats.extend(resumed)
        study["transfer"][mode] = report
        trig.extend(source)
        elsewhere.extend(other)
    table(out / "source.tsv", "comma_policy line editor_cell trigram in_ZL_at_line in_IT_at_line", trig)
    table(out / "transfer.tsv", "comma_policy sequence source_valid_trigram ZL_occ IT_occ common_loci common_locations", elsewhere)
    table(out / "controls.tsv", "comma_policy sequence f1r ZL_elsewhere IT_elsewhere shared_elsewhere", repeats)
    qod = diagnostic_qod(witnesses)
    table(out / "qod.tsv", "line IT_token ZL_token apostrophe line_end ZL_raw IT_raw", qod)
    study["qod"] = {"tokens": len(qod), "marked": sum(r[3] for r in qod), "final": sum(r[4] for r in qod),
                    "marked_final": sum(r[3]*r[4] for r in qod)}
    assert sheet.cell_value(72,1).strip() == sheet.cell_value(73,1).strip() == "see III/4/3"
    assert sheet.cell_value(111,1).strip() == "see III/5/5"
    assert sheet.cell_value(112,1).strip() == "see I/2/9"
    assert sheet.cell_value(16,1).strip() == "juse *"
    assert sheet.cell_value(17,1).strip() == "juse"
    assert rows[15]["MCH"][6:9] == ["šome", "šome", "-"]
    assert rows[23]["MCH"][-3:] == ["-", "daki", "juse"]
    ids = [("f33v/II/2/9", "f33v.8", "dy'", "dy"), ("f49v/I/10/1", "f49v.20", "q'oksho", "qo.kshodaiin"),
           ("f50v/8/10", "f50v.8", "qo'd", "qod")]
    alpha = (cache / "alphabet.html").read_text(encoding="latin1")
    marks = []
    for marker, key, zl, it in ids:
        assert marker in alpha
        a, b = witnesses["ZL"][key], witnesses["IT"][key]
        assert zl in a and it in b
        marks.append([marker, key, zl, it, a, b])
    table(out / "marks.tsv", "Banasik_id paragraph_ID ZL_focus IT_focus raw_ZL raw_IT", marks)
    dictionary = (cache / "norman.txt").read_text(encoding="utf-8-sig").splitlines()
    assert "'ŠOMBI (-ha)" in dictionary[18320] and "to scrape" in dictionary[18320]
    assert "'ŠOLOMBI to roast" in dictionary[18313]
    assert sheet.cell_value(147, 1).strip() == "*" and sheet.cell_value(148, 1).strip() == "(*)"
    study["checks"] = {"f1r.27_all_resolved_forms_unstarred": all("*" not in item[7] for item in matched[-4:]),
                       "lexicon_derivative_line": 18321, "lexicon_stated_suffix": "-ha",
                       "MCH_last_three_have_he": all("he" in item[7] for item in matched[-3:])}
    text = json.dumps(study, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    (out / "summary.json").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
