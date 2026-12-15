#!/usr/bin/env python3
"""Independent reimplementation of one published Voynich path/spacing predicate."""
from dataclasses import dataclass
from functools import lru_cache
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import json
import random
import re
import subprocess
import sys

P=Path(__file__).resolve().parent
R=json.loads((P/"RULES.json").read_text())
WALL=tuple(R["wall19"])
GLIDE=tuple(R["shortcut5_direction"])
PE=frozenset(R["primary_exit"])
XE=frozenset(R["permissive_exit"])
RULES={"sta":R["sta_codes"],"eva":R["eva_codes"]}
LETTER_PATTERN=re.compile(r"[a-z]+")
STRONG=re.compile(r"^<(f[0-9]+[rv][0-9]*)\.(\d+),.([A-Za-z0-9]{2})>\s*(.*)$")
MANI=re.compile(r"\bf([1-9][0-9]{0,2})[rv][0-9]*\b",re.I)
EXCLUDE=frozenset(map(int,json.loads((P/"EXCLUDE.json").read_text())["cited_physical_leaf_numbers"]))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def edges(direction):
    allowed=set(WALL)|{e[::-1] for e in WALL}
    allowed.update(GLIDE)
    if direction=="undir":
        allowed.update(e[::-1] for e in GLIDE)
    else:
        allowed.add("YC")
    return frozenset(allowed)

E0=edges("undir")
E1=edges("dir")
assert len(WALL)==19 and len({''.join(sorted(e)) for e in WALL+GLIDE})==24
assert len(E0)==48

def split_rows(path,role,manner):
    roles={"P0"} if role=="P0" else None
    out={}
    for L in path.read_text(encoding="latin1").splitlines():
        m=STRONG.fullmatch(L)
        if not m:
            continue
        face,no,kind,txt=m.groups()
        if ((roles is None and not kind.startswith("P")) or
            (roles is not None and kind not in roles)):
            continue
        k=(face,int(no))
        assert k not in out,k
        # Preserve suppressed boundaries inside alternate spellings; never emit them as actual slots.
        txt=re.sub(r"\[[^\[\]]*\]",lambda a:a[0].replace(".", "§").replace(",", "¬"),txt)
        txt=re.sub(r"<-[^<>]*>", "|",txt)
        txt=re.sub(r"<[^<>]*>","",txt)
        txt="".join(txt.split())
        if manner=="split":
            txt=txt.replace(",",".")
        if manner=="join":
            txt=txt.replace(",","")
        groups=tuple(tuple(t for t in block.split(".") if t) for block in txt.split("|"))
        out[k]=groups
    return out

def leaf_number(face):
    return int(re.match(r"f(\d+)",face)[1])

def decode(word, edition):
    return _decode(word, edition)

@lru_cache(maxsize=None)
def _decode(word, edition):
    known=RULES[edition]
    if edition=="sta":
        if len(word)%2 or not re.fullmatch(r"(?:[A-Z][0-9a-z])+",word):
            return None,("uncertain_or_separators",)
        seq=tuple(word[i:i+2] for i in range(0,len(word),2))
        unknown=tuple(u for u in seq if u not in known)
        if unknown:
            return None,unknown
    else:
        if not LETTER_PATTERN.fullmatch(word):
            return None,("uncertain_or_separators",)
        i=0;a=[]
        while i < len(word):
            guess=next((word[i:i+n] for n in (4,3,2,1) if i+n<=len(word) and word[i:i+n] in known),None)
            if guess is None:
                return None,("out_of_print_eva_"+word[i],)
            a.append(guess)
            i+=len(guess)
        seq=tuple(a)
    return tuple((u,known[u]) for u in seq),()

@lru_cache(maxsize=90000)
def shape(up):
    x="".join(t[1] for t in up)
    src={}
    j=-1
    for i,u in enumerate(up):
        j+=len(u[1])
        src[j]=i
    bad0=tuple(i for i in range(len(x)-1) if x[i]!=x[i+1] and x[i:i+2] not in E0)
    bad1=tuple(i for i in range(len(x)-1) if x[i]!=x[i+1] and x[i:i+2] not in E1)
    return x,src,bad0,bad1

