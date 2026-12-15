#!/usr/bin/env python3
"""Independent full multiset automaton for the four conditional experiments."""
import csv
import gzip
import hashlib
import json
import math
import statistics
import random
import sys
from pathlib import Path
from functools import lru_cache
from collections import Counter
from fractions import Fraction
from zipfile import ZipFile

P=Path(__file__).resolve().parent
MANIFEST="c2118b0b226a9cc9d9abefd6b3a4b22e0ef523bfd389dbcc7cfdf9727b2b894c"
F0=tuple(range(1,52,2))
ROWS=[2,10,17]
PROBE=("o","r","y","e","@140;")
POOL=("O","R","Y","E","L","_")
STR="ORYEL"

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verse(raw, face, desired=None):
    slots={}
    for l in raw.splitlines():
        marker, sep, body=l.partition(">")
        if not (sep and marker.startswith("<"+face+".") and marker.endswith("L0")):
            continue
        row=marker.split(".",1)[1].split(",",1)[0]
        if not row.isdigit() or (desired is not None and int(row) not in desired):
            continue
        i=int(row)
        assert i not in slots
        body=body.strip()
        if body.startswith("<!"):
            body=body.partition(">")[2]
        slots[i]=body
    return slots

def corpus(cache,archive):
    out={}
    with ZipFile(cache/"m43repo.zip") as z:
        for ed in ("ZL3b-n","IT2a-n","RF1b-e"):
            names=[n for n in z.namelist() if n.endswith("/data/corpus/"+ed+".txt")]
            assert len(names)==1
            txt=z.read(names[0]).decode("latin-1")
            f=verse(txt,"f49v")
            h=verse(txt,"f69r",set(range(44,50)))
            assert tuple(f)==F0 and tuple(h)==tuple(range(44,50))
            out[ed]=list(f.values()),list(h.values())[1:]+list(h.values())[:1]
    raw=gzip.decompress(archive.read_bytes()).decode("latin-1")
    old={}
    for witness in "HUV":
        v=[]
        for j in range(1,7):
            tag=f"<f69r.W.{j};{witness}>"
            r=[line[len(tag):].strip() for line in raw.splitlines() if line.startswith(tag)]
            assert len(r)==1
            s=r[0]
            if "{" in s:
                before,sep,after=s.partition("{")
                s=before+after.partition("}")[2]
            v.append(s.replace("!","").replace("-","").strip())
        old[witness]=v
    return out,old

def compact(s, wildcard):
    wanted={"o":"O","r":"R","@192;":"R","y":"Y","e":"E","@140;":"L"}
    if wildcard:
        wanted.pop("r"); wanted.pop("@192;")
    return [wanted.get(x,"_") for x in s]

def automaton(source,pattern,fixed,alphabet):
    # Fixed numbered boxes are inserted at their *actual* positions. No approximate
    # reduction to counting disjoint boxes: this automaton walks all retained slots.
    pos=set(fixed)
    start=tuple(sum(x==c and i not in pos for i,x in enumerate(source)) for c in alphabet)
    assert sum(start)+len(pos)==len(source)
    def advance(buf,c):
        idx={j+1 for j in (0,*buf) if pattern[j] in (c,"?")}
        k=(len(pattern) in idx)
        idx.discard(len(pattern))
        return tuple(sorted(idx)), int(k)
    @lru_cache(None)
    def step(j,left,buf):
        if j==len(source):
            assert sum(left)==0
            return (1,)
        ways=Counter()
        if j in pos:
            choices=[(source[j],left)]
        else:
            choices=[(alphabet[i],left[:i]+(left[i]-1,)+left[i+1:]) for i in range(len(left)) if left[i]]
        for c,left2 in choices:
            st,k=advance(buf,c)
            for n,count in enumerate(step(j+1,left2,st)):
                ways[n+k]+=count
        return tuple(ways[i] for i in range(max(ways)+1))
    h=step(0,start,())
    denom=sum(h)
    assert denom==math.factorial(sum(start))//math.prod(math.factorial(i) for i in start)
    p=[Fraction(n,denom) for n in h]
    m=sum(i*u for i,u in enumerate(p))
    sd=math.sqrt(float(sum((i-m)**2*u for i,u in enumerate(p))))
    return {"ordered_category_sequences":denom,"bucket_all_full_sequences":list(h),
        "probabilities_all_including_fixed_anchor_if_any":list(map(str,p)),
        "p_hit_3":str(p[3] if len(p)>3 else Fraction(0)),
        "mean":float(m),"population_sd":sd,"z_for_3":(3-float(m))/sd}

def virtual_transfer(shapes):
    candidate=(8,9,2,3,6,9)
    values=[]
    for sign in (1,-1):
        for start in range(6):
            row=[shapes[(start+sign*i)%6] for i in range(6)]
            values.append((row[candidate.index(2)] in ("r","@192;"),row[candidate.index(3)]=="y",row[1]==row[-1]))
    return {"position_groups":shapes,"offset_orientation_tests":len(values),
            "both_2_3_exact_binding_pass":sum(a and b for a,b,_ in values),
            "repeated_9_one_group_pass":sum(c for _,_,c in values),
            "all_pass":sum(a and b and c for a,b,c in values)}

