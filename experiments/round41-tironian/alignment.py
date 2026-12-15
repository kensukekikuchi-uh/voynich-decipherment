#!/usr/bin/env python3
"""Finite fit test for a published 36-word rendering, not an automatic reader.
Input source bytes are hashes in sources.json. Output contains word positions only.
"""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent

def checked(base,name,records):
    p=base/name
    data=p.read_bytes()
    if hashlib.sha256(data).hexdigest()!=records[name]["sha256"]:
        raise ValueError(f"Input changed: {p}")
    return data

def extract_words(html):
    m = re.search(r"Vertical Marginalia:\s*Latin\s*(Cum hoc et curae,[\s\S]*?\bHoc\s+Talis\s+talis\s+sunt\.)\s*English",html)
    if not m: raise ValueError("Published passage cannot be located exactly")
    raw = tuple(re.findall("[A-Za-z]+",m[1]))
    out = tuple(v if v=="Talis" else v.lower() for v in raw)
    assert len(raw)==36 and [i+1 for i,v in enumerate(out) if v=="Talis"]==[10,25,34]
    assert out[8]=="liber" and out[34]=="talis"
    return out

def extract_groups(t):
    p = re.compile(r"^<f66r\.(\d+),([@+]L0)>\s*(.+)$")
    loc={}
    for s in t.splitlines():
        if m:=p.fullmatch(s):
            i=int(m[1]); assert i not in loc
            raw=re.sub(r"<![^>]*>","",m[3]).strip()
            val=raw if re.fullmatch(r"(?:[a-z]+|@\d+;)",raw) else None
            loc[i]=(m[2],val)
    assert set(loc)==set(range(1,50))
    assert [i for i in sorted(loc) if loc[i][0]=="@L0"]==[1,16]
    return tuple(loc[i][1] for i in range(1,50))

def ordered_inputs(raw):
    # An uncertain group does not share an enforced reading with any other uncertain group.
    a,b=(tuple((x or f"?{j}",j) for j,x in enumerate(part,1+offset)) for part,offset in [(raw[:15],0),(raw[15:],15)])
    single={"outside_topdown":a,"outside_bottomup":a[::-1],"inside_topdown":b,"inside_bottomup":b[::-1]}
    combined={}
    for dx,dy in itertools.product((1,-1),repeat=2):
        combined[f"outside{dx:+d}_inside{dy:+d}"]=a[::dx]+b[::dy]
        combined[f"inside{dy:+d}_outside{dx:+d}"]=b[::dy]+a[::dx]
    return single,combined

def feasible(mark_list, words, lmax, empty_cap):
    """Each exact input glyph/group has a fixed output, consecutive rows exhaust input/output."""
    marks=tuple(mark_list)
    n,m=len(marks),len(words)
    saved={}
    states=0
    impossible_len = m>n*lmax or m<n-empty_cap
    if impossible_len: return None,0,True
    remain=[collections.Counter(marks[i:]) for i in range(n+1)]
    def visit(i,j,used):
        nonlocal states
        states+=1
        if i==n:
            return tuple(saved[x] for x in marks) if j==m else None
        t=remain[i]
        known=mink=0
        not_fixed=0
        forced_empty=0
        for x,ct in t.items():
            if x in saved:
                k=len(saved[x]);known+=k*ct
                if not k:forced_empty+=ct
            else:
                not_fixed+=ct
        if used+forced_empty>empty_cap: return None
        min_unknown = max(0,not_fixed-(empty_cap-used-forced_empty))
        if not known+min_unknown<=m-j<=known+lmax*not_fixed: return None
        u=marks[i]
        if u in saved:
            seq=saved[u]
            if words[j:j+len(seq)]!=seq: return None
            return visit(i+1,j+len(seq),used+(not seq))
        for k in (1,2,3,0):
            if k>lmax or not k and used+remain[i][u]>empty_cap or m-j<k:continue
            saved[u]=words[j:j+k]
            ans=visit(i+1,j+k,used+(not k))
            saved.pop(u)
            if ans is not None:return ans
        return None
    witness=visit(0,0,0)
    if witness is not None:
        assert tuple(itertools.chain.from_iterable(witness))==words
        assert sum(s==() for s in witness)<=empty_cap
        assert len(set(zip(marks,witness)))==len(set(marks))
    return witness,states,False