def role_exit(up, strict=False):
    if len(up)<2:
        return False
    a,_,bad,_=shape(up)
    if bad:
        return False
    return (a[-1] in PE and all(x not in PE for x in a[:-1])) if strict else a[-1] in XE

def as_cut(up, i, strict=False):
    return role_exit(up[:i],strict) and role_exit(up[i:],strict)

def force_two_allowed(up, x, src, bad, symbols, strict=False):
    ii=[src[b]+1 for b in bad if b in src and up[src[b]][0] in symbols]
    if len(ii)!=2:
        return False
    i,j=ii
    return all(role_exit(z,strict) for z in (up[:i],up[i:j],up[j:]))

def l_letters(ed):
    return frozenset(("l","r") if ed=="eva" else ("B2","C1"))

def m_letter(ed):
    return "m" if ed=="eva" else "B3"

@lru_cache(maxsize=45000)
def flags(up,ed):
    x,src,bad0,bad1=shape(up)
    ll=l_letters(ed)
    bx=Counter(bad_steps=len(bad0), steps=len(x)-1, nonself_steps=sum(a!=b for a,b in zip(x,x[1:])))
    bx["offgraph_directional_sensitivity_steps"]=len(bad1)
    for i in bad0:
        bx["off_after_class_"+x[i]]+=1
        if i in src and up[src[i]][0] in ll:
            bx["off_after_literal_l_r"]+=1
    bx["raw_path"]=int(not bad0)
    bx["raw_path_directed_shortcuts"]=int(not bad1)
    bx["raw_and_primary_final"]=int(not bad0 and x[-1] in PE)
    bx["raw_and_permissive_final"]=int(not bad0 and x[-1] in XE)
    bx["raw_exit_stops_and_starts_elsewhere"]=int(not bad0 and x[-1] in PE and all(a not in PE for a in x[:-1]))
    bx["primary_exit_any_position_final"]=int(x[-1] in PE)
    bx["has_primary_exit_pre_final"]=int(any(a in PE for a in x[:-1]))
    bx["raw_primary_exits_seen_before_final"]=int(not bad0 and any(a in PE for a in x[:-1]))
    bx["one_source_sign"]=int(len(up)==1)
    bx["two_plus_source_signs"]=int(len(up)>=2)
    if len(up)>=2:
        for f in ("raw_path","raw_and_permissive_final","raw_exit_stops_and_starts_elsewhere","has_primary_exit_pre_final"):
            bx[f+"_among_2plus"]+=bx[f]
    if len(bad0)==1 and bad0[0] in src:
        ci=src[bad0[0]]+1
        old,new=up[ci-1]
        bx["one_cross_unit_invalid_step_after_"+new[-1]]+=1
        if as_cut(up,ci):
            t=("l_r" if old in ll else "m" if old==m_letter(ed) else
                   "other_final_class" if new[-1] in "YNS" else "other")
            bx["onecut_after_"+t]+=1
            if as_cut(up,ci,True):
                bx["onecut_strict_after_"+t]+=1
    bx["two_invalid_steps"]=int(len(bad0)==2)
    bx["twocut_after_l_r"]=int(len(bad0)==2 and force_two_allowed(up,x,src,bad0,ll))
    if len(up)>=4:
        # Removing the violating-junction requirement lets a valid path be parsed differently.
        n=sum(up[ci-1][0] in ll and as_cut(up,ci) for ci in range(2,len(up)-1))
        bx["allows_at_least_one_cut_at_l_r_without_bad_edge_requirement"]=int(n>=1)
        bx["allows_multiple_cuts_at_l_r_without_bad_edge_requirement"]=int(n>=2)
        bx["raw_permissive_final_and_alternative_cut_at_l_r"]=int(n>=1 and bx["raw_and_permissive_final"])
    return bx

def class_control_test():
    for w in ("cheol","sheol","qokeedy","qokedy"):
        up,_=decode(w,"eva")
        z=flags(up,"eva")
        assert z["raw_path"] and z["raw_and_permissive_final"],w
    up,_=decode("qiin","eva")
    assert not flags(up,"eva")["raw_path"]
    assert flags(decode("chol.chedy".replace(".",""),"eva")[0],"eva")["onecut_after_l_r"]
    return True

