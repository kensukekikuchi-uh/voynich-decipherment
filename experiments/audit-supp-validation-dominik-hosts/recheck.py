#!/usr/bin/env python3
"""Recompute fixed static dispositions without importing either author's parser."""
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations
from pathlib import Path
from zipfile import ZipFile
import ast
import csv
import hashlib
import io
import json
import re
import sys

zfile, yale_file, skeat_file = map(Path,sys.argv[1:])
dig = lambda b: hashlib.sha256(b).hexdigest()
assert dig(zfile.read_bytes())=="b428c0f28215f5c2f50878d3ea84321cadde54d4751ed1238b543e3f2fb116a1"
assert hashlib.md5(zfile.read_bytes()).hexdigest()=="6cc444416d57698775c40bcb7f2e1786"
z=ZipFile(zfile)
prefix="Zenodo_Upload_Package_22049207/"

def fetch(filename):
    key, = [n for n in z.namelist() if n.split("/")[-1]==filename]
    return z.read(key)

manifest=fetch("SHA256SUMS.txt").decode().splitlines()
for entry in manifest:
    h, p=entry.split("  ",1)
    assert dig(z.read(prefix+p.removeprefix("./")))==h, p

def table(name):
    return list(csv.DictReader(io.StringIO(fetch(name).decode("utf-8-sig"))))

states=table("Voynich_Cycle28_Token_Classification_KT_Referent_Overlay_v1.csv")
authors=ast.parse(fetch("Voynich_R2_Frozen_Parser_Transfer_v1.py").decode())
literal_vars={}
for statement in authors.body:
    if isinstance(statement,ast.Assign) and isinstance(statement.targets[0],ast.Name):
        key=statement.targets[0].id
        if key in ("core_inventory","via_to_rule","priority"):
            literal_vars[key]=ast.literal_eval(statement.value)
        if key=="outer_atoms":
            literal_vars[key]=ast.literal_eval(statement.value.args[0].args[0])
CORE=literal_vars["core_inventory"]
RANK=tuple(sorted(literal_vars["priority"],key=literal_vars["priority"].get))
ATOMS=frozenset(literal_vars["outer_atoms"])
AB=lambda r:r["new_tier"] in ("A","B")
REC=lambda r:r["new_via"]=="recursive"
BOUND=("eol","or","al","ar")

@cache
def split_atoms(s):
    if not s:return ()
    for j in range(len(s),0,-1):
        if s[:j] in ATOMS:
            tail=split_atoms(s[j:])
            if tail is not None:return (s[:j],)+tail

def e_forms(w):
    for t in BOUND:
        mark="e"+t
        if w[-len(mark):]==mark:
            yield (w[:-len(mark)],t)

@cache
def options(w):
    result={r:[] for r in RANK}
    for rule,t,replace in (("OtoY","o","y"),("EOtoOL","eo","ol"),
        ("AIIRtoAIR","aiir","air"),("AIRtoAR","air","ar"),("AIIINtoAIIN","aiiin","aiin")):
        if w.endswith(t):result[rule].append((w[:-len(t)]+replace,None))
    for rule,pat in (("EOD","eod"),("stageE","che"),("stageE","she")):
        for i in range(len(w)):
            if w[i:i+3]==pat:
                k=i+1 if rule=="EOD" else i+2
                result[rule].append((w[:k]+w[k+1:],None))
    result["boundedE"]=[(p+t,(p,t)) for p,t in e_forms(w)]
    return tuple((rule,base,desc) for rule in RANK for base,desc in result[rule])

def fit(rows):
    good={r["token"] for r in rows if AB(r)}
    bad={r["token"] for r in rows if not AB(r)}
    rec={r["token"] for r in rows if REC(r)}
    exact_no_rec=CORE|{r["token"] for r in rows if AB(r) and not REC(r)}
    root={w:next((w[i:] for i in range(1,len(w)) if w[i:] in exact_no_rec),None) for w in rec}
    stack=defaultdict(set)
    bits=defaultdict(set)
    for w,k in root.items():
        if k is not None:
            p=w[:-len(k)]
            stack[k].add(p)
            bits[k].update(split_atoms(p) or ())
    transform=defaultdict(set)
    for r in rows:
        if r["base"] and r["new_via"] in literal_vars["via_to_rule"]:
            transform[literal_vars["via_to_rule"][r["new_via"]]].add(r["base"])
    bound={(p,t) for w in good for p,t in e_forms(w) if p+t in good|CORE}
    return good,bad,root,stack,bits,transform,bound,exact_no_rec

