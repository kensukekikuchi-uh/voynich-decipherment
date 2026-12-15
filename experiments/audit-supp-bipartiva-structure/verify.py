"""Independent finite re-count of the R58 data; no imports from the original audit, no network."""
import argparse
import collections
import csv
import gzip
import hashlib
import itertools
import json
import pathlib
import re

cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument("--data", type=pathlib.Path, required=True)
cli.add_argument("--yale-atlas", type=pathlib.Path, required=True)
cli.add_argument("--frozen", type=pathlib.Path, default=pathlib.Path("../round58-bipartiva"))
opts=cli.parse_args()
outdir=pathlib.Path(__file__).resolve().parent
manifest=opts.frozen.joinpath("SHA256SUMS")
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=="2326a7276a2beadd1ee30fc39889e67078baac8107e54d8bc22984bc339eb233"
for row in manifest.read_text().splitlines():
    sha,name=row.split(None,1)
    assert hashlib.sha256(opts.frozen.joinpath(name).read_bytes()).hexdigest()==sha
meta=json.loads(opts.frozen.joinpath("sources.json").read_text())
def ingest(n):
    rec=meta[n]
    path=opts.frozen/rec["url"] if n=="geometry.json" else opts.yale_atlas/"129.jpg" if n=="1006203.jpg" else opts.data/n
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==rec["sha256"], n
    return b

def parse_ivtff(b):
    blocks={}
    for row in b.decode("latin1").splitlines():
        if not row.startswith("<f"):continue
        leader,delimiter,txt=row[1:].partition(">")
        if not delimiter or len(leader.split(","))!=2:continue
        loc,role=leader.split(",")
        if (loc,role)==("f89v2.26","!Lf"):continue
        txt=txt.lstrip()
        # Leading notes are not empty circles or missing letters.
        while txt.startswith("<"):
            _,x,rest=txt.partition(">")
            if not x: break
            txt=rest.lstrip()
        # Keep a boundary at internal annotations. Unknown glyphs,
        # undecided alternatives and unusual characters are still in the token.
        txt=re.sub("<[^>]*>","|",txt)
        assert loc not in blocks, loc
        blocks[loc]=(role,txt.strip())
    return blocks

def tokens(s,weak):
    delim=(".",",","|") if weak else (".","|")
    out=[]
    here=""
    for char in s:
        if char in delim or char.isspace():
            if here:out.append(here)
            here=""
        else:
            here+=char
    if here:out.append(here)
    return out

g=json.loads(ingest("geometry.json"))
half=("f70v1","f71r","f71v","f72r1")
g_set={k:v["set"] for k,v in g["data"].items()}
assert collections.Counter(g_set.values())=={"half":4,"full":8}
assert set(half)=={k for k in g_set if g_set[k]=="half"}
slots=("osheo","tosheo")
expected_heads=dict(zip(half,("dalalody","olkeeody","osheo","oteeo")))
panel_sensitive={}
for name in ("m47fixzl.txt","IT2a-n.txt","VT0e-n.txt","RF1b-e.txt"):
    B=parse_ivtff(ingest(name))
    ccs=[loc for loc in B if B[loc][0].endswith("Cc") and loc.split(".")[0] in g_set]
    select={p:next(loc for loc in ccs if loc.split(".")[0]==p and B[loc][0]=="@Cc") for p in g_set}
    assert len(ccs)==36 and len(select)==12
    assert set(ccs).difference(select.values()) and all(k in B for k in select.values())
    checkpoints={}
    for weak in (False,True):
        D={loc:tokens(t,weak) for loc,(tag,t) in B.items()}
        assert {k:D[select[k]][0] for k in half}==expected_heads
        assert D["f71v.1"][:2]==["osheo","parar"]
        assert D["f89v1.11"][0]=="osheokaiin" and D["f89v1.13"][0]=="tosheo"
        locs={q:[[loc,i+1] for loc,t in D.items() for i,w in enumerate(t) if w==q] for q in slots}
        assert locs=={"osheo":[["f71v.1",1]],"tosheo":[["f66r.69",1],["f89v1.13",1]]}
        exact_circle={q:[loc for loc in ccs if q in D[loc]] for q in slots}
        assert exact_circle=={"osheo":["f71v.1"],"tosheo":[]}
        checkpoints[str(weak)]={"all_exact":locs,"any_circle_exact":exact_circle}
    semi={loc for loc in select.values() if "osheo" in ''.join(c for c in B[loc][1] if c not in "., \t")}
    assert semi==({"f71v.1","f72r3.1"} if name in ("m47fixzl.txt","RF1b-e.txt") else {"f71v.1"})
    panel_sensitive[name]={"checked_circle_tags":len(ccs),"primary_circle_tags":len(select),
                           "half_first_words":expected_heads,"compact_osheo":sorted(semi),**checkpoints}

old=ingest("text16e6.evt.gz")
full=gzip.decompress(old).decode("latin1").splitlines()
rows={}
for line in full:
    if line.startswith("<f"):
        lead,x,txt=line[1:].partition(">")
        if x and ";" in lead:
            loc,layer=lead.split(";",1)
            rows[(loc,layer)]=txt.strip()