def synthetic(annot,ed):
    ll=l_letters(ed)
    made=defaultdict(Counter)
    for a,b in zip(annot,annot[1:]):
        if a is None or b is None or not (role_exit(a) and role_exit(b)):
            continue
        u=a[-1]
        category="l_r" if u[0] in ll else "m" if u[0]==m_letter(ed) else u[1][-1]
        stats=made[category]
        stats["positive_known_strong_graph_valid_pairs"]+=1
        both=a+b
        x,src,bad,_=shape(both)
        jun=sum(len(e[1]) for e in a)-1
        if bad:
            stats["artificial_fusion_violates_graph"]+=1
            assert bad==(jun,)
            if as_cut(both,len(a)):
                stats["onecut_recovers_source_dot_allowing_category"]+=1
        else:
            stats["artificial_fusion_already_legal"]+=1
    return made

def sham_sample(up,ed,generator,n=16):
    if len(up)<4 or len(set(up[1:-1]))<2:
        return None
    mid=list(up[1:-1])
    z=flags(up,ed)
    d=Counter(movable=1,orig_path=z["raw_path"],orig_strict=z["raw_exit_stops_and_starts_elsewhere"],
              orig_split_lr=z["onecut_after_l_r"],orig_any_permissive=z["raw_and_permissive_final"])
    for _ in range(n):
        generator.shuffle(mid)
        w=(up[0],*mid,up[-1])
        x, src, bad, _ = shape(w)
        d["draws"]+=1
        d["shuffled_raw_path"]+=int(not bad)
        d["shuffled_strict"]+=int(not bad and x[-1] in PE and all(v not in PE for v in x[:-1]))
        d["shuffled_raw_permissive"]+=int(not bad and x[-1] in XE)
        if len(bad)==1 and bad[0] in src:
            si=src[bad[0]]
            d["shuffled_onecut_lr"]+=int(w[si][0] in l_letters(ed) and as_cut(w,si+1))
    return d