def checker(config, variant):
    good,bad,root,stack,atoms,transform,bound,exact_no_rec=config
    exact=exact_no_rec if variant=="without_rec_words" else good|CORE
    keys=tuple(stack)
    if variant=="rotated":
        keys=sorted(keys,key=lambda w:dig(("holdout-rival-2026-12-16\x1f"+w).encode()))
        alias=dict(zip(keys,keys[1:]+keys[:1]))
    else:
        alias={k:k for k in keys}
    @cache
    def run(w):
        if w in exact:
            return ("exact",root.get(w,w if w in alias else None))
        if not w or w=="__unk__" or w in bad:return
        for rule,x,tag in options(w):
            ok=(tag in bound) if tag is not None else (x in transform[rule])
            if ok and (inner:=run(x)):
                return (rule,inner[1])
        if variant=="without_rec_packets":return
        for action,pool in (("stack",stack),("outer",atoms)):
            for i in range(len(w)-1,0,-1):
                p,t=w[:i],w[i:]
                seen=run(t)
                owner=alias.get(seen[1]) if seen else None
                if owner and p in pool[owner]:
                    return (action,seen[1])
    return run

full=fit(states)
canon=[r["token"] for r in states if REC(r)]
cert=Counter()
whole_checker=checker(full,"without_rec_words")
for w,n in Counter(canon).items():
    k=full[2][w]
    assert w not in full[-1] and w not in full[1] and k in full[-1] and w[:-len(k)] in full[3][k]
    cert[whole_checker(w)[0]]+=n
assert cert=={"stack":4027,"boundedE":220,"stageE":11}

def ids(f, mode):
    if mode=="panel":return f
    if f=="fRos":
        return {"fused_side":"fold85/86_other","fused_leaf":"fold85/86"}.get(mode, f)
    n,face=re.fullmatch(r"f([0-9]+)([rv])[0-9]*",f).groups()
    if n in ("85","86"):
        if mode=="fused_side":
            return "fold85/86_outer" if f.startswith(("f85r","f86v")) else "fold85/86_other"
        if mode=="fused_leaf":return "fold85/86"
    return n+face if mode in ("side","fused_side") else n

assert dig(yale_file.read_bytes())=="317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309"
ym=json.loads(yale_file.read_bytes())
assert all(re.search(r"85|86",str(x["label"])) for x in ym["items"] if x["id"].endswith(("1006228","1006229","1006230","1006231")))
for suffix in ("1006228","1006229","1006230","1006231"):
    assert any(x["id"].endswith(suffix) for x in ym["items"])

labels=table("Voynich_Controlled_Translation_Reading_Edition_v1_Audit.csv")
splits={}
for mode in ("panel","side","leaf","fused_side","fused_leaf"):
    bins=defaultdict(set)
    for r in states:bins[ids(r["folio"],mode)].add(r["split"])
    both={k for k,s in bins.items() if s=={"Holdout","Discovery"}}
    lines=[r for r in labels if r["split"]=="Holdout" and ids(r["folio"],mode) not in both]
    splits[mode]={"all_groups":len(bins),"mixed_groups":len(both),
        "pure_holdout_reading_edition":[len(lines),sum(len(r["surface"].split()) for r in lines)]}
    if mode=="fused_leaf":
        T=[r for r in states if r["split"]=="Discovery"]
        H=[r for r in states if r["split"]=="Holdout" and ids(r["folio"],mode) not in both]
assert len(T)==27909 and len(H)==906 and len({r["line"] for r in H})==104
assert {ids(r["folio"],"fused_leaf") for r in T}.isdisjoint(ids(r["folio"],"fused_leaf") for r in H)
assert {ids(r["folio"],"fused_leaf") for r in H}=={"18","58"}
config=fit(T)
good,bad=config[:2]
actual={r["token"] for r in T}
novel=[r for r in H if r["token"] not in actual]
assert sum(map(AB,H))==780 and sum(map(AB,novel))==97
assert sum(AB(r) and REC(r) for r in novel)==51
assert not any(r["token"] in CORE for r in novel)

def scan(model):
    groups={"all":H,"novel":novel,"novel_leaf18":[r for r in novel if ids(r["folio"],"leaf")=="18"],
            "novel_leaf58":[r for r in novel if ids(r["folio"],"leaf")=="58"]}
    scores={}
    for k, group in groups.items():
        parsed=[(r,v) for r in group if (v:=model(r["token"]))]
        ab=[(r,v) for r,v in parsed if AB(r)]
        scores[k]={"ab_licensed":len(ab),"ab_total":sum(map(AB,group)),
            "ab_licensed_unique_types":len({r["token"] for r,v in ab}),
            "ab_recursive_licensed":sum(REC(r) for r,v in ab),
            "ab_recursive_total":sum(AB(r) and REC(r) for r in group),
            "cd_licensed":len(parsed)-len(ab),"cd_total":sum(not AB(r) for r in group),
            "ab_recursive_routes":Counter(v[0] for r,v in ab if REC(r))}
    return scores

scores={key:scan(model) for key,model in (
    ("exact_including_core",lambda w:("exact",None) if w in good|CORE else None),
    ("full",checker(config,"all")),
    ("rival_same_frozen_hash_rotation",checker(config,"rotated")),
    ("audit_no_stack_or_atom_at_all",checker(config,"without_rec_packets"))
)}
assert [(s["novel"]["ab_licensed"],s["novel"]["ab_recursive_licensed"],s["novel"]["cd_licensed"])
        for s in list(scores.values())[:3]]==[(0,0,0),(21,15,0),(8,5,0)]

