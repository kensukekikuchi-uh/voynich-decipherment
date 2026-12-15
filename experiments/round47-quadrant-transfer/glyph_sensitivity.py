#!/usr/bin/env python3
"""Minimum four graphic units rather than four ASCII characters; no glyph identity changes."""
import argparse,json,re,zipfile
from pathlib import Path
from probe import HERE,PINNED,source,layout,score_inputs,get_wells,do_pair,sha
MARKS={"ckh":"A","cth":"B","cph":"C","cfh":"D","ch":"E","sh":"F"}
RE=re.compile("|".join(MARKS))
def graphic_units(w):return RE.sub(lambda m:MARKS[m.group()],w)
def cast(cc):
    X={graphic_units(w):n for w,n in cc.items()}
    assert len(X)==len(cc)
    return X
def main(a):
    g=json.loads((HERE/"geometry.json").read_text())
    assert sha(a.atlas.read_bytes())==PINNED["ATLAS"]
    z=zipfile.ZipFile(a.atlas)
    b=json.loads(z.read(f"data/v1/folio/{g['B']['folio']}.json"))
    assert len(graphic_units("oraiin"))==6 and len(graphic_units("chdy"))==3
    assert len(graphic_units("ckhaiin"))==5
    out={}
    for key in ("ZL","IT"):
        S=source(a.project,key,{g[k]["folio"]for k in ("A","B")})
        reg=layout(S,b,g["B"],key)
        out[key]={}
        for mode in ("strict","split","join"):
            A,_=get_wells(S,g["A"],mode)
            C,U,R,_=score_inputs(reg,b,g["B"],mode)
            N={}
            for lab,targets,unique in [("role_exclusive_center",C,True),("unfiltered_flexible",U,False)]:
                t=do_pair([cast(v)for v in A],[cast(v)for v in targets],cast(R),4,unique)
                N[lab]={z:t[z]for z in ("D4_max","D4_tied_candidates","max_unlocalized_but_in_same_annuli")}
                N[lab]["max_if_any_order"]=max(t["scores_without_order"].values())
            out[key][mode]=N
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("project",type=Path)
 p.add_argument("atlas",type=Path)
 main(p.parse_args())