def desc(words,ed,scope,cross=False,positive=False,negative=False):
    totals=Counter()
    failures=Counter()
    recurring=Counter()
    accepted_by_form={}
    by_leaf=defaultdict(Counter)
    synt=defaultdict(Counter)
    sham=Counter()
    cross_cand=[]
    all_anchors=defaultdict(Counter)
    for (face,line),groups in words.items():
        leaf=leaf_number(face)
        if scope=="uncited" and leaf in EXCLUDE:
            continue
        totals["written_p0_or_broader_lines_counted"]+=1
        acc=by_leaf[face]
        acc["rows"]+=1
        ordinal=0
        for block in groups:
            units=[]
            for word in block:
                units.append(decode(word,ed))
            if positive:
                for k,v in synthetic([u for u,_ in units],ed).items():
                    synt[k].update(v)
            for slot,(w,(up,missing)) in enumerate(zip(block,units)):
                ordinal+=1
                totals["transcribed_slots_before_filter"]+=1
                if up is None:
                    totals["ineligible_written_slots"]+=1
                    failures.update(set(missing))
                    continue
                good=flags(up,ed)
                totals["eligible_written_slots"]+=1
                totals.update(good)
                acc["eligible_written_slots"]+=1
                for tag in ("bad_steps","steps","off_after_literal_l_r","onecut_after_l_r",
                            "twocut_after_l_r","raw_path","raw_and_permissive_final","raw_exit_stops_and_starts_elsewhere"):
                    acc[tag]+=good[tag]
                recurring[w]+=1
                accepted_by_form[w]=(good["raw_path"],good["raw_and_permissive_final"],
                     good["raw_exit_stops_and_starts_elsewhere"],good["onecut_after_l_r"],
                     good["onecut_after_other_final_class"],good["twocut_after_l_r"])
                if negative:
                    gen=random.Random(f"kummervold-position-grounded-audit/n1/{ed}/{face}/{line}/{ordinal}")
                    res=sham_sample(up,ed,gen)
                    if res is not None:
                        sham.update(res)
                if cross and (good["onecut_after_l_r"] or good["onecut_after_other_final_class"]):
                    # Both unambiguous flanks are necessary to place the same word in another edition.
                    want="literal_l_r" if good["onecut_after_l_r"] else "other_valid_final_YNS"
                    all_anchors[want]["repair_tokens"]=all_anchors[want].get("repair_tokens",0)+1
                    if not 0<slot<len(block)-1 or units[slot-1][0] is None or units[slot+1][0] is None:
                        continue
                    x,src,bad,_=shape(up)
                    si=src[bad[0]]+1
                    sp=sum(len(v[0]) for v in up[:si])
                    a,b=block[slot-1],block[slot+1]
                    cross_cand.append({"kind":want,"face":face,"line":line,"pos":ordinal,"left":a,
                        "unit":w,"right":b,"raw_cut_index":sp,"model_splits":[w[:sp],w[sp:]],
                        "classes":[x[:bad[0]+1],x[bad[0]+1:]]})
                    all_anchors[want]["exact_3_slot_source_window"]+=1
    metrics=("raw_path","raw_with_permissive_end","strict_exit_gate","literal_l_r_onecut",
             "YNS_onecut","literal_l_r_twocut")
    totals["all_eligible_distinct_spellings"]=len(recurring)
    for freq in (1,2):
        selected=[w for w,n in recurring.items() if n>=freq]
        eligible_n=sum(recurring[w] for w in selected)
        block={
            "distinct_spellings":len(selected),
            "occurrences":eligible_n,
            "distinct_accepted":{k:sum(accepted_by_form[w][j] for w in selected) for j,k in enumerate(metrics)},
            "occurrence_accepted":{k:sum(accepted_by_form[w][j]*recurring[w] for w in selected) for j,k in enumerate(metrics)},
        }
        all_anchors["spelling_minimum_frequency_"+str(freq)]=block
    active={k:dict(v) for k,v in by_leaf.items() if v["eligible_written_slots"]>0}
    totals["surfaces_with_eligible_words"]=len(active)
    totals["physical_leaves_with_eligible_words"]=len({leaf_number(k) for k in active})
    result={"core":totals,"exclusions_by_unusable_source_symbol_most_common":failures.most_common(60),
            "conditional_permutation_same_words":sham,
            "known_strong_boundaries_glued_positives":synt,
            "cross_source_shape_counts_and_frequency_tables":all_anchors}
    if cross:
        result["fixed_repair_candidates_with_exact_two_flanks"]=cross_cand
    result["eligible_surface_totals"]={k:active[k] for k in sorted(active,key=lambda a:catalog_key(a,0,0))}
    return result

def catalog_key(f,l,p):
    m=re.fullmatch(r"f(\d+)([rv])(\d*)",f)
    return int(m[1]),m[2],int(m[3] or "0"),l,p

def windows(line):
    """Return runs of transcribed strings for exact alignment, preserving boundary kind."""
    for block in line:
        buf=""; b={}
        for w in block:
            if re.fullmatch(r"[a-z]+(?:,[a-z]+)*",w):
                parts=w.split(",")
                for i,t in enumerate(parts):
                    b[len(buf)]="weak" if i else "strong"
                    buf+=t
            else:
                if buf:
                    b[len(buf)]="unavailable_end"
                    yield buf,b
                buf=""; b={}
        if buf:
            b[len(buf)]="strong"
            yield buf,b

def other_status(a,line):
    left,unit,right=(a[k] for k in ("left","unit","right"))
    needle=left+unit+right
    if not line:
        return {"state":"absent_locus"}
    hits=[]
    for word,m in windows(line):
        s=word.find(needle)
        while s>=0:
            v,e=s+len(left),s+len(left)+len(unit)
            outer=(s,v,e,e+len(right))
            if all(m.get(u)=="strong" for u in outer):
                section={u-v:a for u,a in m.items() if v<u<e}
                hits.append((section.get(a["raw_cut_index"],"none"),section))
            s=word.find(needle,s+1)
    if not hits:
        return {"state":"no_anchored_exact_window"}
    if len(hits)!=1:
        return {"state":"multiple_anchored_exact_windows","windows":len(hits)}
    kind,section=hits[0]
    other=[j for j,k in section.items() if j!=a["raw_cut_index"]]
    return {"state":{"strong":"strong_split_at_cut","weak":"weak_split_at_cut","none":"same_join_at_cut"}[kind],
            "other_internal_cuts":other}

