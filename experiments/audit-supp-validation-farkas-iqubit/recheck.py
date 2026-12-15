#!/usr/bin/env python3
"""Independent Bloch-dot-product recheck of public printed values only."""
from collections import Counter
from html.parser import HTMLParser
from itertools import permutations
from pathlib import Path
import hashlib
import json
import math
import re
import sys

ws,src=map(Path,sys.argv[1:])
pins={
  "LSI-H": (src/"LSI_ivtff_0d.txt","3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa","latin-1","H"),
  "ZL3b":(ws/"ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc","utf-8",None),
  "IT2a":(ws/"calendar/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","utf-8",None),
}

def read(p,pin,enc):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==pin,(p,pin)
    return b.decode(enc)

class Article(HTMLParser):
    def __init__(self):super().__init__();self.data=[];self.skip=0
    def handle_starttag(self,t,a):
        if t in {"script","style"}:self.skip+=1
    def handle_endtag(self,t):
        if t in {"script","style"} and self.skip:self.skip-=1
    def handle_data(self,d):
        if not self.skip:self.data.append(d)

doc=read(src/"farkas1.html","1146f600ff54cd58c5754a59cbb282dfb8608d2b87422433435f5c862d162ef0","utf-8")
article=Article()
article.feed(doc)
plain=" ".join(" ".join(article.data).split())
assert '"citation_publication_date" content="2026/01/01"' in doc
assert "Dátum: 2026. január 18." in plain
for required in (
 "if dist_from_start < dist_from_end", "assign_context(len(vipa_seq), i)", "params = vipa_table[vipa_id][context]",
 "boundary_penalties.get((context_1, context_2), 0.2)",
 "('INITIAL', 'MEDIAL1'): 0.0","eva_paragraph.split('.')","9.40 + 2.50 = 11.90",
 "13.5, távolság=1.60","vipa_4context.json","ipa_iqubit_table.json","magyar_herbarium.json", "72.4%","p < 0.0001"
):
    assert required in plain, required

alphabet="o a i ch k t d s y l r sh e cth f p ckh cfh cph n m g q x v b j w z".split()
keys={k:f"V{i:02}" for i,k in enumerate(alphabet,1)}
assert len(keys)==29
pat=re.compile("|".join(sorted(keys,key=lambda g:-len(g)))+"|.",re.S)
cells = {}
omens = {"INITIAL":"I","MEDIAL1":"M1","MEDIAL2":"M2","FINAL":"F"}
# Extract the printed four rows for o in the example bounded by that paragraph.
paragraph=plain.split('Példa (V01 = "o"):',1)[1].split("Megfigyelhető:",1)[0]
for label,t,p,e in re.findall(r"([A-Z]+[12]?): θ=([0-9.]+)°, φ=([0-9.]+)°, κ=[0-9.]+, sub=[0-9]+, ℰ=([0-9.]+)",paragraph):
    cells["o",omens[label]] = tuple(map(float,(t,p,e)))
# Convert the half-angles printed in the five defined states to their full angles.
paragraph=plain.split("Teljes szó iQubit szekvencia:",1)[1].split("4.2 ",1)[0]
for idx,ctx,half,phi,score in re.findall(r"\|(V[0-9]{2})⟩_(I|M1|M2|F) = cos\(([0-9.]+)°\)\|0⟩ \+ e\^\(i·([0-9.]+)°\)sin\([0-9.]+°\)\|1⟩ → ℰ=([0-9.]+)",paragraph):
    g=next(k for k,v in keys.items() if v==idx)
    cells[g,ctx]=(2*float(half),float(phi),float(score))
assert len(cells)==9
assert list(cells["f","I"])==[58,190,2]
assert "0.956, 0.293" in plain

def chars(f):
    return pat.findall(f.translate(str.maketrans("","","!?*")))

def roles(seq,middle="M2"):
    n=len(seq)
    if n<=1:return ["I"]*n
    return ["I"]+[("M1" if 2*i<n-1 else ("M2" if 2*i>n-1 else middle)) for i in range(1,n-1)]+["F"]

def output(seq,middle="M2",first_pen=.0):
    station=list(zip(seq,roles(seq,middle)))
    fail=[c for c in station if c not in cells]
    if fail or not station:
        return {"stations":station,"missing":fail,"E":None}
    numbers=[cells[p] for p in station]
    beta = lambda a,b: math.sqrt(
        (1+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))
        +math.sin(math.radians(a[0]))*math.sin(math.radians(b[0]))*math.cos(math.radians(a[1]-b[1])))/2)
    penalty={("I","M1"):first_pen,("F","I"):.5,("M1","M1"):.0,("M1","M2"):.1,("M2","M2"):.0,("M2","F"):.0}
    pairs=[(beta(a,b),penalty.get((p[1],q[1]),.2))
           for a,b,p,q in zip(numbers,numbers[1:],station,station[1:])]
    energy=sum(a[2] for a in numbers)+sum(b*(1-p) for b,p in pairs)
    near=sorted((round(abs(energy-v),10),k) for k,v in
                (("Fokhagyma",13.5),("Farkasalma",14.2),("Fekete bodza",15.8)))
    return {"stations":station,"missing":[],"E":round(energy,10),
            "pair_abs":[round(u,10) for u,v in pairs],"word_energies":sum(a[2] for a in numbers),
            "nearest_three_author_numbers_only":near}

