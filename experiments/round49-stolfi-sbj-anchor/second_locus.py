"""Unpaired physical locus named by the author later; no Chinese meaning or pairing is scored.
Usage: python second_locus.py <section per-page HTML> <ZL3b-n> <IT2a-n>.
"""
import hashlib, json, re, sys
from pathlib import Path
v=list(map(Path,sys.argv[1:]))
h=["ab02b37650a8d05f96ab4c00079a05214fa5ae3d5e0db829e45926c47fcedc4d",
   "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
   "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"]
assert [hashlib.sha256(p.read_bytes()).hexdigest()for p in v]==h
report=v[0].read_text()
a=re.search(r"f112v[.]35\s+\|\s+P11\s+\|\s+NoS\s+\|\s+1\s+\|\s+35[-–]35\s+\|\s+not perfect: no starlet", report)
assert a is not None
ans={}
for name,p in zip(("ZL3b","IT2a"),v[1:]):
    q={}
    for title,line in (("immediately_above",34),("candidate_physical_line",35)):
        matches=re.findall(r"^<f112v[.]"+str(line)+r",.P0>\s*(.*)$",p.read_text("latin1"),flags=re.M)
        assert len(matches)==1
        s=matches[0]
        ww=re.sub(r"<[^>]*>","",s).strip(".").split(".")
        assert all(w.isascii() and w.isalpha() for w in ww)
        c="".join(ww)
        q[title]={"locus":"f112v."+str(line),"has_own_start":s.startswith("<%>"),"paragraph_end_tag":s.endswith("<$>"),
        "words":len(ww),"exact_whole_word_markers":{w:ww.count(w)for w in ("daiin","dair","laiin")},
        "substring_markers":{w:c.count(w)for w in ("daiin","dair","laiin")}}
    ans[name]=q
print(json.dumps({"author_076_treats_line_35_as_a_one_line_parag_without_star":bool(a),"different_readers_preserve_line_but_different_parag_choice":ans,"chinese_counterpart":None},indent=2,sort_keys=True))