def transpose(zz,path_by_edition):
    by=defaultdict(Counter)
    pp={}
    for ed,p in path_by_edition.items():
        pp[ed]=split_rows(p,"P0","hold")
    for a in zz:
        a["compare"]={}
        for ed, rows in pp.items():
            ref=other_status(a,rows.get((a["face"],a["line"])))
            a["compare"][ed]=ref
            by[a["kind"]][ed+"/"+ref["state"]]+=1
    return {"status_counts":by,"candidate_positions":zz}

def subset_for_images(candidates):
    z=sorted(candidates,key=lambda a:catalog_key(a["face"],a["line"],a["pos"]))
    out={}
    for kind in ("literal_l_r","other_valid_final_YNS"):
        for case in ("agreement","split_or_weak"):
            candidates=[a for a in z if a["kind"]==kind]
            seen=set()
            for a in candidates:
                it,rf=[a["compare"][ed]["state"] for ed in ("IT2a","RF1b-EVA")]
                if case=="agreement":
                    yes=(it==rf=="same_join_at_cut" and
                         not a["compare"]["IT2a"]["other_internal_cuts"] and
                         not a["compare"]["RF1b-EVA"]["other_internal_cuts"])
                else:
                    yes=any(v in ("strong_split_at_cut","weak_split_at_cut") for v in (it,rf))
                if not yes:
                    continue
                leaf=leaf_number(a["face"])
                if leaf not in seen and len(seen)<2:
                    out.setdefault(kind+"/"+case,[]).append(a)
                    seen.add(leaf)
    return out

def check_sources(cache):
    with (P/"INPUTS.tsv").open() as f:
        files={r["local_file"]:(cache/r["local_file"],r["sha256"])
               for r in csv.DictReader(f,delimiter="\t")}
    for nm,(p,h) in files.items():
        assert digest(p)==h,(nm,p)
    text=subprocess.check_output(["pdftotext","-layout",str(files["main.pdf"][0]),"-"]).decode("utf-8")
    nums=frozenset(int(m.group(1)) for m in MANI.finditer(text))
    assert nums==EXCLUDE
    return {nm:p for nm,(p,_) in files.items()}

def main(cache):
    assert class_control_test()
    ff=check_sources(cache)
    corpus={}
    for edition,nm,ed in (("RF1b-STA","RF1b-sta.txt","sta"),("ZL3b","ZL3b-n.txt","eva"),
                           ("IT2a","IT2a-n.txt","eva"),("RF1b-EVA","RF1b-er.txt","eva")):
        jp=ff[nm]
        strict_rows=split_rows(jp,"P0","hold")
        x=desc(strict_rows,ed,"all",positive=True)
        y=desc(strict_rows,ed,"uncited",cross=(edition=="ZL3b"),positive=True,negative=edition!="RF1b-EVA")
        corpus[edition]={"primary_all_P0":x,"primary_uncited_leaves_P0":y}
        for variant,role in (("split","P0"),("join","P0"),("hold","all-P")):
            a=desc(split_rows(jp,role,variant),ed,"uncited")
            corpus[edition][variant+"/"+role]={"core":a["core"]}
    probe=corpus["ZL3b"]["primary_uncited_leaves_P0"].pop("fixed_repair_candidates_with_exact_two_flanks")
    tr=transpose(probe,{"IT2a":ff["IT2a-n.txt"],"RF1b-EVA":ff["RF1b-er.txt"]})
    packet={"confirmed_source_pdf_sha":digest(ff["main.pdf"]),"positive_and_negative_planted_paths_pass":True,
         "exact_graph_edges_undirected":sorted(E0),"public_scope_exclusions":sorted(EXCLUDE),
         "corpus":corpus,"cross_eva":tr,"fixed_image_selection":subset_for_images(tr["candidate_positions"])}
    print(json.dumps(packet,ensure_ascii=False,indent=1,sort_keys=True))

if __name__=="__main__":
    main(Path(sys.argv[1]))