# Literal fields only. Nothing past this section may be read as a synonym or recovered gloss.
field=dict()
raw=fetch("Voynich_Manuscript_Translation_Edition_v1.md").decode()
parts=re.split(r"(?m)^\*\*(f[0-9A-Za-z]+\.[0-9]+)\*\*$",raw)[1:]
for loc,block in zip(parts[::2],parts[1::2]):
    if re.search(r"(?m)^\*\*English:\*\* ",block):
        assert loc not in field
        e=next(x.partition("**English:** ")[2] for x in block.splitlines() if x.startswith("**English:** "))
        c=next(x.partition("*Controlled:* ")[2] for x in block.splitlines() if x.startswith("*Controlled:* "))
        field[loc]=(e,c)
assert len(labels)==len(field)==1609 and {r["line"] for r in labels}==set(field)
english=[sum(field[r["line"]][i]==r[k] for r in labels) for i,k in
    ((0,"natural_rough_translation_v6"),(1,"controlled_translation"),(0,"reading_translation"))]
assert english==[1609,1609,2]

loci=("f18r.4","f18r.5","f18r.6","f58v.17","f58v.18","f58v.19")
aindex={r["line"]:r for r in labels}
sample_transfer={}
for fname in ("ZL3b-n.txt","RF1b-er.txt"):
    contents=fetch(fname).decode()
    details={}
    for loc in loci:
        row, = (v.partition(">")[2].strip() for v in contents.splitlines() if re.match(r"^<"+re.escape(loc)+r",.P0>",v))
        rawtext=re.sub(r"<[^>]+>","",row)
        rawtext=re.sub(r"\[([^\[\]:]+)(?::[^\[\]]+)?\]",lambda m:m[1],rawtext)
        observed=re.findall(r"[a-z]+",rawtext.replace("{","").replace("}",""))
        want=aindex[loc]["surface"].split()
        assert len(observed)==len(want)
        mismatches=[[i,u,v] for i,(u,v) in enumerate(zip(observed,want),1) if u!=v]
        details[loc]={"positions":len(want),"different_source_forms":mismatches,
            "authors_opaque":int(aindex[loc]["opaque_positions_reading_edition"])}
    sample_transfer[fname]=details
assert all(not c["different_source_forms"] for c in sample_transfer["ZL3b-n.txt"].values())
assert [k for k,v in sample_transfer["RF1b-er.txt"].items() if v["different_source_forms"]]==["f58v.17"]
assert sample_transfer["RF1b-er.txt"]["f58v.17"]["different_source_forms"]==[[4,"qokiir","qokar"]]

sdata=skeat_file.read_bytes()
assert dig(sdata)=="53372c14cd5127f9a1af443dffb51695f254821e477472b7ecaf684cd6a2237d"
st=sdata.decode("utf-8-sig").split("HERE BIGINNETH THE DESCRIPCION OF THE ASTROLABIE.",1)[1]
i1,i2,i3=[re.search(r"(?m)^  "+str(i)+r"\. ",st).start() for i in (1,2,3)]
seq=[[ (i,w) for i,w in enumerate(re.findall("[a-z]+",st[a:b].lower()),1) if w in {"ring","turet","moder"}]
     for a,b in ((i1,i2),(i2,i3))]
assert seq==[[(5,"ring")],[(2,"ring"),(7,"turet"),(11,"moder")]]
refs=[w for part in seq for i,w in part]
names=sorted(set(refs))
votes=Counter()
for p in permutations(names):
    remap=dict(zip(names,p))
    renamed=[remap[w] for w in refs]
    votes["preserves_equality_pattern"]+=all((refs[i]==refs[j])==(renamed[i]==renamed[j]) for i in range(len(refs)) for j in range(len(refs)))
    votes["all_known_literals"]+=renamed==refs
assert votes=={"preserves_equality_pattern":6,"all_known_literals":1}

out={"verified_archive_contents":len(manifest),"fidelity_without_exact":dict(positions=len(canon),types=len(set(canon)),
        explicit_stack_witnesses=len(canon),deterministic_route_counts=cert),
     "full_vs_novel_holdout":scores,"split_census":splits,
     "comparison_labels_are_the_original_authors":True,
     "fixed_core_not_in_discovery_ledger_hit_on_any_test_position":sum(r["token"] in CORE-good for r in H),
     "xml_manifest_label_group_separation_test_leaves":sorted({ids(r["folio"],"fused_leaf") for r in H}),
     "csv_field_string_reproduction":english,"fixed_six_rows_position_audit":sample_transfer,
     "published_selection_lines_positions_opaque":[len(labels),sum(len(r["surface"].split()) for r in labels),
        sum(int(r["opaque_positions_reading_edition"]) for r in labels)],
     "chaucer_positional_positive_control":{"positions":seq,"scores":votes}}
print(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True))
