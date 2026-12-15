#!/usr/bin/env python3
"""Independent grouped type-and-normalized-row recount of published Test 3.
Read public archive as data. No publisher JavaScript is executed.
Usage: python3 recount.py --archives /path/to/frozen-zips
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import argparse
import hashlib
import json
import re
import zipfile

LOCK = {
 "bc906cd9b2206081f3d41276ae46d768f7f57094":"5202c35fce7b884d5cd797e453cb188ad9b6b9e8a591964f4b54f4c652c21e84",
 "10240e8ef6baa99191c0b8ac245965e24f2a74da":"719811b130196b1a6f243e4959c266c3254a9d61ea63d5a87f8fda2c346013d3",
 "39744a7543caa56be4ef44f70fdfff8793b826f9":"b9d3da14bf43603f3f8444ca56fc3ece216a3261114b93708dfd74e801b98c3a",
 "45f4b32a28a8e5349e97b4b23f8aa8e4bdc08ec2":"4792e5fff70d3b52b87f374883edc35ea60fa7f4282a8e4bd17b8446e7eb291d",
 "71f2f3c91e9113d285ab21e024f1dd70c1f43c44":"f5594cb3bd2d92be874daa70fad2a03c66743cacb23e4f6ed41c5779ef6a7729",
}
DOCS = ["shimmush_list1","sefer_almansur","bos_hajek_oxford","arabic_romance_vatican"]
ROW = re.compile(r"^<(f\d+[rv](?:\d)?\.\d+),[^<>]+>\s+(.+)")
SEP_PAT = re.compile(r"[<>%$?*!{}\[\]()]")
EVA_CHUNKS = re.compile(r"c[kpft]h|sh|ch|ii|ee|.")
SKELETON = re.compile("[AEIOU]")
HEBREW_SKELETON = re.compile(r"[AEIOU\"'#. \u0306Ŝ\s]")
DROP = {"cth","cph","cfh","ckh"}
P_SUB = {"ch":"KH","ii":"I","ee":"I"}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def data(z, sha_commit, n):
    return z.read(f"voynich-decoded-{sha_commit}/{n}")

def corpus(raw):
    occ = {}
    for ln in raw.splitlines():
        x=ROW.match(ln)
        if not x:
            continue
        locus,content=x.groups()
        content=re.sub(r"<[^>]*>|\{[^}]*\}","",content.replace("<->","."))
        for qi,w in enumerate((s for s in content.strip().split(".") if s.strip()),1):
            w=SEP_PAT.sub("",w).strip()
            if len(w)>=2:
                occ.setdefault(w,[]).append([locus,qi])
    return occ

def chunks(w):
    return EVA_CHUNKS.findall(re.sub(r"[.<>%$\s]","",w))

def vowel_strip(w):
    return SKELETON.sub("",w)

def raw_zl(h):
    return HEBREW_SKELETON.sub("",h.upper())

def fields(w):
    t=chunks(w)
    p="".join(P_SUB.get(a,a.upper()) for a in t)
    return p, vowel_strip(p), "".join(a for a in t if a not in DROP)

@lru_cache(maxsize=1000000)
def e1(a,b):
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b))==1
    if len(a)<len(b):
        a,b=b,a
    if len(a)!=len(b)+1:
        return False
    q=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(b))
    return a[q+1:]==b[q:]

def field_rows(entries, change=None):
    visited=set(); eligible=[]; rr=Counter()
    for d in DOCS:
        for j,e in enumerate(entries[d],1):
            rr["raw"]+=1
            s=e.get("hebrew","")
            if change and (d,j) in change:
                s=change[d,j]
            if not s or len(s)<3:
                continue
            rr["kept_nonempty_len3"]+=1
            a=re.sub(r"[^A-Z]","",s.upper())
            if len(a)<3:
                continue
            rr["kept_ascii_len3"]+=1
            if a in visited:
                continue
            visited.add(a)
            rr["kept_unique_ASCII"]+=1
            key=raw_zl(s)
            if len(key)<2:
                continue
            rr["kept_skeleton_len2"]+=1
            eligible.append((d,j,a,key))
    return eligible, dict(rr)

def evaluate(gg, rr):
    exact_n=Counter()
    eligible=Counter()
    result_keys={}
    for source, j, external_ASCII, external in rr:
        for (p,s), n in gg.items():
            eligible["full_lexical"]+=n
            if p==external_ASCII:
                tier="phonetic"
            elif len(s)>=3 and s==external:
                tier="exact"
            elif min(len(s),len(external))>=4 and abs(len(s)-len(external))<=1:
                eligible["near_with_length_envelope"]+=n
                tier="near" if e1(s,external) else None
            else:
                tier=None
            if tier:
                exact_n[tier]+=n
                result_keys.setdefault(tier,set()).add(external)
    return {"opportunities":dict(eligible),"pairs":{k:exact_n[k] for k in ("phonetic","exact","near")},
            "unique_external_skeletons_of_matches":{c:len(g) for c,g in result_keys.items()}}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--archives",type=Path,default=Path("/tmp/voy-audit-shemtov-new"))
    a=ap.parse_args()
    VOLUME=[]; outputs={}
    for v,h in LOCK.items():
        zfile=a.archives/(v+".zip")
        if sha(zfile.read_bytes())!=h:
            raise ValueError("wrong snapshot "+str(zfile))
        with zipfile.ZipFile(zfile) as z:
            files=["tools/glossary-export.js","tools/eva-data/eva_takahashi.txt",
                   "tools/shem-tov/shimmush-entries.json","tools/shem-tov-match.js","publication/17-hebrew-hypothesis.md"]
            graw, craw, traw, author_js, pub = (data(z,v,n) for n in files)
            g=json.loads(graw.decode().partition("=")[2].strip().removesuffix(";"))
            cla=data(z,v,"publication/17-hebrew-hypothesis.md").decode()
            assert "41 exact consonantal matches + 161 close matches" in cla
            occ=corpus(craw.decode())
            ext=json.loads(traw)
            rr, n=field_rows(ext)
            ext_keys3=sum(len(s)>=3 for _,_,_,s in rr)
            worddata={w:fields(w) for w in occ}
            residue={w:(p,s) for w,(p,s,t) in worddata.items()
                     if not (g.get(w) or (t!=w and g.get(t)))}
            eligible={w:u for w,u in residue.items() if len(w)>=3}
            grouped=Counter(eligible.values())
            out=evaluate(grouped,rr)
            out.update(digest_sources={n:sha(x) for n,x in zip(files,(graw,craw,traw,author_js,pub))},
                       glossary_types=len(g),raw_type_count=len(occ),residue_types=len(residue),
                       eligible_residue_types=len(eligible),row_filters=n,
                       VMS_len3_skeleton_types=sum(len(s)>=3 for p,s in eligible.values()),
                       external_len3_skeleton_rows=ext_keys3)
            VOLUME.append((v,out))
            if v.startswith("71f2"):
                requested= {"TRMY","TYTRMY","TYTRMNY","RMY","TRN","YTRN"}
                results = {
                   s: {
                   "all_VMS_types": sorted(w for w,(_,v,_) in worddata.items() if v==s),
                   "residue_VMS_loci": {w:occ[w] for w,(_,v) in eligible.items() if v==s},
                   "external_rows_dedup": [[d,j,ascii] for d,j,ascii,v in rr if v==s],
                   } for s in sorted(requested)
                }
                outputs["target_envelope_main"]=results
                outputs["local_external_sources"]={
                   "TET2_list_item1based": [193, ext[DOCS[0]][192]["hebrew"]],
                   "AYIN15_list_item1based": [421,ext[DOCS[0]][420]["hebrew"]],
                }
                outputs["posthoc_single_cell_variation"]={}
                for label,ch in {
                    "TET2_whole_attested_headword":{(DOCS[0],193):'.TY.T "RMY'},
                    "TET2_whole_first_word_dropped":{(DOCS[0],193):'"RMY'},
                    "TET2_full_headword_emended_by_editors":{(DOCS[0],193):'.TY.T "RMNY'},
                    "AYIN15_alternative_O":{(DOCS[0],421):'#Y.TRN'},
                    "TET2_full_and_AYIN15_O_combined":{(DOCS[0],193):'.TY.T "RMY',(DOCS[0],421):'#Y.TRN'},
                }.items():
                    r0,n0=field_rows(ext,ch)
                    outputs["posthoc_single_cell_variation"][label]=evaluate(grouped,r0)|{"external_rows":len(r0)}
    print(json.dumps({"versions":VOLUME, **outputs},indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