def main(orig, cache, archive, f49, f69):
    assert digest(orig/"SHA256SUMS")==MANIFEST
    for row in (orig/"SHA256SUMS").read_text().splitlines():
        h,f=row.split("  ")
        assert digest(orig/f)==h
    pins={"m47fix.md":"a697b80b6a0ab823764866e9f5f3630f20f41c2a3c143526ce0cd6fd84b811b8",
      "m47fixintro.md":"3fede269e4665b64042e5a50b2c4bb545dab8b1c8ec469817611254862204d21",
      "m47fixzl.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
      "m47p170.json":"6864273e8f3837e5dbf91619c4780efcc30b83e9f0a49bbf276e55d2d4587de5",
      "m47p182.json":"86bfb18f733e258f88516e942d55b3930f20c3043f14f6cb3975823b392ffa06",
      "m47p170.py":"86fb9a3c7ae173d4883df973431ab79f73fb73e03c95582213c112658a7685be",
      "m47p182.py":"2984e27c3ec3b7dcda9ce9b95d37661cb5a72bb5b072b2694124f6aa8edbd2db",
      "m43repo.zip":"19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870",
      "m47crop49.jpg":"a0ac66e061b2a7fa93619c72d7d4c463b8e5112b8816b586e4875034955e06cb",
      "m47crop69.jpg":"e300a49e14abfda5b90b3c1aae9f454a3eed234cf67ac370c1788de72fb21769",
    }
    for k,v in pins.items():
        assert digest(cache/k)==v
    assert digest(archive)=="d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da"
    assert digest(f49)=="3c03e0e8b3d3e75f93ba7a7619a029b7ffbe33d7243f32222ad59ac7555dfd96"
    assert digest(f69)=="b830e74480830c0d5e8f7b56025473e051743f9ec50685b6fe316ecd493f0f01"
    out,old=corpus(cache,archive)
    h=json.loads((cache/"m47p170.json").read_text())["f49v_pentad_analysis"]
    assert out["ZL3b-n"][0]==h["raw_sequence"]
    assert "8, 9, 2, 3, 6, 9" in (cache/"m47p182.py").read_text()
    counts={}
    transfer={}
    for ed,(f,v) in out.items():
        counts[ed]={"literal_starts":[i+1 for i in range(22) if tuple(f[i:i+5])==PROBE],
            "three_rows":[f[i-1:i+4] for i in ROWS],
            "without_counting_unknown_as_disagreement":[
               [sum(x==y for x,y in zip(PROBE, f[i-1:i+4])),
                sum(y=="?" for y in f[i-1:i+4]),
                sum(x!=y and y!="?" for x,y in zip(PROBE, f[i-1:i+4]))] for i in ROWS]}
        transfer[ed]=virtual_transfer(v)
    for ed,v in old.items():
        transfer["1998_"+ed]=virtual_transfer(v)
    assert all(v["all_pass"]==v["both_2_3_exact_binding_pass"]==v["repeated_9_one_group_pass"]==0
               for v in transfer.values())

    s=compact(out["ZL3b-n"][0],False)
    assert all("".join(compact(f,False)).count(STR)==3 for ed,(f,_) in out.items() if ed!="IT2a-n")
    rng=random.Random(170)
    draws=[]
    z=s.copy()
    for _ in range(10000):
        rng.shuffle(z)
        draws.append("".join(z).count(STR))
    avg=statistics.mean(draws)
    st=statistics.pstdev(draws)
    sim={"bucket":dict(sorted(Counter(draws).items())),"mean":avg,"population_sd":st,"z_for_3":(3-avg)/st}
    assert sim["bucket"]=={0:9986,1:14} and round(sim["z_for_3"],2)==h["pentad_z_score"]
    cases={"all_26_shuffled":automaton(s,STR,(),POOL),
        "fixed_first_six_shuffled_remainder":automaton(s,STR,range(6),POOL),
        "fixed_numbered_slots_2_to_6":automaton(s,STR,range(1,6),POOL),
        "fixed_2_to_6_and_wildcard_r":automaton(compact(out["ZL3b-n"][0],True),
                            "O?YEL",range(1,6),tuple(c for c in POOL if c!="R"))}
    assert [a["p_hit_3"] for a in cases.values()]==[
        "1/89237148000","1/17635800","11/370351800","11/4748100"]
    assert cases["fixed_2_to_6_and_wildcard_r"]["bucket_all_full_sequences"][3]==56628
    print(json.dumps({"frozen_experiment_manifest_sha":MANIFEST,
       "data_sha_verified":len(pins)+3,"three_transliterations":counts,
       "published_monte_carlo_reproduced":sim,
       "exact_multiset_automaton":cases,
       "counterfactual_not_independent_value_bindings":transfer},
       ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__":
    main(*map(Path,sys.argv[1:6]))
