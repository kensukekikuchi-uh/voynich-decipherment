#!/usr/bin/env python3
"""Independent read-only chart, source-text, rank and M2 occupancy verification."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import cache
import hashlib
from itertools import combinations, permutations
import json
import math
from pathlib import Path
import re
import unicodedata

LOCKS={
 "round44-lockerby":"fe65b6b7eeb0971ab6fb684f6465c7aead42539b0dbe531582d55a498011c1d8",
 "round45-lockerby-m2":"9890843651f5f552b0ac862852fa6c2db334478bd9909c75c524f6bdbc5761b9",
}
CHART="13336f53ed940fae7baa7503561176e2bb7162a0ba7a814049089ba1fa6b9c51"
RF="eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"
OLD_M2="ed451b39cce77aa11666862633319530199b94e9df20c4f18fba21c56621def6"
OLD_READER="5d5588fbd0ea9047ed829a683ad0b7adff57e33ea349a10141752da02f6e6092"
TAILS=("m","um","s","e","que")
PAGES={"C":3,"F":6,"G":7,"M":13,"T":20}
ALTS=re.compile(r"\[([^:\]]+)(?::[^\]]*)?\]")
HEAD=re.compile(r"^<(f[^.> ]+)>(.*)$")
LINE=re.compile(r"^<(f[^.>, ]+)\.[^>,]+,(.[A-Z][0-9a-zA-Z])>\s*(.*)$")
ANYLINE=re.compile(r"^<([^>,.]+)\.([^>]+),(.)(..)>[ \t]*(.*)$")
LETTERS=re.compile(r"[a-z]+\Z")
BLOCK_PATTERN=re.compile(r"(?<=[lmnr])(?=.)|(?<=i)(?=[^ilmnr])|(?<=[ay])(?=[^ilmnrktfp])|(?<=o)(?=[^eilmnrktfp])")
NORM_GLYPHS=str.maketrans("gjxvb","ydsay")
EXPAND_GLYPHS=str.maketrans({"z":"ch","u":"an"})

# Independent row-by-row readings of the pinned JPEG (rank rows 2–21).
# Values are the printed percentages, exactly as displayed.
CHART_ROWS="""22.021 37.246 37.246 37.246
20.474 14.911 28.525 28.525
14.609 14.576 14.911 15.305
9.588 13.949 5.156 5.156
6.527 5.156 3.349 3.349
5.565 3.349 3.114 3.114
5.531 3.114 2.556 2.556
5.347 2.556 1.978 1.978
4.3 1.978 0.762 0.762
1.804 0.762 0.627 0.627
1.629 0.627 0.394 0.366
1.121 0.394 0.366 0.268
0.729 0.366 0.268 0.264
0.472 0.268 0.264 0.211
0.273 0.264 0.211 0.126
0.012 0.211 0.126 0.055
0.006 0.126 0.055 0.04
0.006 0.055 0.04 0.019
0.003 0.04 0.019 0.017
0.003 0.019 0.017 0.017"""

def h(data):
    return hashlib.sha256(data).hexdigest()

def take(path,sha):
    data=path.read_bytes()
    assert h(data)==sha,path
    return data

def loads(f):
    return json.loads(f.decode())

def verified_package(folder, digest):
    q=take(folder/"SHA256SUMS",digest).decode()
    out={}
    for row in q.splitlines():
        sha,n=row.split(maxsplit=1)
        out[n.strip()]=take(folder/n.strip(),sha)
    return out

def load_local_lock(pkg, name):
    for row in pkg[name].decode().splitlines():
        sha,n=row.split()
        assert h(pkg[n])==sha

def entropy(x):
    return sum(-float(p)*math.log2(float(p)) for p in x if p)

def dist(a,b,sort,minimum=0):
    a=[Fraction(x,sum(a)) for x in a]; b=[Fraction(x,sum(b)) for x in b]
    if sort:
        a.sort(reverse=True); b.sort(reverse=True)
    n=max(minimum,len(a),len(b))
    a += [Fraction(0)]*(n-len(a)); b += [Fraction(0)]*(n-len(b))
    tv=sum(abs(p-q) for p,q in zip(a,b))/2
    js=entropy([(p+q)/2 for p,q in zip(a,b)])-(entropy(a)+entropy(b))/2
    return float(tv),js

def chart(checked_chart, old):
    assert h(checked_chart)==CHART
    labels=["Latin","EVA","n+r","n+r,l+e"]
    raw={l:[Decimal(v) for v in col] for l,col in zip(labels,zip(*(r.split() for r in CHART_ROWS.splitlines())))}
    assert all(len(v)==20 for v in raw.values())
    # Reduce the inequality to absolute change in raw displayed weights.
    # For a column with displayed sum S, total uncertain mass E, its
    # normalized distribution can move at most E/S TV by triangle inequality.
    rounding={
        k:float(sum(Decimal(1).scaleb(y.as_tuple().exponent)/2 for y in v)/sum(v))
        for k,v in raw.items()
    }
    result={"raw_display_sums":{k:float(sum(v)) for k,v in raw.items()},"rounding_radius_if_rounded_to_displayed_places":rounding}
    curves={}
    for k in labels[1:]:
        r=dist([Fraction(v)for v in raw["Latin"]],[Fraction(v)for v in raw[k]],False)
        assert [round(v,9) for v in r]==[old["normalized_rank_distances"][k][l]for l in ["TV","JSD"]]
        curves[k]=[round(v,9)for v in r]
    result["normalized_rank_distance_TV_JSD"]=curves
    for k in labels[2:]:
        min_gap=curves[k][0]-curves["EVA"][0]-2*rounding["Latin"]-rounding["EVA"]-rounding[k]
        assert min_gap>0
        result.setdefault("minimum_TV_worsening_under_display_rounding",{})[k]=min_gap
    assert raw["EVA"][0]-raw["Latin"][0]==Decimal("15.225")
    result["max_minus_max_printed_percentage_points"]=15.225
    return result

def surface(s):
    t=unicodedata.normalize("NFD",s.casefold())
    t="".join(c for c in t if not unicodedata.category(c).startswith("M"))
    return re.findall(r"[a-z]+",t.replace("æ","ae").replace("œ","oe"))

def corpus_snapshot(raws):
    book=defaultdict(lambda:{"sentences":0,"end_hist":Counter(),"suffix":Counter()})
    groups_per_file={}
    for n,b in raws.items():
        chosen=Counter()
        for unit in re.split(r"\n\n+", b.decode()):
            comments={}
            for row in unit.splitlines():
                if row.startswith("# ") and " = " in row:
                    k,v=row[2:].split(" = ",1)
                    comments[k]=v
            if "text" not in comments:
                continue
            if n.startswith("la_udante"):
                label="Dante/"+comments["sent_id"].split("-",1)[0]
            elif n.startswith("la_ittb"):
                if "ittb-scg-" not in comments.get("reference",""):
                    continue
                label="Thomas-Aquinas/SCG"
            elif n.startswith("la_llct"):
                label="Late-Latin-charters"
            elif n.startswith("it_old"):
                label="Dante/Comedy-old-Italian"
            elif n.startswith("fro_altm"):
                label="Norman-legal-old-French"
            else:
                raise ValueError(n)
            V=book[label]
            chosen[label]+=1
            V["sentences"]+=1
            seq=surface(comments["text"])
            V["end_hist"].update(w[-1] for w in seq)
            for w in seq:
                V["suffix"].update(x for x in TAILS if w.endswith(x))
        groups_per_file[n]=dict(chosen)
    for x in book.values():
        x["N"]=sum(x["end_hist"].values())
        assert x["N"]>0
    return book,groups_per_file

def identify_quire(rows):
    result={}
    for ln in rows:
        if m:=HEAD.match(ln):
            p,body=m.groups()
            meta=re.search(r"\$Q=([A-Z])\b",body)
            if meta:
                result[p]=meta.group(1)
    return result

def native_count(blob, keep_commas=False):
    rows=blob.decode("latin1").splitlines()
    pages=identify_quire(rows)
    out={k:(Counter(),Counter())for k in "CMT"}
    for r in rows:
        if not (m:=LINE.fullmatch(r)):
            continue
        p,kind,txt=m.groups()
        q=pages.get(p)
        if q not in out or kind[1:]!="P0":
            continue
        meta,ends=out[q]
        txt=re.sub(r"<[^>]*>","",txt.replace("<->","|").replace("<~>","|"))
        for chunk in re.split("[.|,]" if not keep_commas else "[.|]",txt):
            v=chunk.strip()
            if not v:
                continue
            if LETTERS.fullmatch(v):
                ends[v[-1]]+=1
            else:
                meta["opaque"]+=1
            meta["groups"]+=1
    out["CMT"]=(sum((x[0]for x in out.values()),Counter()),sum((x[1]for x in out.values()),Counter()))
    return out

def extparts(hist,n,model,suf="m",plus_e=False):
    s=(hist["y"],hist["n"]+hist["r"],hist["l"]+(hist["e"]if plus_e else 0))
    t=tuple(Fraction(model["suffix"][x],model["N"]) for x in [suf,"s","e"])
    return sum(max(0,Fraction(x,n)-y) for x,y in zip(s,t))

def pool(c,group):
    d=c.copy()
    for a,b in group:
        d[a]+=d.pop(b,0)
    return d

def r44(book,payloads,old):
    results={}
    ks=[k for k in book if not (k.endswith("Italian") or k.endswith("French"))]
    for ed,bytes_ in payloads.items():
        cases={}
        for case,keep in [("clear_dots",True),("comma_split",False)]:
            inp=native_count(bytes_,keep)
            shape={}
            ranked_results=[]
            compare={}
            ties=0; improvements=0
            for q,(md,ends) in inp.items():
                n=sum(ends.values())
                O=old["native_groups"][ed][case][q]
                assert (n,md["groups"],md["opaque"],dict(ends))==(O["N"],O["groups_before_clear_filter"],O["opaque"],O["end_hist"])
                shape[q]=dict(clear=n,y=ends["y"],opaque=md["opaque"],s_group=ends["n"]+ends["r"],l_group=ends["l"])
                recorded={}
                for k,c in book.items():
                    B=O["comparisons"][k]
                    rr=[dist(list(pool(ends,p).values()),list(c["end_hist"].values()),True,26)
                        for p in [[],[("n","r")],[("n","r"),("l","e")]]]
                    assert [[round(xx,9)for xx in score]for score in rr]==B["rank_only_TV_JSD"],(ed,q,k,rr,B)
                    if q!="CMT":
                        ranked_results.append(rr)
                    if k not in ks:
                        continue
                    vals={}
                    for label,suf,plus in [("last_m_s_e","m",False),("last_m_s_e+pooled_l_e","m",True),
                                           ("last_um_s_e","um",False),("last_um_s_e+pooled_l_e","um",True)]:
                        gap=extparts(ends,n,c,suf,plus)
                        assert round(float(gap),9)==B["anchored"][label]["lower_bound"]
                        if label=="last_m_s_e":
                            alt={}; target=tuple(Fraction(c["suffix"][x],c["N"]) for x in ["m","s","e"])
                            for mw,ew in permutations("ylnr",2):
                                pair="".join(g for g in "ylnr"if g not in (mw,ew))
                                s=(ends[mw],sum(ends[g]for g in pair),ends[ew])
                                alt[f"{mw}:m,{pair}:s,{ew}:e"]=sum(max(0,Fraction(i,n)-z)for i,z in zip(s,target))
                            assert len(alt)==12
                            assert {k_:round(float(v),9)for k_,v in alt.items()}==B["anchored"][label]["same_four_pool_assignments"]
                            if q!="CMT":
                                orig=alt.pop("y:m,nr:s,l:e")
                                ties+=int(orig in alt.values())
                                improvements+=int(min(alt.values())<orig)
                        vals[label]=float(gap)
                    if q!="CMT":
                        recorded[k]=vals
                if recorded:
                    compare[q]=recorded
            d={k:[v["last_m_s_e"]for x in compare.values()for v in x.values()] for k in ["m/s/e"]}
            n=len(ranked_results)
            assert n==24
            cases[case]=dict(group_counts=shape,minimum_m_s_e=min(d["m/s/e"]),maximum_m_s_e=max(d["m/s/e"]),
                       native_rank_comparisons=n,
                       tv_nr_worse_than_unpooled=sum(d[1][0]>d[0][0] for d in ranked_results),
                       tv_nrl_e_worse_than_unpooled=sum(d[2][0]>d[0][0] for d in ranked_results),
                       tv_nrl_e_better_than_nr_alone=sum(d[2][0]<d[1][0] for d in ranked_results),
                       js_nr_worse_than_unpooled=sum(d[1][1]>d[0][1] for d in ranked_results),
                       js_nrl_e_worse_than_unpooled=sum(d[2][1]>d[0][1] for d in ranked_results),
                       alternate_same_symbols_equal=ties,alternate_same_symbols_lower=improvements,
                       Aquinas_example_Q13=compare["M"]["Thomas-Aquinas/SCG"])
        results[ed]=cases
    return results

@cache
def independent_blocks(w):
    v=tuple(BLOCK_PATTERN.split(w))
    assert all(v) and "".join(v)==w and v[-1][-1]==w[-1]
    return v

def m2prep(body):
    body=re.sub(r"<[~-]>",".",body)
    clean=re.sub(r"<[^>]*>","",body)
    v=ALTS.sub(r"\1",clean).casefold().translate(str.maketrans("","","{}',"))
    return (clean.count(","),tuple(x if LETTERS.fullmatch(x) else None for x in v.strip().split(".") if x))

def r45(blob,old,book):
    seq=blob.decode("latin1").splitlines()
    page=identify_quire(seq)
    N=defaultdict(Counter); Q=defaultdict(lambda:defaultdict(Counter))
    words=Counter(); chunks=Counter(); invalid=0; sizes=Counter(); comma_count=0
    for r in seq:
        m=ANYLINE.fullmatch(r)
        if not m:
            continue
        pg,loc,separator,role,body=m.groups()
        q0=page.get(pg)
        in_scope=q0 in PAGES and role=="P0"
        q=PAGES.get(q0,0)
        commas,terms=m2prep(body)
        comma_count+=commas
        for w in terms:
            if w is None:
                invalid+=1
                if in_scope:
                    N[q]["unknown"]+=1
                continue
            wnorm=w.translate(NORM_GLYPHS).translate(EXPAND_GLYPHS)
            blocks=independent_blocks(wnorm)
            sizes[len(blocks)]+=1
            words[wnorm]+=1
            chunks.update(blocks)
            if not in_scope:
                continue
            N[q]["groups"]+=1
            N[q]["blocks"]+=len(blocks)
            Q[q]["group_before_norm"][w[-1]]+=1
            Q[q]["group_end"][wnorm[-1]]+=1
            Q[q]["all_block_ends"].update(v[-1] for v in blocks)
            Q[q]["block_end_from_outside"][blocks[-1][-1]]+=1
    whole=dict(old_apparent_words=sum(words.values()),blocks=sum(chunks.values()),types_before=len(words),
            types_after=len(chunks),unknown=invalid,size_distribution={str(k):v for k,v in sizes.items()})
    assert whole==old["whole_RF_verification"]
    types_by_n=Counter(len(independent_blocks(k))for k in words)
    assert types_by_n=={1:3280,2:4109,3:1007,4:106,5:8}
    # Independently compare all the published illustrative splits, not just totals.
    examples=[
        "daiin","ol","chedy","l:chedy","chol:dy","dair:ol","fa:chy:s","ol:keeo:dy",
        "otair:or:ol:dy","sar:al:o:al:y"]
    assert all(":".join(independent_blocks(t.replace(":","")))==t for t in examples)
    b={}
    mmax=max(Fraction(x["suffix"]["m"],x["N"])for k,x in book.items()if not(k.endswith("Italian")or k.endswith("French")))
    for q,fields in Q.items():
        tally=N[q]
        assert fields["group_end"]==fields["block_end_from_outside"]
        assert all(fields["all_block_ends"][k]>=v for k,v in fields["block_end_from_outside"].items())
        assert (tally["groups"],tally["blocks"],tally["unknown"])==tuple(old["quires"][str(q)][f]for f in ["groups","blocks","uncertain"])
        b[q]={}
        for field,C in fields.items():
            B=old["quires"][str(q)]["modes"][field]
            n=tally["groups"] if field.startswith("group_") else tally["blocks"]
            assert n==B["N"]and dict(C)==B["counts"]
            if field!="block_end_from_outside":
                assert sum(C.values())==n
            else:
                assert sum(C.values())==tally["groups"] < n
            for fmt,suf in [("m/s/e","m"),("um/s/e","um")]:
                cells={}
                for k,x in book.items():
                    if k.endswith("Italian") or k.endswith("French"):
                        continue
                    val=extparts(C,n,x,suf)
                    assert [val.numerator,val.denominator]==B[fmt]["figures"][k]["exact"]
                    cells[k]=val
                label=min(cells,key=cells.get)
                b[q].setdefault(field,{})[fmt]=dict(best_comparand=label,minimum=float(cells[label]))
            b[q][field]["y_count"]=C["y"]
            b[q][field]["y_share"]=float(Fraction(C["y"],n))
            b[q][field]["denominator"]=n
        needed=math.ceil(Fraction(fields["block_end_from_outside"]["y"],1)/mmax)
        b[q]["extra_dilution_sensitivity_arbitrary_added_splits_only"]=dict(
            min_total_units_for_y_alone=needed, abs_more_than_m2=needed-tally["blocks"],
            group_fusion_tested=False)
        b[q]["normalization_added_old_outer_y"]=fields["group_end"]["y"]-fields["group_before_norm"]["y"]
    return dict(official_aggregate=whole,official_type_histogram_also_confirmed=types_by_n,official_example_splits_confirmed=len(examples),
                comma_marks_removed_in_common_rf_baseline=comma_count, additional_definite_space_fusion_tested=False, rows=b)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("latin",type=Path)
    p.add_argument("vernacular_and_chart",type=Path)
    a=p.parse_args()
    M={k:verified_package(a.project/k,sha)for k,sha in LOCKS.items()}
    O,ORM=M["round44-lockerby"],M["round45-lockerby-m2"]
    for pkg,lks in [(O,["PLAN.sha256","INPUT.sha256"]),(ORM,["PLAN.sha256"])]:
        for k in lks:
            load_local_lock(pkg,k)
    locs=loads(O["input-lock.json"])
    Z={k:take(a.project/k,v)for k,v in locs["native"].items()}
    E={k:take(base/k,v)for base,name in [(a.latin,"latin"),(a.vernacular_and_chart,"vernacular")]
       for k,v in locs[name].items()}
    image=take(a.vernacular_and_chart/"locker-chart4-data.jpg",CHART)
    rf=take(a.project/"calendar/RF1b-er.txt",RF)
    take(a.project/"cipher/m2.py",OLD_M2); take(a.project/"cipher/cipher.py",OLD_READER)
    old=loads(O["results.json"])
    book,inventory=corpus_snapshot(E)
    assert set(book)==set(old["comparands"])
    for k,c in book.items():
        b=old["comparands"][k]
        assert all(c[x]==b[x] for x in ["N","sentences","end_hist"])
        for t in TAILS:
            assert c["suffix"][t]==b["suffix"][t]
        assert b["synthetic_zero_and_10_relabel_control"]==[c["N"],c["suffix"]["m"],c["suffix"]["s"],c["suffix"]["e"]]
        for forced_extra in [0,10]:
            synth=Counter(y=c["suffix"]["m"]+forced_extra,l=c["suffix"]["e"],n=c["suffix"]["s"]//2,
                           r=c["suffix"]["s"]-(c["suffix"]["s"]//2))
            assert extparts(synth,c["N"],c)==Fraction(forced_extra,c["N"])
    result=dict(payloads={k:len(m)for k,m in M.items()},quoted_source_picture_rechecked=chart(image,loads(O["chart-results.json"])),
                corpus_inventory_sentences=inventory, corpus_summary={k:{i:c[i] for i in ["N","sentences","suffix"]}for k,c in book.items()},
                new_corpus_rank_and_fixed_capacity_checks=r44(book,{"ZL":Z["ZL3b-n.txt"],"IT":Z["structure/IT2a-n.txt"]},old),
                same_boundary_sensitivity_M2=r45(rf,loads(ORM["results.json"]),book),
                earlier_before_rounding_run_not_claimed_reproduced=True)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
