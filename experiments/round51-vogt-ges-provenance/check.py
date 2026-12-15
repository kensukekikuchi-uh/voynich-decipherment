#!/usr/bin/env python3
"""Read checksum-pinned public data, never import/run the author's implementation."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import re
import sys

from lxml import html

here = Path(__file__).resolve().parent
cache = Path(sys.argv[1]).resolve()
sources = list(csv.DictReader((here / "sources.tsv").open(), delimiter="\t"))
src = {r["input"]: cache / r["input"] for r in sources if r["sha256"]}
for row in sources:
    if row["sha256"] and (row["required"] == "yes" or src[row["input"]].is_file()):
        assert sha256(src[row["input"]].read_bytes()).hexdigest() == row["sha256"], row["input"]


def classes(node):
    return set(node.get("class", "").split())


def one_with(node, kind):
    found = [child for child in node if kind in classes(child)]
    assert len(found) == 1, (node.attrib, kind, len(found))
    return found[0]


def norm(s):
    return " ".join(s.split())


def get_defs(option):
    d = one_with(option, "option-definition")
    return tuple(norm(x) for x in d.xpath("./text()") if norm(x))


def remove_comments(s):
    return re.sub(r"(?m)^\s*//[^\n]*", "", s)


def get_json(name, encoding="utf-8-sig"):
    return json.loads(remove_comments(src[name].read_text(encoding)))


def definition_is_day(text):
    text = re.sub(r"^[A-Za-z. ]+:\s+", "", text.lower())
    text = re.sub(r"\s+\([^()]+\)$", "", text)
    return text in {"day", "dawn", "day, dawn", "dawn, day"}


def parse_report(leaf):
    doc = html.fromstring(src[leaf + "_report.html"].read_bytes(),
                         parser=html.HTMLParser(encoding="utf-8"))
    contexts, hypos, positives = [], [], []
    count_options = 0
    for section in doc.xpath("//section[@class='text-chunk']"):
        lines = one_with(section, "text-chunk-lines")
        reports = [ln for ln in lines if "text-line" in classes(ln)]
        source = [ln for ln in reports if one_with(ln, "text-line-intro").text_content().startswith("Voynich Interlinear:")]
        matched = [ln for ln in reports if one_with(ln, "text-line-intro").text_content().startswith("Phonological Match:")]
        assert len(source) == len(matched) == 1
        a, b = (one_with(ln, "text-line-content") for ln in (source[0], matched[0]))
        assert len(a) == len(b), section.get("id")
        for slot, (original, computed) in enumerate(zip(a, b), 1):
            contexts.append((section.get("id"), slot))
            source_options = one_with(original, "segment-options")
            results = one_with(computed, "segment-options")
            s0 = one_with(source_options, "option-first")
            assert "segment-option" in classes(s0)
            token = one_with(s0, "option-text").text_content()
            reps = [op for op in results if "option-repr" in classes(op)]
            reprs = [one_with(op, "option-text").text_content() for op in reps]
            hypothesis = [op for op in results if "option-hypo" in classes(op)]
            dict_options = [op for op in results if "segment-option" in classes(op) and not {"option-hypo", "option-repr"} & classes(op)]
            count_options += len(dict_options)
            for rank, op in enumerate(dict_options, 1):
                ot = one_with(op, "option-text")
                if norm(ot.text_content()) == "ges" and "encoding-romlex" in classes(ot):
                    positives.append({"locus":section.get("id"),"slot":slot,"input":token,
                                      "displayed_dictionary_rank_1_based":rank,
                                      "definition":get_defs(op)})
            if token == "otol":
                hypos.append({"locus":section.get("id"),"slot":slot,
                              "hypotheses":[{"input":one_with(op, "option-text").text_content(),
                                             "definitions":get_defs(op),
                                             "first": "option-first" in classes(op)} for op in hypothesis],
                              "separate_literal_reprs":reprs,
                              "n_other_options":len(dict_options),
                              "n_other_options_exact_day_dawn":sum(any(definition_is_day(x) for x in get_defs(op)) for op in dict_options)})
    counted = sum(len(e["hypotheses"]) for e in hypos)
    in_html = [op for op in doc.xpath("//div[contains(concat(' ',normalize-space(@class),' '),' option-hypo ')]")
               if any("Romani 'ges'" in v for v in get_defs(op))]
    assert len(in_html) == counted
    assert all(not any(definition_is_day(d) for d in get_defs(op)) for op in in_html)
    return {"generated":doc.xpath("//div[@class='subtitle']/text()")[0],
            "segments":len(contexts),"n_displayed_dictionary_options":count_options,
            "exact_otol_inputs":len(hypos),"otol":hypos,
            "standalone_ges_dictionary_displays":positives}


reports = {f:parse_report(f) for f in ("f70v1","f71r","f32r")}
assert {f:v["exact_otol_inputs"] for f,v in reports.items()} == {"f70v1":1,"f71r":4,"f32r":1}
assert not any(reports[f]["standalone_ges_dictionary_displays"] for f in ("f70v1","f71r"))
assert [(x["locus"],x["input"],x["slot"]) for x in reports["f32r"]["standalone_ges_dictionary_displays"]] == [("f32rP4H","ytsho",3)]

hypo_doc = get_json("old-hypotheses.json", "cp1252")
assert src["old-hypotheses.json"].read_bytes() == src["pinned-hypotheses.json"].read_bytes()
manual = [e for group in hypo_doc["hypotheses"] for e in group["entries"] if e["input"] == "otol"]
assert len(manual) == 1
for v in reports.values():
    for entry in v["otol"]:
        assert entry["hypotheses"] == [{"input":"otol","definitions":(manual[0]["definition"],),"first":True}]
        assert entry["n_other_options"] == 12
        assert entry["n_other_options_exact_day_dawn"] == 0
rule_groups = get_json("old-vogt.json")["patterns"]
chars = {}
for c in "otl":
    matches = [p["repr"] for p in rule_groups if p["input"] == c]
    assert len(matches) == 1
    chars[c] = matches[0]
literal = "".join(chars[c] for c in "otol")
assert all(entry["separate_literal_reprs"] == [literal] for v in reports.values() for entry in v["otol"])
flow = next(s for s in get_json("old-voynich.json")["steps"] if s["type"] == "DTWMatcher")
assert flow["hypotheses"] == "hypotheses.json"
assert (flow["lexicons"],flow["numOptions"]) == (["Romlex","SHS"],12)
impl = src["old-DTWMatcher.cs"].read_text(encoding="utf-8-sig")
impl = impl.split("IEnumerable<SegmentOption> GetOptions(", 1)[1]
render = src["old-MatchReport.cs"].read_text(encoding="utf-8-sig")
assert impl.index("srcOption.Text == hypothesis.Input") < impl.index("foreach (var lexicon in Lexicons)")
assert "Lemma = hypothesis.Lemma, Definition = hypothesis.Definition" in impl and "Tags = TextTag.Hypo" in impl
assert "Tags = TextTag.Match" in impl and "classes += \" option-hypo\"" in render

rom = get_json("romlex17.json")
match = [row for row in rom["Entries"] if row["Lemma"] == "ges"]
assert len(rom["Entries"]) == 38268 and len(match) == 1 and match[0]["Definition"] == "day"
languages = {row["Code"]:row["Name"] for row in rom["Languages"]}
man = html.fromstring(src["manchester_ges.html"].read_bytes(),parser=html.HTMLParser(encoding="utf-8"))
matches = man.xpath('//a[contains(@href,"YU004_day.wav")]/ancestor::td[1]/following-sibling::td[1]')
assert len(matches) == 1 and norm(matches[0].text_content()) == "ges"


def extract_ivtff(file, loc):
    x = [line for line in src[file].read_text(encoding="latin1").splitlines() if re.match(rf"^<{re.escape(loc)}[,;>]", line)]
    assert len(x) == 1,(file,loc,x)
    return x[0]


transcriptions = {}
for leaf,locus in (("f70v1","f70v1.11"),("f71r","f71r.13")):
    transcriptions[locus] = {file:extract_ivtff(file,locus) for file in ("IT_ivtff_1a.txt","ZL_ivtff_2b.txt","RF1b-e.txt","IT2a-n.txt","ZL3b-n.txt")}
    geom = get_json(leaf+"-boxes.json")
    assert all(x in transcriptions[locus]["IT2a-n.txt"] for x in ["otol"])
    ln = [row for row in geom["lines"] if row[0] == locus]
    assert len(ln)==1 and ln[0][1]=="L"
    transcriptions[locus]["line_box_xyxy"] = ln[0][3]
    transcriptions[locus]["yale_dimensions"] = [geom["width"],geom["height"]]
    transcriptions[locus]["yale_service"] = geom["service"]
    transcriptions[locus]["quire"] = geom["quire"]

out = {"reports":reports, "input_hypothesis":manual[0], "direct_literal_table":chars,
       "direct_literal":literal,"romlex":{"entries":len(rom["Entries"]),"created":rom["Created"],"exact_lemma":match[0],
                                          "dialect_name":languages[match[0]["SrcLangCode"]]},
       "manchester":{"sample":"YU004","sample_link_contains":"YU004_day.wav","displayed_form":norm(matches[0].text_content())},
       "loci":transcriptions}
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