assert next(line for line in full if 'The filler characters' in line and 'used to align' in line)
assert [rows[("f71v.R1.1",layer)].split(".")[:2] for layer in ("H","C")]==[["osheo","parar"],["oshe*","parar"]]
f89={}
for layer in "HFL":
    oldloc=[k[0] for k in rows if k[1]==layer and k[0].startswith("f89v1.P1.")]
    assert oldloc[oldloc.index("f89v1.P1.7")+1:oldloc.index("f89v1.P1.7")+3]==["f89v1.P1.7a","f89v1.P1.9"]
    assert rows[("f89v1.P1.7a",layer)].endswith("=")
    s=rows[("f89v1.P1.7",layer)].replace("!","").replace("%","")
    a,b=s.split(".")[:2]
    assert a==("osheo" if layer=="F" else "osheokaiin")
    assert rows[("f89v1.P1.9",layer)].split(".")[0]=="tosheo"
    f89[layer]=[a,b]

wanted=set(("bipartiva","bipartiua","bipartita","bipertita"))
observed=collections.Counter()
history=[]
cnt={}
for n in (key for key,val in meta.items() if val["kind"]=="UD"):
    words=0
    sent=""
    for row in ingest(n).decode("utf8").splitlines():
        if row.startswith("# sent_id = "):sent=row.split(" = ",1)[1]
        if not row or row.startswith("#"):continue
        fld=row.split("\t")
        if len(fld)!=10 or not re.fullmatch("[0-9]+",fld[0]):continue
        words+=1
        low=fld[1].lower()
        if low in wanted:observed[low]+=1
        if low.startswith(("biparti","biperti")):
            history.append([n,sent,fld[0],fld[1],fld[2],fld[3]])
    cnt[n]=words
assert len(cnt)==10 and sum(cnt.values())==903662 and not observed
assert [(x[1],x[2],x[3]) for x in history]==[("52727","3","bipertito"),("DVE-109","5","bipartitum")]

dic=[r.split() for r in ingest('m38whitaker.txt').decode('latin1').splitlines() if r.startswith(("bipart","bipert"))]
adj=[r for r in dic if r[0]=="bipartit" and r[1]=="bipartit" and r[2:5]==["ADJ","1","1"]]
vs=[r for r in dic if r[:7]==["biparti","bipart","bipartiv","bipartit","V","3","4"]]
assert len(adj)==len(vs)==1
infl=ingest("m38inflect.txt").decode("latin1").splitlines()
vtab=[]
for row in infl:
    code=row.partition("--")[0].split()
    if re.match(r"^V\s+[03]\s+[04]\s",row) and len(code)>=11 and code[8]=="3":vtab.append(code)
assert len(vtab)==32 and not any(c[10]=="a" for c in vtab)
# A declared necessary-condition test only. V/other vowel standards/abbreviations
# outside the printed conditions are not inferred from this result.
r_equiv=("r","rr")
p_equiv=("p","f")
C=("g","c","x")
ends=("b","v","u","y")
paths={"pasar":(p_equiv,C,r_equiv),"parar":(p_equiv,r_equiv,r_equiv),
       "osheo":(ends,p_equiv,r_equiv,("t","c"),ends),
       "tosheo":(("n","m"),("n","m"),ends,p_equiv,r_equiv,("t","c"),ends)}
for raw,skel,pass_ in (("pasar","pgr",True),("parar","pgr",False),("osheo","bprtv",True),
                        ("tosheo","nnbprtv",True),("osheo","bprtt",False),("osheo","bprttum",False)):
    pset={''.join(x) for x in itertools.product(*paths[raw])}
    assert (skel in pset)==pass_, (raw,skel)
vat=json.loads(ingest("m58vat.json"))
assert any(m["label"]=="Date" and m["value"]==["sec. XV-XVI"] for m in vat["metadata"])
assert any(c.get("label")=="26v" and c["@id"].endswith("/p0062") for seq in vat["sequences"] for c in seq["canvases"])
assert "17r-54v Dante Alighieri" in ingest("m58vat.json").decode("utf8")
for n in ("m58pr.htm","m58vat26v.jpg","1006235.jpg","1006203.jpg"):
    ingest(n)
with (outdir/"ADDED_SOURCES.tsv").open(encoding="utf8",newline="") as f:
    for o in csv.DictReader(f,delimiter="\t"):
        b=(opts.yale_atlas/o["filename"]).read_bytes()
        assert hashlib.sha256(b).hexdigest()==o["sha256"]
out={"IVTFF":panel_sensitive,"Stolfi_f89v1_P1_7":f89,"Latin_total":sum(cnt.values()),"Latin_series":history,
     "Whitaker_3_or_0_4_or_0_stem3_endings":len(vtab),"Whitaker_of_those_a":0,
     "input_photographs":"all named SHA checked; morphology and labels not automatically verified"}
print(json.dumps(out,indent=2,ensure_ascii=False))
