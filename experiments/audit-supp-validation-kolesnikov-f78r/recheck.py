#!/usr/bin/env python3
"""Independent plain-text-preview and IVTFF audit. Does not import the first examination's code."""
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
import argparse
import json
import math
import re

class PlainPreview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth=0
        self.chunks=[]
    def handle_starttag(self, tag, attrs):
        if self.depth and tag=='div': self.depth+=1
        elif tag=='div' and set((dict(attrs).get("class") or "").split())=={"plain","notranslate"}: self.depth=1
        elif self.depth and tag in ("br","p"): self.chunks.append("\n")
    def handle_endtag(self,tag):
        if tag=="div" and self.depth:self.depth-=1
    def handle_data(self,data):
        if self.depth:self.chunks.append(data)

def digest(s):
    return sha256(s.encode("utf-8")).hexdigest()
BASE = re.compile(r"^[a-z]+$")
FOUR = {
    "IT":("IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "VT":("VT0e-n.txt","e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426"),
    "ZL":("m47fixzl.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "RF":("RF1b-e.txt","e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782"),
}
HTML_SHA="aaa576f640531e48dddf0a8f82c7d97f41f11937caee16ea76fbf3e4b72caa16"
ORIG_LOCK_SHA="88a751c333b143fa99e5eed82a259b22cbae1656298ec012c2feb49f2f7db2e9"

def audit_preview(path,lockpath):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==HTML_SHA
    p=PlainPreview(); p.feed(raw.decode("utf-8")); body="".join(p.chunks)
    # Use the displayed PREVIEW div only. The metadata contains different or partial excerpts.
    start,end=body.index("3.4 LinebyLine"), body.index("5. Conclusion:")
    section=body[start:end]
    rec={}
    for line in section.splitlines():
        fields=line.strip().split("→")
        if not fields[0].startswith("Line "):continue
        lab,raw=fields[0].split(":",1)
        num=int(lab.removeprefix("Line "))
        terms=tuple(x.strip() for x in raw.split(","))
        val,unit,*desc=fields[1].split()
        assert unit=="Hz" and num not in rec and all(re.fullmatch('[a-z0-9]+',x) for x in terms)
        rec[num]=(terms,D(val),val)
    lockbytes=lockpath.read_bytes()
    assert sha256(lockbytes).hexdigest()==ORIG_LOCK_SHA
    locked=json.loads(lockbytes)
    assert list(rec)==list(range(1,21)) and len(locked)==20
    for x in locked:
        n=x["line"];w,f,printed=rec[n];s="".join(w)
        assert x["N"]==len(w) and x["hz"]==printed and x["joined_length"]==len(s)
        assert x["joined_hash"]==digest(s) and x["group_hashes"]==list(map(digest,w))
    return rec

def read_ivtff(path,sha):
    b=path.read_bytes();assert sha256(b).hexdigest()==sha
    rr={}
    for raw in b.decode("latin1").splitlines():
        assert not raw.startswith("/") and not raw.endswith("/"),"unexpected wrapped IVTFF (none in four inputs)"
        if not raw.startswith("<") or ">" not in raw:continue
        id_,_,txt=raw[1:].partition(">")
        if "," not in id_ or "." not in id_:continue
        locus,tag=id_.split(",",1)
        page,n=locus.rsplit(".",1)
        if re.fullmatch("[a-zA-Z0-9+]+",page) and n.isdecimal() and len(tag)==3:
            assert locus not in rr
            rr[locus]=(page,int(n),tag,txt.strip())
    return rr

TAGS=re.compile(r"<[^>]*>")
def tags(t):
    if t in ('<%>','<$>') or t.startswith('<@'):return ""
    if t.startswith("<!") and not re.search("gap|tear|truncat|intrud|unread|missing",t,re.I):return ""
    return "|"
def strip(r):
    r=TAGS.sub(lambda m: tags(m.group()),r)
    r=re.sub(r"\{([A-Za-z]+)\}",r"\1",r)
    return re.sub(r"\s+","",r).lower().translate(str.maketrans("-=~","|||"))

def segments(x, mode):
    x=strip(x)
    if mode in ("strict","split"):
        s=re.sub(r"\[[^\[\]]*\]|\{[^{}]*\}","?",x)
        if mode=="split":s=s.replace(",",".")
        yield s
        return
    # Enumerate edited alternatives + every possible join/split of weak commas; do not guess '?',
    # damaged/extended escapes or skip any left-to-right barriers.
    ss=['']
    for k,bit in enumerate(re.split(r"(\[[^\[\]]*\])",x)):
        choices=bit[1:-1].split(":") if k%2 else [bit]
        ss=[a+c for a,c in product(ss,choices)]
    for s in ss:
        s=re.sub(r"\{[^{}]*\}","?",s)
        a=s.split(',')
        for sep in product(("", "."),repeat=len(a)-1):
            yield a[0]+''.join(c+v for c,v in zip(sep,a[1:]))

def words(txt, mode):
    for s in segments(txt,mode):
        ws=[]
        for w in re.split(r"([|])|\.",s):
            if not w: continue
            ws.append(w if BASE.fullmatch(w) else None)
        yield tuple(ws)

def sub(ws, needle, joined):
    if not joined:
        n=len(needle);return [i+1 for i in range(len(ws)-n+1) if ws[i:i+n]==needle]
    hay='|'.join(''.join(z) for z in split_unknown(ws))
    return ''.join(needle) in hay
def split_unknown(ws):
    b=[]
    for w in ws:
        if w is None:
            if b:yield b;b=[]
        else:b.append(w)
    if b:yield b

def corpus_audit(src, claim):
    body={i:r for i,r in src.items() if r[2][1:]=="P0" and r[2][0]!="!"}
    sets={r:[i for i,v in body.items() if v[0]==r] for r in ("f77v","f78r","f78v","f79r")}
    slots={r:tags[:20] for r,tags in sets.items() if r!="f78r"}
    slots["numbered"]=[f"f78r.{i}" if f"f78r.{i}" in body else None for i in range(1,21)]
    slots["ordinal"]=sets["f78r"][:20]
    out={"headers":{i:src[i][2] for i in ["f78r.1","f78r.2","f78r.3","f78r.22"]},
          "rows_counts":{"P0":len(body),"all":len(src)},
          "P0_firsts":{name:[k for k in ids if k][:2] for name,ids in slots.items()},
          "modes":{}}
    for m in ("strict","split","variants"):
        scopes={}
        for name,ids in slots.items():
            q={"assigned":sum(i is not None for i in ids),"all_readable_in_some_variant":0,
               "full":[],"wordwise":[],"flat":[]}
            for num,loc in enumerate(ids,1):
                if not loc: continue
                w=claim[num][0]
                v=list(words(src[loc][3],m))
                q["all_readable_in_some_variant"]+=any(None not in a for a in v)
                for k,test in [("full",lambda a:a==w),("wordwise",lambda t:sub(t,w,False)),
                               ("flat",lambda t:sub(t,w,True))]:
                    if any(test(a) for a in v):q[k].append([num,loc])
            scopes[name]=q
        out["modes"][m]=scopes
    # Narrow whole-corpus checks of the disputed rows; known letters and groups only.
    broad={}
    for m in ("strict","split"):
        alpha={"daiin_P0":0,"daiin_all":0,
               "line1_flat":[],"line10_flat":[],"line17_exact":[],"line17_flat":[],"line20_drop_ordinal":[],
               "line8_exact_count":{"P0":0,"all":0}}
        for id_,(*_,txt) in src.items():
            one,=words(txt,m)
            n=one.count('daiin');alpha['daiin_all']+=n
            if id_ in body: alpha['daiin_P0']+=n
            for row,match in [(1,"flat"),(10,"flat"),(17,"exact"),(17,"flat")]:
                if r:=sub(one,claim[row][0],match=="flat"):
                    alpha[f"line{row}_{match}"].append([id_,r])
            if sub(one,claim[8][0],False):
                alpha["line8_exact_count"]["all"]+=1
                if id_ in body:alpha["line8_exact_count"]["P0"]+=1
        loc=slots["ordinal"][-1];one,=words(src[loc][3],m)
        alpha["line20_drop_ordinal"]=sub(one,("daiin",),False)
        broad[m]=alpha
    out["broad"]=broad
    return out

def arithmetic(claim):
    k=56/225
    inputs=[13,814*.1684]
    vals=[]
    for n in inputs:
        z=n*(math.log(k)-math.log(math.pi)/2+1/4)
        last=(15/8)**(n%3)
        v=math.exp(z)*last
        vals.append({"n":n,"literal_value":v,"mod_global":v%12,"mod_final_factor_only":math.exp(z)*(last%12)})
    alpha=D("0.0072973525643")
    base=D("137.036")
    obs=Counter(x[2] for x in claim.values())
    return {
        "2.1":vals,
        "2.1 input decimal 814*0.1684":str(D(814)*D(".1684")),
        "3.1 proof bounds factors":{
            "n_lt_9_base":k*math.sqrt(2)/(math.pi**.25),
            "n_ge_9_factor":math.sqrt(2)**7/(math.pi**(9/4)),
            "alpha_for_nonnegative_n_NIST_CODATA_2022":str(alpha),
            "inverse_alpha_for_nonnegative_n_NIST_CODATA_2022":"137.035999177",
            "nonnegative_n_equality":"n=0 for the printed formula"},
        "3.2 ratios":{r:str(D(r)/base) for r in ["137.036","205.554","102.777","68.518"]},
        "3.4 printed_Hz_counts":obs,
        "3.4 rows_above_even_alpha_inverse_swap_allow_0.0005_rounding":sum(n for hz,n in obs.items() if D(hz)-D("0.0005")>D("137.035999206")),
    }

def main():
    a=argparse.ArgumentParser()
    a.add_argument("author_html",type=Path)
    a.add_argument("inputs",type=Path)
    a.add_argument("lock",type=Path)
    args=a.parse_args()
    claim=audit_preview(args.author_html,args.lock)
    rs={"body_preview_hash_lock_rows":len(claim),"arithmetic":arithmetic(claim),
        "editions":{ed:corpus_audit(read_ivtff(args.inputs/f,s),claim) for ed,(f,s) in FOUR.items()}}
    print(json.dumps(rs,indent=2,sort_keys=True,ensure_ascii=False))
if __name__=="__main__": main()
