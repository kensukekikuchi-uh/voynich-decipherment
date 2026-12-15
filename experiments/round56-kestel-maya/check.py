#!/usr/bin/env python3
"""Validate Kestel's printed vocabulary locations/fixed sound-value envelope.
No inferred plaintext or files fetched. Python >=3.9 stdlib.
"""
from collections import Counter
from pathlib import Path
import argparse, hashlib, itertools, json, math, re

INPUTS={
 "ZL3b":("voynich-decipherment/ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
 "IT2a":("voynich-decipherment/calendar/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
 "RF1b":("voynich-decipherment/calendar/RF1b-e.txt","e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782"),
}
CARDS=("asar","osar","sar","soeor","soear")
ANCHORS=CARDS+("dairol","dairal","shdar")
CONTROL=("ritis","ratis","fitis")
UNUSED=("f67v1","f67v2","f68r1","f68r3")
NEARBY=("f67r1","f67r2","f57v","f68r2")
LOC=re.compile(r"^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.([A-Za-z][A-Za-z0-9]+)>\s+(.*)$")
KM7={"a":"a","s":"n","r":"l","o":"o","e":"h","d":"m","i":"i","l":"b"}
KM8={**KM7,"k":"k","t":"k'","f":"ch","p":"ch'","ch":"tz","sh":"tz'",
     "ckh":"k","cth":"k'","cfh":"ch","cph":"ch'"}
GPAT=re.compile(r"c[kftp]h|sh|ch|[a-z]")
CHECK_LABELS={"f57v":(1,2,4,6,7,8,9),"f67r1":(2,4,11,12,13,14,15,16,17,18,19),
              "f67r2":tuple(range(64,72)),"f68r2":(7,8,9,10,11,12,13,14)}

def alternatives(word):
    if "[" not in word:return (word,)
    text=re.split(r"\[([^\[\]]*)\]",word)
    choices=[s.split(":") if i%2==1 else [s] for i,s in enumerate(text)]
    return tuple(sorted({"".join(k) for k in itertools.product(*choices)}))

def parse(s, mode):
    for line in s.splitlines():
        m=LOC.match(line)
        if not m:continue
        leaf, pos, code, raw=m.groups()
        a=re.sub(r"<-[^<>]*>",".",raw)
        a=re.sub("<[^<>]*>","",a)
        a=re.sub(r"[!{}\s]","",a)
        a=re.sub(r"\[[^\[\]]*\]",lambda m:m[0].replace(".","·").replace(",","‚"),a)
        if mode=="split":a=a.replace(",",".")
        if mode=="join":a=a.replace(",","")
        words=[w for w in a.split(".") if w]
        yield (leaf,int(pos),code,raw,words)

def shape(s):
    d={}
    return ''.join(str(d.setdefault(c,len(d)+1)) for c in s)

def letter_rule(s, table):
    clusters=GPAT.findall(s)
    return "".join(table.get(c,"<"+c+">") for c in clusters)

def census(content):
    out={"modes":{}}
    for mode in ("retain","split","join"):
        r=list(parse(content,mode))
        forcode=lambda c: c.startswith(("L","C","R"))
        xs=[(f,i,c,j,w) for f,i,c,raw,ws in r for j,w in enumerate(ws,1)]
        out["modes"][mode]={
            "all_loci_types":dict(sorted(Counter(c for _,_,c,_,_ in r).items())),
            "panels":{},
            "whole_manuscript_posthoc":{
                "real_literal":{t:sum(w==t for *_,w in xs) for t in ANCHORS+CONTROL},
                "orthographic_variation_only_extra":{t:sum(w!=t and t in alternatives(w) for *_,w in xs) for t in ANCHORS+CONTROL},
                "controls_locations":{t:[x[:4] for x in xs if x[-1]==t] for t in CONTROL}
            },
        }
        for f in NEARBY+UNUSED:
            groups=[(lf,i,c,j,w) for lf,i,c,j,w in xs if lf==f]
            selected=[(lf,i,c,j,w) for lf,i,c,j,w in groups if forcode(c)]
            out["modes"][mode]["panels"][f]={
                "all_slot_count":len(groups),
                "LCR_slot_count":len(selected),
                "LCR_exact":{t:[x[1:4] for x in selected if x[-1]==t] for t in ANCHORS+CONTROL},
                "LCR_bracket_only_extra":{t:[x[1:] for x in selected if x[-1]!=t and t in alternatives(x[-1])] for t in ANCHORS+CONTROL},
                "4_ascii_types_LCR_slots":sum(re.fullmatch(r"[a-z]{4}",w)!=None for *_,w in selected),
                "4_ascii_1213_LCR_slots":[x[1:] for x in selected if re.fullmatch(r"[a-z]{4}",x[-1]) and shape(x[-1])=="1213"],
           }
        if mode=="retain":
            out["primary_folio_selections"] = {f:{
                    str(i): [c,raw,ws] for f0,i,c,raw,ws in r if f0==f and i in vals
                } for f,vals in CHECK_LABELS.items()}
    return out

def separation(origin,a,b):
    va=tuple(i-j for i,j in zip(a,origin))
    vb=tuple(i-j for i,j in zip(b,origin))
    return math.degrees(math.acos(sum(i*j for i,j in zip(va,vb))/(math.hypot(*va)*math.hypot(*vb))))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--workspace",type=Path,default=Path(__file__).resolve().parents[2])
    a=ap.parse_args()
    out={"transcriptions":{}, "fixed_sound_letter_only":
         {w:{"VII":letter_rule(w,KM7),"VII+VIII":letter_rule(w,KM8)} for w in ANCHORS+CONTROL},
         "name_patterns":[(s,shape(s)) for s in ("asar","osar","sar","anal","nal","xaman","soeor","nohol")],
         "image_posthoc_manual_centers":{"f67r2": {"origin":(3690,1470),"osar_label":(3568,1730),
             "soeor_label":(3529,1263),"degrees_sep":separation((3690,1470),(3568,1730),(3529,1263))}},
    }
    for key,(p,h) in INPUTS.items():
        b=(a.workspace/p).read_bytes()
        if hashlib.sha256(b).hexdigest()!=h:
            raise ValueError(key+" input hash mismatch")
        out["transcriptions"][key]=census(b.decode())
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
