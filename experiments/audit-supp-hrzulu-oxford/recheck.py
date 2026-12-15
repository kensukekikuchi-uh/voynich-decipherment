#!/usr/bin/env python3
"""Independent read-only checks of the fixed HRZULU and Oxford experiment data."""
import argparse
import ast
import csv
from collections import Counter, defaultdict
import hashlib
import io
import itertools as it
import json
import math
from pathlib import Path
import re
from string import ascii_lowercase

MANIFEST = {
    "round30-hrzulu":"356a0bfd876a25e582b4eb860c7cc8f50872e6abc5ae08b4ab4079f239ed21bd",
    "round42-oxford-wind":"0beaa7727567a1a09f9e4011aa7c80802bbfa73ec5cbf58af56b388fe7e3d353",
}
HR_TIP = "f32a43bf23c0645cfc1bc20777689f9493bd65d626e114be1830ae26fc903b31"
HR_START = "b3c397b3c2a4412bc28f0a486416c09f29d8bdcb5be0d4ea90a1440ec745a804"
GUIDE = "5bb50338d66a7e646baca29c7f92809f5acfd56ab6d336b414e8121786f585de"
ED = {
    "IT": ("structure/IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "RF": ("structure/RF1b-e.txt", "e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782"),
    "RFred": ("calendar/RF1b-er.txt", "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
}
CLEAR = re.compile(r"[a-z]+\Z")
LOCUS = re.compile(r"^<(f[^.> ]+\.\d+),.([A-Za-z0-9]{2})>\s*(.+)$")
TAG = re.compile(r"<[^>]*>")

def file(p, sha):
    b = p.read_bytes()
    assert hashlib.sha256(b).hexdigest() == sha, p
    return b

def entries(root, lock):
    out = {}
    for row in lock.decode().splitlines():
        if row.strip():
            sha, path = row.split(maxsplit=1)
            out[path.strip()] = file(root/path.strip(), sha)
    return out

def tsv(b):
    return list(csv.DictReader(io.StringIO(b.decode()),delimiter="\t"))

def folio(locus):
    return locus.split(".",1)[0].rstrip("0123456789")

def source(d,commit_path,sha):
    tree = ast.parse(file(d/commit_path,sha))
    cl = next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="VoynichDecoder")
    initializer = next(m for m in cl.body if isinstance(m,ast.FunctionDef) and m.name=="__init__")
    constants = {a.targets[0].attr:ast.literal_eval(a.value) for a in initializer.body if isinstance(a,ast.Assign)}
    tests = next(a for a in ast.walk(tree) if isinstance(a,ast.Assign) and
                 isinstance(a.targets[0],ast.Name) and a.targets[0].id=="test_cases")
    cases = [(re.search(r"\b(\d+[rv])\b",l).group(1),tuple(w.split())) for l,w in ast.literal_eval(tests.value)]
    dispatch_loop = next(a for a in ast.walk(tree) if isinstance(a,ast.For) and
                         isinstance(a.iter,ast.Name) and a.iter.id=="test_cases")
    assert all(isinstance(a,ast.Expr) and isinstance(a.value,ast.Call) and a.value.func.id=="print"
               for a in dispatch_loop.body)
    greeting = [m.value for m in ast.walk(tree) if isinstance(m,ast.Constant) and isinstance(m.value,str) and "10/10" in m.value]
    assert len(greeting)==1
    return ast.dump(cl,include_attributes=False), constants, cases

def check_domain(data,bundle):
    code, S, cases = source(data,"0-voynich_decoder.py",HR_TIP)
    assert (code,S,cases) == source(data,"1-voynich_decoder.py",HR_START)
    guide = file(data/"0-README.md",GUIDE).decode()
    assert guide == file(data/"1-README.md",GUIDE).decode()
    g,l,exc = (S[k] for k in ["gallows","lexicon","exceptions"])
    p = S["null_prefixes"].removeprefix("^(").removesuffix(")").split("|")
    s = S["null_suffixes"].removeprefix("(").removesuffix(")$").split("|")
    assert p==["qo","ch","sh","y"] and s==["dy","ey","y"] and len(g)==4
    remove = str.maketrans("","", "".join(g))
    def trim(x):
        prefix = next((v for v in p if x.startswith(v)), "")
        x = x[len(prefix):]
        suffix = next((v for v in s if x.endswith(v)), "")
        return x.removesuffix(suffix) if suffix else x
    def run(w):
        if w in exc:
            r,m,stage=exc[w],(),"exception"
        else:
            m = tuple(c for c in g if c in w)
            r = trim(w.translate(remove))
            r,stage = (r,"main") if r else (w.replace("y",""),"fallback")
        msg=l.get(r,"<"+r+">")
        msg= " + ".join(g[c] for c in m)+" ("+msg+")" if m else msg
        return r,m,stage,msg
    # All possible projected (gallow-free) spellings before fallback.
    # If trim(x)==empty, then x is exactly the one removed prefix plus the
    # one removed suffix, allowing either empty. Check rather than assume
    # that each concatenation is legal under the actual precedence.
    projections = {a+b for a,b in it.product([""]+p,[""]+s) if not trim(a+b)}
    y_stripped = {x.replace("y","") for x in projections}
    assert max(x.count("y") for x in projections)==2
    def insertion_candidates(r):
        if "y" in r:
            return
        for count in range(3):
            for positions in it.combinations(range(len(r)+count),count):
                letters = iter(r)
                yield "".join("y" if j in positions else next(letters) for j in range(len(r)+count))
    routes, fallback, impossible, available = {}, {}, [], {}
    masks = [m for i in range(len(g)+1) for m in it.combinations(g,i)]
    for r in l:
        routes[r] = {}
        f = sorted({w for w in insertion_candidates(r) if run(w)[0]==r and run(w)[2]=="fallback"})
        for w in f:
            routes[r].setdefault(run(w)[1],w)
        if f:
            fallback[r]=f
        if not set(r)&set(g):
            for m in masks:
                w = "".join(m)+"qo"+r+"ey"
                assert run(w)[:3]==(r,m,"main")
                routes[r][m]=w
        if not routes[r]:
            assert r.translate(remove).replace("y","") not in y_stripped
            impossible.append(r)
        for w in routes[r].values():
            available.setdefault(run(w)[3],w)
    for w in exc:
        assert run(w)[2]=="exception" and run(w)[0] not in l
        available.setdefault(run(w)[3],w)
    # Independent generator for all short preimages: interleave only a
    # permitted projection with gallows. Compare with all of [a-z], not
    # only the frozen reduced alphabet; no length extrapolation from this.
    woven=set()
    for projection in projections:
        for count in range(5-len(projection)):
            length=count+len(projection)
            if not 1 <= length <=4:
                continue
            for pos in it.combinations(range(length),count):
                for gseq in it.product(g,repeat=count):
                    i,j=iter(projection),iter(gseq)
                    w="".join(next(j) if k in pos else next(i) for k in range(length))
                    if w not in exc:
                        woven.add(w)
    actual=set()
    n=0
    for length in range(1,5):
        for words in it.product(ascii_lowercase, repeat=length):
            w="".join(words)
            if w not in exc and not trim(w.translate(remove)):
                actual.add(w)
            n+=1
    assert woven == actual

    # Source outputs only. Unknown labels are not semantic matches: an
    # unlisted root key is lowercase ASCII in this input domain. Check any
    # possible gallows prefix before disregarding the unknown-only outputs.
    norm=lambda x: x.translate(str.maketrans("",""," \t[]()<>+"))
    phrase=re.search(r'texto_eva = "([^"]+)"',guide).group(1).split()
    claim=re.search(r"Salida esperada: (.+)",guide).group(1).strip().split(" | ")
    assert len(phrase)==len(claim)==7 and ("75v",tuple(phrase)) in cases
    for m in masks:
        gprefix=norm("".join(g[c] for c in m))
        for y in map(norm,claim):
            if y.startswith(gprefix):
                assert re.fullmatch(r"[a-z]*",y[len(gprefix):]) is None
    slots={}
    for w,c in zip(phrase,claim):
        r,m,t,msg=run(w)
        slots[w]=dict(root=r, gallows="".join(m), branch=t, exact=msg==c,
            format_normalized=norm(msg)==norm(c),
            some_in_domain_word=next((v for x,v in available.items() if norm(x)==norm(c)),None))
    old=json.loads(bundle["domain.json"])
    assert old["dead"]==impossible
    assert old["unique_senses"]==len(set(l.values()))
    assert old["reachable_senses"]==len({l[r]for r in l if routes[r]})
    for x in old["worked"]:
        y=slots[x["token"]]
        assert (y["exact"],y["format_normalized"],bool(y["some_in_domain_word"])) == (
            x["exact"],x["content"],bool(x["exists_content"]))
    for r,a in old["root_proofs"].items():
        assert set(a["fallback"])==set(fallback.get(r,[])) and set(a["witness"])=={"".join(w)for w in routes[r]}
    # Formatting scope demonstration only; not a translation or in-domain
    # counterexample. The original function does not lowercase inputs.
    assert not CLEAR.fullmatch("Para") and run("Para")[3]=="<Para>"
    assert run("kqoey")[:3]==("kqoe",("k",),"fallback")
    dec=Counter()
    for _,words in cases:
        for word in words:
            r,_,stage,_=run(word)
            dec["exceptions" if stage=="exception" else "listed_roots" if r in l else "unknown"]+=1
    assert dec==Counter(exceptions=11,listed_roots=10,unknown=23)
    return dict(roots=len(l), unreachable=impossible, reachable_roots=sum(bool(v) for v in routes.values()),
      distinct_dictionary_meanings=[len({l[r] for r in l if routes[r]}),len(set(l.values()))],
      valid_pre_fallback_gallow_free_strings=sorted(projections),
      same_projections_after_removing_y=sorted(y_stripped),
      dead_root_evidence={r:r.translate(remove) for r in impossible},
      dictionary_fallback_examples=fallback, main_witness_gallows_count=sum(len(routes[r]) for r in l if not set(r)&set(g)),
      full_lowercase_alphabet_words_length_1_to_4=n,fallback_inputs_short=len(actual),fallback_outputs_short=len({w.replace("y","") for w in actual}),
      actual_guide_slots=slots,demo_44_counts=dict(dec),outside_domain_format_sentinel=run("Para")[3]),cases,run,l

def manuscript(project,bundle,cases,run,lex):
    old = json.loads(bundle["loci.json"])
    panels = {}
    strict = {}
    coverage = {}
    labelsets={}
    omit={int(name[:-1]) for name,_ in cases}
    assert sorted(omit)==old["excluded_leaves"]
    widths = {len(q) for _,q in cases}
    requested={q for _,q in cases}
    for edition,(rel,sha) in ED.items():
        raw = file(project/rel,sha).decode("latin1")
        hit=defaultdict(lambda:[[],[]])
        n=Counter()
        labels=defaultdict(set)
        panels[edition]=set()
        per_edition_control=set()
        kept_loci_label_counts=Counter()
        for row in raw.splitlines():
            m = LOCUS.match(row)
            if not m:
                continue
            k,kind,body = m.groups()
            name=folio(k)
            panels[edition].add(name)
            lower=body.lower()
            break_marks=lower.replace("<->","|").replace("<~>","|")
            text=TAG.sub("",break_marks)
            kept= k.startswith("fRos") or int(re.match(r"^f(\d+)",k).group(1)) not in omit
            if kept and kind in ["Lf","Lc"]:
                kept_loci_label_counts[kind]+=1
                token=text.replace("|",".").strip(".")
                if CLEAR.fullmatch(token):
                    labels[kind].add((k,token))
            for part0 in text.split("|"):
                if not part0:
                    continue
                if kept and edition in ["IT","ZL"]:
                    for w in part0.split("."):
                        if CLEAR.fullmatch(w):
                            n["n"]+=1
                            r,m,stage,_=run(w)
                            if stage=="exception":
                                n["direct_exceptions"]+=1
                            elif r in lex:
                                n["by_lexicon"]+=1
                for method,repl in enumerate([".",""]):
                    words = tuple(filter(None,part0.replace(",",repl).split(".")))
                    for j in range(len(words)):
                        for w in widths:
                            part=words[j:j+w]
                            if part in requested and len(part)==w:
                                hit[part][method].append(k)
                    if method!=0:
                        continue
                    for ix,(f,q) in enumerate(cases):
                        if name==("f"+f) and any(all(CLEAR.fullmatch(w) for w in v)
                             for v in (part0.split(".")[j:j+len(q)] for j in range(len(part0.split("."))-len(q)+1))):
                            per_edition_control.add(ix)
        runs={}
        for j,(f,q) in enumerate(cases):
            assert "f"+f in panels[edition]
            observed=hit[q]
            prior=old["claims"][edition]["rows"][j]
            assert list(map(len,observed))==prior["corpus_strict_split_join"] 
            assert [sum(folio(x)=="f"+f for x in r) for r in observed]==prior["target_strict_split_join"]==[0,0]
            if any(observed):
                runs[f]=sorted(set(observed[0]+observed[1]))
        assert len(per_edition_control)==old["claims"][edition]["controls"]["n"]
        strict[edition]=dict(named_faces=10, strict_on_named=0, strict_other_loci=runs, same_face_width_controls=len(per_edition_control))
        if edition in ["IT","ZL"]:
            n["known"]=n["by_lexicon"]+n["direct_exceptions"]
            expected=old["others"][edition]["clear"]
            assert all(int(expected[k])==v for k,v in n.items()),(edition,n)
            assert dict(kept_loci_label_counts)==old["others"][edition]["label_loci"]
            assert all(len(labels[k])==old["others"][edition]["clear_single"][k]["n"] for k in labels)
            labelsets[edition]=labels
            coverage[edition]=dict(n)
    keys={}
    for cat in ["Lf","Lc"]:
        joint=labelsets["IT"][cat]&labelsets["ZL"][cat]
        known=[(k,w) for k,w in sorted(joint) if run(w)[0] in lex or run(w)[2]=="exception"]
        keys[cat]={"both_clear_same":len(joint),"has_lexical_or_exception":known}
        expected=old["identical_labels"][cat]
        assert len(joint)==expected["n"] and len(known)==expected["known"]
        if cat=="Lf":
            seq=[(k,w,"".join(run(w)[1])) for k,w in sorted(joint)]
            groups=defaultdict(set)
            for k,w,gallows in seq:
                if "k"in gallows and "f" not in gallows:
                    groups[folio(k)].add("k")
                if "f"in gallows and "k" not in gallows:
                    groups[folio(k)].add("f")
            keys[cat]["panels_with_both_exclusive_masks"]=[p for p,c in groups.items() if c=={"k","f"}]
            keys[cat]["f88r_exclusive_k_or_f_candidates"]=[x for x in seq if folio(x[0])=="f88r" and ("k"in x[2]) != ("f"in x[2])]
            assert keys[cat]["panels_with_both_exclusive_masks"]==["f88r"]
            assert sorted(z[0]for z in keys[cat]["f88r_exclusive_k_or_f_candidates"])==["f88r.15","f88r.25","f88r.5"]
    return dict(strict_by_witness=strict, other_leaves_coverage=coverage, matched_labels=keys)

def wind(bundle,ox):
    O,X=tsv(bundle["OXFORD-LOCI.tsv"]),tsv(bundle["YALE-LOCI.tsv"])
    inputs={r["name"]:file(ox/r["name"],r["sha256"]) for r in tsv(bundle["sources.tsv"])}
    manifest=json.loads(inputs["oxford-2024.json"])
    canvases={m["label"]:m for m in manifest["sequences"][0]["canvases"]}
    ids={"fol. 7v":"7e83c5c2-9ae7-4eb0-83e6-2a26d74b912d",
         "fol. 40v":"236252ba-c78a-42a7-b69b-6c3fb9854a4f"}
    for label,id in ids.items():
        assert canvases[label]["@id"].endswith(id+".json")
        assert canvases[label]["images"][0]["resource"]["@id"].endswith(id)
    def key(r):
        return r["side_of_page"], r["order_around_cardinal"]
    sides=["top","right","bottom","left"]
    names={key(r) for r in O}
    assert names==set(it.product(sides, ["pre","between","post"])) and len(O)==len(X)==len(names)==12
    assert {key(r)for r in X}==names
    probs={key(r):r for r in X}
    count=Counter((r["order_around_cardinal"],r["strict_status"])for r in X)
    assert count == Counter({("between","1"):4,("pre","U"):4,("post","U"):4})
    base={}
    alt={}
    def point(a,r):
        theta=math.tau*int(a)/360
        return (round(1234+int(r)*math.sin(theta)),round(1758-int(r)*math.cos(theta)))
    for k,r in probs.items():
        base[k] = point(r["candidate_angle_deg"],r["candidate_radius_px"])
        a,b = r["competing_outer_row_angle_deg"],r["competitor_radius_px"]
        if a!="-":
            alt[k]=point(a,b)
    assert len(set(base.values()))==12 and len(set(alt.values()))==8
    assert not set(base.values()) & set(alt.values())
    old=json.loads(bundle["result.json"])
    for r in old["slots"]:
        k=r["side"],r["slot"]
        assert r["strict_geometric_membership"]==probs[k]["strict_status"]
        assert r["compatible_nearby_native_row_xy"]==list(base[k])
        assert r["nearby_extra_line_xy"]==(list(alt[k]) if k in alt else None)
    # Transpose both side and order if reflected. This only permutes the
    # recorded states; no unrecorded or less strict membership is inferred.
    invariant=set()
    for sign,shift in it.product((1,-1),range(4)):
        relabelled={(sides[(sign*sides.index(k[0])+shift)%4],
                     {"pre":"post","between":"between","post":"pre"}[k[1]] if sign==-1 else k[1]):
                    r["strict_status"] for k,r in probs.items()}
        vals=Counter(relabelled.values())
        invariant.add((vals["1"], vals["U"]))
    assert invariant=={(4,8)} and not old["native_holdout_f70r2_executed"]
    no_reference=[key(r) for r in O if r["status_in_f7v_same_side"].startswith("not seen")]
    assert no_reference==[("right","post")]
    return dict(raw_inputs=len(inputs),manuscript_version=manifest["label"],matched_canvas_ids=ids,
        oxford_f40v_compartments=len(names),oxford_same_codex_f7v_memberships=len(names)-len(no_reference),
        unconfirmed_f7v_group=no_reference[0], native_clear_between=4,native_unresolved_flanks=8,
        broad_distinct_nearby_candidate_points=len(base),additional_marked_competitor_points=len(alt),
        native_total_radial_inscriptions_unmeasured_here=True,
        dihedral_mappings=8, clear_and_unresolved_under_each=sorted(invariant),holdout_executed=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("hr_raw",type=Path)
    p.add_argument("wind_raw",type=Path)
    a=p.parse_args()
    by={k:entries(a.project/k,file(a.project/k/"SHA256SUMS",sha)) for k,sha in MANIFEST.items()}
    domain,cases,run,L=check_domain(a.hr_raw,by["round30-hrzulu"])
    h=manuscript(a.project,by["round30-hrzulu"],cases,run,L)
    w=wind(by["round42-oxford-wind"],a.wind_raw)
    print(json.dumps(dict(payloads={k:len(v)for k,v in by.items()}, hrzulu_domain=domain, hrzulu_transcriptions=h, oxford_and_yale=w),indent=2,ensure_ascii=False,sort_keys=True))

if __name__=="__main__":
    main()
