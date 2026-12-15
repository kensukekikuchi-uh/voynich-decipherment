#!/usr/bin/env python3
"""Check R56's scoped transcription census and an explicitly separate VIII addendum."""
import hashlib
from html.parser import HTMLParser
import itertools
import json
import math
from pathlib import Path
import re
import sys

ws=Path(sys.argv[1])
articles=Path(sys.argv[2])
pinned = {
 'ZL3b': ('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT2a': ('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'RF1b': ('calendar/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
}

def read(path, h):
    b = path.read_bytes()
    assert hashlib.sha256(b).hexdigest() == h
    return b.decode('utf-8')

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pieces=[]
        self.hidden=0

    def handle_starttag(self, key, attrs):
        if key in ('script','style'): self.hidden+=1

    def handle_endtag(self, key):
        if key in ('script','style') and self.hidden: self.hidden-=1

    def handle_data(self, data):
        if not self.hidden: self.pieces.append(data)

def article(file, sha):
    page=Page()
    page.feed(read(articles/file,sha))
    t=" ".join(" ".join(page.pieces).split())
    return t

v7=article("kestel7.html","76e85d897787fae80a52039419fb773313a1677688c8a5255436a43d05b8b611")
v8=article("kestel8.html","2561d7c27b6478d632bac10230e086d13bb100f8ef827d0074620e1c72332895")
assert v7.index("3.2. East and West") < v7.index("we shall address this topic after our grammar article") < v7.index("4. Reading of Objective Words")
assert all(x in v8 for x in ("racthey", "Cpheey", "Lak'ha'", "Chhha'", "cfh ch", "cth k’"))

targets = {
    "lik'in": ("l","i","k'","i","n"),
    "lak'in": ("l","a","k'","i","n"),
    "chik'in": ("ch","i","k'","i","n"),
}
inverse={
    "l":("r",), "i":("i",), "a":("a",), "n":("s",), "k'":("t","cth"), "ch":("f","cfh"),
}
variants={k:["".join(p) for p in itertools.product(*(inverse[x] for x in seq))]
          for k,seq in targets.items()}
audit_terms=sorted(set(["racthey","cpheey","sacthhy","acthhy","asar","osar","soeor","soear","sar"]+
                       [v for vs in variants.values() for v in vs]))
control_terms={v for vs in variants.values() for v in vs}
common_panels={"f67v1","f67v2","f68r1","f68r3"}
notes=re.compile(r"<-[^<>]*>|<[^<>]*>")
accepted=re.compile(r"^f([0-9]+[rv][0-9]*|Ros)\.([0-9]+)$")

def loci(body):
    rows={}
    for line in body.splitlines():
        if not line.startswith("<"): continue
        tag, found, raw = line[1:].partition(">")
        if not found or "," not in tag: continue
        location, role = tag.split(",",1)
        if not accepted.fullmatch(location): continue
        panel, line_no=location.rsplit(".",1)
        if len(role)<3 or not raw[:1].isspace(): continue
        record=(panel,int(line_no))
        rows[record]=(role[1:],raw.strip())
    return rows

def words(raw, comma):
    s=notes.sub(lambda m: "." if m[0].startswith("<-") else "",raw)
    s=re.sub(r"[{}!\s]+","",s)
    parts=[b for b in re.split(r"(\[[^\[\]]*\])",s) if b]
    parts=[p.replace(".","·").replace(",","‚") if p.startswith("[")
      else p.replace(",",comma) if comma != "," else p for p in parts]
    return list(filter(None,"".join(parts).split(".")))

def expansions(w):
    bits=re.split(r"\[([^\[\]]*)\]",w)
    return {"".join(v) for v in itertools.product(
        *(b.split(":") if i%2 else [b] for i,b in enumerate(bits))
    )}

def equivalent_pattern(w):
    return len(w)==4 and w[0]==w[2] and len(set(w))==3

def inventory(content):
    rows=loci(content)
    central=[("f67r2",i) for i in range(64,72)]
    panel_keys=central+[("f67r1",7),("f67r1",18),("f57v",1),("f68r2",11)]
    assert all(k in rows for k in panel_keys)
    main={f"{pa}.{i}":list(rows[pa,i]) for pa,i in panel_keys if (pa,i)!=("f67r1",7)}
    role, raw = rows["f67r1",7]
    inside = words(raw,",")
    assert "sar" in inside
    main["f67r1.7"]=[role, [i for i,w in enumerate(inside,1) if w=="sar"]]
    states={}
    for mode,comma in (("retain",","),("split","."),("join","")):
        full=[(pa,i,role,j,w) for (pa,i),(role,raw) in rows.items() for j,w in enumerate(words(raw,comma),1)]
        base=[r for r in full if r[0] in common_panels and r[2].startswith(("L","C","R"))]
        center=[r for r in full if r[:2] in central]
        quad_control=[r for r in base if re.fullmatch("[a-z]{4}",r[-1])]
        quad_center=[r for r in center if re.fullmatch("[a-z]{4}",r[-1])]
        target_hits={k:{"whole_literal":[list(r) for r in full if r[-1]==k],
                        "whole_bracket_extra":[list(r) for r in full if r[-1]!=k and "[" in r[-1] and k in expansions(r[-1])]} for k in audit_terms}
        for term in control_terms | {"racthey"}:
            assert target_hits[term]=={"whole_literal":[],"whole_bracket_extra":[]}, term
        states[mode]={
            "control_slots":len(base),"central_slot_total":len(center),
            "central_shape_1213_among_four_ascii":[sum(equivalent_pattern(r[-1]) for r in quad_center),len(quad_center)],
            "foil_shape_1213_among_four_ascii":[sum(equivalent_pattern(r[-1]) for r in quad_control),len(quad_control)],
            "anchors":{k:{"exact":[list(r) for r in center if r[-1]==k],
                         "bracket_extra":[list(r) for r in center if r[-1]!=k and "[" in r[-1] and k in expansions(r[-1])]}
                       for k in ("asar","osar","soeor","soear","racthey","cpheey")},
            "VIII_direct_sources_total_not_semantics":{
                k:[len(target_hits[k]["whole_literal"]),len(target_hits[k]["whole_bracket_extra"])]
                 for k in ("racthey","cpheey","sacthhy","acthhy")},
            "all_eight_solar_forms_whole_ms_literal":sum(len(target_hits[v]["whole_literal"]) for v in control_terms),
            "all_eight_solar_forms_whole_ms_bracket_extra":sum(len(target_hits[v]["whole_bracket_extra"]) for v in control_terms),
        }
    return {"raw_anchors":main,"counts":states}

result={"vii_printed_east_west_deferred":True,
        "viii_direct_examples_are_not_the_historical_solar_terms":True,
        "audit_solar_inverse_allographs":variants,
        "transcriptions":{}}
for edition,(file,sha) in pinned.items():
    c=read(ws/"voynich-decipherment"/file,sha)
    result["transcriptions"][edition]=inventory(c)

assert [result["transcriptions"][v]["counts"]["retain"]["control_slots"] for v in pinned]==[230,232,227]
assert [result["transcriptions"][v]["counts"]["retain"]["foil_shape_1213_among_four_ascii"] for v in pinned]==[[7,31],[7,30],[6,28]]
# Group- and center-selection sensitivity; these boxes are checking ranges, not an error model.
def dangle(o,a,b):
    v1=(a[0]-o[0],a[1]-o[1])
    v2=(b[0]-o[0],b[1]-o[1])
    z=math.atan2(v1[0]*v2[1]-v1[1]*v2[0],v1[0]*v2[0]+v1[1]*v2[1])
    return round(abs(math.degrees(z)),2)

origin=(3690,1470)
a,b=(3568,1730),(3529,1263)
def samples(p, delta):
    return ((p[0]+dx,p[1]+dy) for dx,dy in itertools.product((-delta,0,delta),repeat=2))
angles=[dangle(o,n,s) for o,n,s in itertools.product(samples(origin,30),samples(a,20),samples(b,20))]
result["angle_sample_f67r2"]={"center":origin,"north_word_group_center":a,"south_word_group_center":b,
                              "angle_deg":dangle(origin,a,b),"sample_count":len(angles),
                              "center_quadrant_tolerance_px_each_axis":30,"label_quadrant_tolerance_px_each_axis":20,
                              "sample_min_max_deg":[min(angles),max(angles)],
                              "audit_approx_visual_ray_intersection_not_blind":(3678,1486),
                              "angle_deg_at_audit_center":dangle((3678,1486),a,b)}
print(json.dumps(result,ensure_ascii=False,indent=2))
