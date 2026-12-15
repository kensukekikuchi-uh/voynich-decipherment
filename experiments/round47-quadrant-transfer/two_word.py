#!/usr/bin/env python3
"""Posterior two-word follow-up, with prediction locked before opening H spellings."""
import argparse,json,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from probe import HERE,HEAD,LETTERS,PHASE,SHAPES,PINNED,normalization,chunks,collect,layout,box_class,safe_box,source,verify

TARGET={"oraiin": [0,1],"chdy": [3,0]}
def collect_lines(words,lines,mode):
    hits=[]
    for n,line in sorted(lines.items()):
        for j,whole in enumerate(chunks(line),1):
            for w in collect(whole,mode):
                if w in words:hits.append((n,j,w))
    return [dict(line=n,position_among_dotted_groups=j,token=w)for n,j,w in hits]

def extract_map(S,config,mode):
    result={}
    for role,lines in zip(SHAPES,config["role_lines"]):
        cat={}
        for n in lines:
            q=S.get((config["folio"],n))
            assert q is None or q[0].startswith("P"),(config["folio"],n)
            if q:cat[n]=q[1]
        result[role]=collect_lines(TARGET,cat,mode)
    return result

def main(a):
    g=json.loads((HERE/"geometry.json").read_text())
    verify("f49631f075f2c3eb48fb6d579dee01105ec632be20e1316123fe7102f53d5167",HERE/"TWO-WORD-PLAN.md")
    z=zipfile.ZipFile(a.atlas)
    b=json.loads(z.read(f"data/v1/folio/{g['B']['folio']}.json"))
    R={}
    excluding={g[k]["folio"]for k in ("A","B","H")}
    for key in ("ZL","IT"):
        S=source(a.project,key,excluding)
        A=extract_map(S,g["A"],"strict")
        # A second round confirms raw position/box provenance, not the meaning.
        ls=layout(S,b,g["B"],key)
        B=defaultdict(list)
        for n,(ws,rows,opt,pools)in ls.items():
            for i,(w,(I,missing)) in enumerate(zip(ws,pools),1):
                if w not in TARGET:continue
                out=[]
                for j in I:
                    r=rows[j];box=safe_box(r)
                    c,q=box_class(box,g["B"])
                    out.append(dict(atlas_id=r[0],xyxy=box,center_sector=SHAPES[c] if c is not None else None,
                        any_plausible_sector=[SHAPES[k]for k in sorted(q)]))
                B[w].append(dict(line=n,position_among_dotted_groups=i,omittable_lcs=missing,boxes=out))
        H={}
        for mode in ("strict","split","join"):
            T=extract_map(S,g["H"],mode)
            v={s:{q["token"]for q in v}for s,v in T.items()}
            orient={''.join(SHAPES[i]for i in p):sum(w in v[SHAPES[p[sites[0]]]]for w,sites in TARGET.items())for p in PHASE}
            H[mode]=dict(loci=T,best_observed_under_order_preserving_geometry=max(orient.values()),
                         scores=orient,includes_oraiin_anywhere=any("oraiin"in hits for hits in v.values()),
                         includes_chdy_anywhere=any("chdy"in hits for hits in v.values()))
        route,digest=PINNED[key]
        txt=verify(digest,a.project/route).decode("latin1").splitlines()
        n=0;freq=Counter();pages=defaultdict(set);seen=set()
        for x in txt:
            m=HEAD.fullmatch(x)
            if not m:continue
            folio,i,cat,line=m.groups()
            if folio in excluding or not cat.startswith("P"):continue
            seen.add(folio)
            for w in chunks(line):
                if not LETTERS.fullmatch(w):continue
                n+=1
                if w in TARGET:
                    freq[w]+=1
                    pages[w].add(folio)
        R[key]=dict(A_loci=A,B_loci=dict(B),H=H,
            ordinary_transcription_outside_three_panels=dict(tokens=n,panels=len(seen),
            hit_counts={w:freq[w]for w in TARGET},hit_panels={w:len(pages[w])for w in TARGET}))
    print(json.dumps(R,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path); p.add_argument("atlas",type=Path)
    main(p.parse_args())