def check_solver(words):
    # Re-test the finite search against independent exhaustive boundary enumeration.
    ntests=0
    for n in range(1,5):
        for marks in itertools.product("ab",repeat=n):
            for m in range(0,6):
                for txt in itertools.product("xy",repeat=m):
                    for cap in (0,1,2):
                        want=False
                        for lens in itertools.product((0,1,2,3),repeat=n):
                            if sum(lens)!=m or lens.count(0)>cap:continue
                            q=tuple(itertools.accumulate((0,)+lens))
                            if len(set(zip(marks,tuple(txt[q[j]:q[j+1]] for j in range(n)))))==len(set(marks)):
                                want=True;break
                        have=feasible(marks,txt,3,cap)[0] is not None
                        assert want==have
                        ntests+=1
    # The author's output is arbitrary here; this is structural power, not an
    # historical known decoded standard.
    lens=(2,2)+(1,)*32
    q=tuple(itertools.accumulate((0,)+lens))
    seen={}; synthetic=[]
    for j in range(len(lens)):
        s=words[q[j]:q[j+1]]
        synthetic.append(seen.setdefault(s,str(len(seen)+1)))
    fits,_,_=feasible(tuple(synthetic),words,3,0)
    # All five visible signs alike cannot produce different first two words.
    impossible=feasible(("A","A","A","A","A"),("l","t","t","l","t"),3,0)[0] is None
    assert fits and impossible
    return {"exhaustive_small_tests":ntests,"synthetic_positive_34_positions_pass":True,
            "synthetic_repeat_contradiction_rejected":True,"synthetic_known_distinct_cipher_groups":len(seen)}

def independent_595(marks,words):
    # List every positive composition of 36 into 34 short pieces without using
    # the search machine. Two extras: one length-3, or two length-2 pieces.
    assert len(marks)==34 and len(words)==36
    candidates = [(i,i) for i in range(34)]+list(itertools.combinations(range(34),2))
    fits=0
    for a,b in candidates:
        ln=[1]*34
        ln[a]+=1; ln[b]+=1
        q=tuple(itertools.accumulate((0,)+tuple(ln)))
        out=[words[q[j]:q[j+1]] for j in range(34)]
        fits+=int(len(set(zip(marks,out)))==len(set(marks)))
    return {"compositions":len(candidates),"fits":fits}

def score(inputs,words):
    pos_first={v:words.index(v)+1 for v in words}
    rows=[]
    for name,marks in inputs.items():
        for cap,empty_cap in ((1,0),(3,0),(3,2)):
            wit,states,length=feasible([x for x,j in marks],words,cap,empty_cap)
            report={"input_positions":len(marks),"distinct_groups_including_local_unknowns":len(set(x for x,j in marks)),
                    "mode":f"{int(not empty_cap)}..{cap}; empties<={empty_cap}","direction":name,
                    "scoreable_without_length_failure":not length,"visited_states":states,"fit":wit is not None}
            if wit is not None:
                q=tuple(itertools.accumulate((0,)+tuple(map(len,wit))))
                report["pieces_first_occurrence_ids"]=[(i,[pos_first[t] for t in s]) for (_,i),s in zip(marks,wit)]
                report["title_word_group_positions"]=[marks[next(i for i in range(len(marks)) if q[i]<p<=q[i+1])][1] for p in (9,10)]
            rows.append(report)
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("cache",type=Path)
    opts=p.parse_args()
    q=json.loads((ROOT/"sources.json").read_text())["inputs"]
    for filename in q:
        checked(opts.cache,filename,q)
    words=extract_words(checked(opts.cache,"author-feb.html",q).decode("utf8"))
    z=extract_groups(checked(opts.cache,"ZL3b-n.txt",q).decode("latin1"))
    i=extract_groups(checked(opts.cache,"IT2a-n.txt",q).decode("latin1"))
    zs=tuple(a if a==b else None for a,b in zip(z,i))
    first=[words.index(w)+1 for w in words]
    results={"VMS_column_size":[15,34],"published_word_count":len(words),"equal_word_class_code":first,
             "compatibility_closure":"1 form to 0..3 words, within stated null cap, exact observed order",
             "Talis_special_positions_1based":[10,25,34],"talis_ordinary_position_1based":35,
             "controls":check_solver(words),
             "disagreeing_or_uncertain_loci":[j for j,k in enumerate(zs,1) if k is None],"readings":{}}
    for label,raw in (("ZL3b",z),("IT2a",i),("same_reading_only",zs)):
        single,weak=ordered_inputs(raw)
        M=score(single,words)
        W=score(weak,words)
        v={d:independent_595(tuple(x for x,j in single[d]),words)
           for d in ("inside_topdown","inside_bottomup")}
        assert all(row["fits"]==0 for row in v.values())
        results["readings"][label]={"independent_no_null_compositions":v,"physical_columns":M,"combined_columns_weak_control":W,
            "positive_physical_rows":sum(v["fit"] for v in M),
            "positive_combined_rows":sum(v["fit"] for v in W)}
    print(json.dumps(results,ensure_ascii=False,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