w=chars("fachys")
assert [keys[g] for g in w]==["V15","V02","V04","V09","V08"]
real=output(w)
assert real["missing"]==[("ch","M2")]
cases={str(p):output(w,"M1",p) for p in (.2,.0)}
assert [round(o["E"],8) for o in cases.values()]==[10.68103928,10.74718687]
printed=[.68,.52,.55,.75]
assert round(sum(printed)+sum(cells[p][2] for p in zip(w,roles(w,"M1"))),2)==11.9
perms=[(seq,data) for seq in permutations(w) if (data:=output(seq,"M1"))["E"] is not None]
assert len(perms)==2
basewords="fachys ykal ar ataiin shol shory cthres y kor sholdy"
assert basewords in plain
assert len(basewords.split("."))==1 and chars(basewords).count(" ")==9
fullline_count=[sum(output(chars(q),mode)["E"] is not None for q in basewords.split()) for mode in ("M2","M1")]
assert fullline_count==[0,1]

held=("f31v","f94r","f76v")
loc={n for n in ("f1r",*held)}
strict_pat=re.compile("[a-z]+")
erasable_pat=re.compile("[a-z!?*]+")
results={}
for name,(file,h,enc,hand) in pins.items():
    records={key:{} for key in loc}
    for line in read(file,h,enc).splitlines():
        if not line.startswith("<"):continue
        rawid,mid,surface=line[1:].partition(">")
        if not mid or "," not in rawid:continue
        a,b=rawid.split(",",1)
        plate,dot,n=a.partition(".")
        if plate not in loc or not dot or not n.isdecimal():continue
        tag,semicolon,scribe=b.partition(";")
        if tag.endswith("P0") and (scribe or None)==hand:
            s=re.sub(r"<[^<>]*>",lambda m:"." if m[0].startswith("<-") else "",surface)
            records[plate][int(n)]=(surface.strip(),s.translate(str.maketrans(".,","  ")).split())
    stations = {}
    for plate in held:
        panel=records[plate]
        first=panel[min(panel.keys())][1]
        strict_first=[x for x in first if strict_pat.fullmatch(x)]
        first_scan={"n_raw":len(first),"n_strict":len(strict_first),"scorable":sum(not output(chars(x))["missing"] for x in strict_first)}
        assert first_scan["scorable"]==0
        strict = [x for _,line in panel.values() for x in line if strict_pat.fullmatch(x)]
        erase = [x for _,line in panel.values() for x in line if erasable_pat.fullmatch(x) and re.search("[a-z]",x)]
        first_missing=Counter()
        scored=Counter()
        for group in strict:
            ev=output(chars(group))
            if ev["missing"]:first_missing[ev["missing"][0]]+=1
            else:scored[group]+=1
        scored2=[q for q in erase if output(chars(q))["E"] is not None]
        stations[plate]={
          "strict_limit":len(strict),"number_of_unresolved_source_groups":sum(len(seq) for _,seq in panel.values())-len(strict),
          "strict_first_line":first_scan,"strict_passed_same_form":dict(scored),
          "after_erasure_number":len(erase),"after_erasure_scored":len(scored2),
          "first_unpublished_cells":[[g,c,n] for (g,c),n in sorted(first_missing.items(),key=lambda v:(-v[1],v[0]))]
        }
    first_all=sum(u["strict_first_line"]["n_raw"] for u in stations.values())
    first_strict=sum(u["strict_first_line"]["n_strict"] for u in stations.values())
    strict=sum(u["strict_limit"] for u in stations.values())
    pass_lim=sum(sum(u["strict_passed_same_form"].values()) for u in stations.values())
    firstsource=records["f1r"][1]
    assert firstsource[1][0]=="fachys" and len(firstsource[1])==10
    results[name]={"f1r_1":firstsource,"held_strict_groups":strict,"held_scored_complete":pass_lim,
        "held_first_three_row_groups_raw_strict":[first_all,first_strict],"by_held_panel":stations}
assert [(results[k]["held_strict_groups"],results[k]["held_scored_complete"]) for k in pins]==[(549,3),(574,5),(587,3)]
max_drift_if_each_charges_0_05_and_angles_0_5 = 5*.05+4*3*math.radians(.5)
assert max_drift_if_each_charges_0_05_and_angles_0_5 < 11.9-cases["0.0"]["E"]
out={"paper_body_date":"2026-01-18","html_citation_date":"2026-01-01","states_public_reproduced_for_E":len(cells),
    "stated_matrix_total":120,"printed_case_missing":real,
    "formula_first_f_component_magnitudes":[math.cos(math.radians(29)),math.sin(math.radians(29))],
    "paper_case_mid1_two_penalties":cases,"paper_displayed_pair_terms":printed,
    "threshold_category_under_point_8_1":"distance in [2.5, 4); not the <2.5 category; not an accuracy estimate",
    "rounding_sensitivity_upper_bound_if_angles_are_off_half_degree_and_each_charge_0_05":max_drift_if_each_charges_0_05_and_angles_0_5,
    "printed_sentence_first_when_passed_literally":[len(basewords.split(".")),chars(basewords).count(" ")],
    "corrected_separator_old_authorities_scorable_of_ten_under_each_tie":fullline_count,
    "foil_fooys":output(chars("fooys")),
    "shuffle_of_same_five_glyphs": {"tried":math.factorial(len(w)),"scorable":[["".join(seq),data] for seq,data in perms]},
    "excerpts_and_frozen_addresses":results}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
