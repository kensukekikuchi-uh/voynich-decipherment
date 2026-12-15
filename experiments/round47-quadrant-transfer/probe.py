#!/usr/bin/env python3
"""Four-quadrant registration test without sharing any image or full running text."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import hashlib, json, math, re, zipfile

HERE=Path(__file__).resolve().parent
PINNED={
    "ZL": ("ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("structure/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "ATLAS": "ab1a2a3d9d559a04412c9c694636c92eedcbcd67dcf467a6bf56312b5af59fc6",
}
HEAD=re.compile(r"<(f\d+[rv]\d*)\.(\d+),.(\w+)>\s*(.*)")
PHASE=tuple(tuple((a+s*i)%4 for i in range(4)) for a,s in product(range(4),(1,-1)))
SHAPES="NESW"
LETTERS=re.compile(r"[a-z]+\Z")

def sha(b):return hashlib.sha256(b).hexdigest()
def verify(digest,p):
    b=p.read_bytes()
    assert sha(b)==digest,(str(p),sha(b))
    return b

def source(base,key,faces):
    file,digest=PINNED[key]
    out={}
    for row in verify(digest,base/file).decode("latin1").splitlines():
        m=HEAD.fullmatch(row)
        if not m:continue
        folio,num,cat,tx=m.groups()
        if folio in faces:
            k=(folio,int(num))
            assert k not in out,k
            out[k]=(cat,tx)
    return out

def normalization(t):
    t=t.replace("<->",".").replace("<~>",".")
    t=re.sub(r"<[^>]*>","",t)
    return re.sub(r"\[[^]]*\]|@\d+;","?",t)

def chunks(t):
    return [w.strip() for w in normalization(t).split(".") if w.strip()]

def collect(t,mode):
    if mode=="strict": return [t]
    if mode=="split":return [w for w in t.split(",") if w]
    return [t.replace(",","")]

def count_groups(tt,mode):
    a,b=Counter(),Counter()
    for t in tt:
        for raw in chunks(t):
            for t_ in collect(raw,mode):
                if LETTERS.fullmatch(t_):a[t_]+=1
                else:b["opaque"]+=1
    return a,b["opaque"]

def atlas_key(text):
    if not isinstance(text,str):return None
    text=normalization(text).strip().replace(",","")
    return text if LETTERS.fullmatch(text) else None

def lcs(a,b):
    """All eligible positions and each sample's omission option in any optimal LCS."""
    n,m=len(a),len(b)
    f=[[0]*(m+1)for _ in range(n+1)]
    g=[[0]*(m+1)for _ in range(n+1)]
    eq=lambda i,j:a[i] is not None and a[i]==b[j]
    for i in range(n):
        for j in range(m):
            f[i+1][j+1]=max(f[i][j+1],f[i+1][j],f[i][j]+int(eq(i,j)))
    for i in reversed(range(n)):
        for j in reversed(range(m)):
            g[i][j]=max(g[i+1][j],g[i][j+1],g[i+1][j+1]+int(eq(i,j)))
    opt=f[n][m]
    return opt,[
        ([j for j in range(m)if eq(i,j) and f[i][j]+1+g[i+1][j+1]==opt],
         any(f[i][j]+g[i+1][j]==opt for j in range(m+1)))
        for i in range(n)]

def degrees(x,y,pivot):
    return math.degrees(math.atan2(x-pivot[0],pivot[1]-y))%360.0

def adiff(a,b):
    return abs((a-b+180)%360-180)

def box_class(box,config):
    if not box:return None,all_quads()
    x,y,X,Y=box
    assert x<X and y<Y,(x,y,X,Y)
    center=config["center"]
    px,py=(x+X)/2,(y+Y)/2
    r=math.hypot(px-center[0],py-center[1])
    lo,hi=config["box_center_radii"]
    if not lo<=r<=hi:return None,all_quads()
    rays=[degrees(xx,yy,center)for xx,yy in config["heads"]]
    a=degrees(px,py,center)
    spread=max(adiff(a,degrees(xx,yy,center))for xx,yy in product((x,X),(y,Y)))+config["uncertain_band_degrees"]
    deltas=[adiff(a,b)for b in rays]
    k=min(range(4),key=deltas.__getitem__)
    # A change of spread in angle can reduce a competing angular distance by
    # at most spread and increase the nearest distance by at most spread.
    allowed={i for i,d in enumerate(deltas)if d<=deltas[k]+2*spread}
    return k,allowed

def all_quads():return set(range(4))

def safe_box(r):
    # Atlas fields[words] readout. Use the full glyph-union box, as a partial
    # T1+TA box can move the point to another sector. A bad box is nonlocal.
    b=r[2]
    return b if isinstance(b,list) and len(b)==4 and b[0]<b[2] and b[1]<b[3] else None

def layout(source,record,config,key):
    m=3 if key=="ZL" else 4
    ff=config["folio"]
    byline={}
    for row in record["words"]:
        loc=record["lines"][row[1]][0]
        byline.setdefault(int(loc.split(".")[-1]),[]).append(row)
    out={}
    for l in config["circle_lines"]:
        cat,txt=source.get((ff,l),(None,""))
        if cat is not None:assert cat.startswith("C"),(l,cat)
        qs=chunks(txt)
        ar=byline.get(l,[])
        opt,pools=lcs([atlas_key(q)for q in qs],[atlas_key(r[m])for r in ar])
        out[l]=qs,ar,opt,pools
    return out

def score_inputs(original,atlas,B,mode):
    mid=[Counter()for _ in range(4)]
    generous=[Counter()for _ in range(4)]
    full=Counter()
    diagnostics={}
    for l,(qs,ar,opt,pools)in original.items():
        diag=Counter(n_raw_dotted_groups=len(qs),n_atlas_regions=len(ar),optimal_exact_lcs_after_comma_collapse=opt)
        for w,(idx,omit) in zip(qs,pools):
            if not idx or omit:
                conservative_peak=None
                generous_fields=all_quads()
                diag["omittable_or_locally_unmatched_raw_groups"]+=1
            else:
                bins=[box_class(safe_box(ar[j]),B)for j in idx]
                generous_fields=set.union(*(b for a,b in bins))
                peaks=set(a for a,b in bins)
                conservative_peak=next(iter(peaks)) if len(peaks)==1 else None
                if len(idx)>1:diag["multiple_optimal_match_centers"]+=1
                if None in peaks:diag["box_absent_or_off_radius"]+=1
            for q in collect(w,mode):
                if not LETTERS.fullmatch(q):
                    diag["opaque_tokens"]+=1
                    continue
                full[q]+=1
                if conservative_peak is not None:mid[conservative_peak][q]+=1
                for i in generous_fields:generous[i][q]+=1
                if len(generous_fields)>1:diag["readable_multi_sector_tokens"]+=1
                if len(generous_fields)==4:diag["readable_any_sector_tokens"]+=1
                if conservative_peak is not None:diag["readable_center_assigned_tokens"]+=1
                diag["readable_tokens"]+=1
        diagnostics[l]=dict(diag)
    return mid,generous,full,diagnostics

def get_wells(orig,conf,mode):
    sets=[];diag=[]
    for group in conf["role_lines"]:
        pairs=[orig.get((conf["folio"],i),(None,""))for i in group]
        assert all(cat is None or cat.startswith("P")for cat,val in pairs),group
        w,u=count_groups([val for cat,val in pairs],mode)
        sets.append(w)
        diag.append(dict(lines=len(group),available_lines=sum(cat is not None for cat,val in pairs),
                         readable=sum(w.values()),opaque=u,readable_types=len(w)))
    return sets,diag

def matching(candidates,excluded=frozenset()):
    seen={}
    def augment(i,history):
        for w in sorted(candidates[i]-excluded):
            if w in history:continue
            history.add(w)
            if w not in seen or augment(seen[w],history):
                seen[w]=i
                return 1
        return 0
    return sum(augment(i,set())for i in range(len(candidates)))

def optimals(P,score):
    options=[]
    for i,wells in enumerate(P):
        others=P[:i]+P[i+1:]
        words=sorted(w for w in wells if matching(others,{w})+1==score)
        options.append(dict(words=words,could_remain_unmatched=matching(others)==score))
    return options

def do_pair(A,B,D,minchars,unique):
    wells=lambda p,i:{w for w in p[i] if len(w)>=minchars and
                          (not unique or sum(w in x for x in p)==1)}
    aa=[wells(A,i)for i in range(4)];bb=[wells(B,i)for i in range(4)]
    grid=[[x&y for y in bb]for x in aa]
    c={}
    unaltered_phase=dict()
    for t in permutations(range(4)):
        q=[grid[i][j]for i,j in enumerate(t)]
        s=matching(q)
        k="".join(SHAPES[j]for j in t)
        c[k]=s
        if t in PHASE: unaltered_phase[k]=(s,q)
    m=max(s for s,q in unaltered_phase.values())
    best=[k for k,(s,q)in unaltered_phase.items()if s==m]
    o={k:optimals(unaltered_phase[k][1],m) for k in best}
    bound=matching([a&set(D)for a in aa])
    assert bound>=m
    return dict(intersecting_type_counts=[[len(s)for s in row]for row in grid],
                D4_scores={k:v[0]for k,v in unaltered_phase.items()},scores_without_order=c,
                D4_max=m, D4_tied_candidates=len(best), distinct_words_at_best_positions=o,
                max_unlocalized_but_in_same_annuli=bound,
                observed_shared_qualified_lexical_types=len(set.union(*aa)&set(D)))

def controls(g):
    W0=g["control"]["W73_upper"]; W1=g["control"]["W73_lower"];W2=g["control"]["W49"]
    assert set(x[1]for x in W0)==set(x[1]for x in W1)
    rangle={k:i for i,k in enumerate(["N","NE","E","SE","S","SW","W","NW"])}
    # Known season names from inspection are varied by rotations or reflections.
    A={w:rangle[d]for d,w in W0}; B={w:rangle[d]for d,w in W1}
    all_geo={f"{r}:{s}":sum((r+s*a)%8==B[w]for w,a in A.items())for r,s in product(range(8),[1,-1])}
    return dict(Walters_season_names_after_explicit_winter_spelling_normalization=len(A),
        Walters_catalogue_equality_before_winter_spelling_normalization=len(set(A)-{"hyemps"}),
        Walters_known_set_at_min_length_four=sum(len(w)>=4 for w in A),
        best_same_angular_slot_under_8_rotations_and_reflections=max(all_geo.values()), individual_phase_scores=all_geo,
        W49_exact_words_overlap_with_Walters=sum(w in A for d,w in W2),
        W49_changed_lexemes_not_imputed=[w for d,w in W2 if w not in A])

def self_test():
    assert lcs(["a","a"],["a"])==(1,[([0],True),([0],True)])
    assert lcs(["a","a"],["a","a"])==(2,[([0],False),([1],False)])
    assert lcs(["a","b","a"],["b","a"])==(2,[([],True),([0],False),([1],False)])
    assert matching([{"a","b"},{"b"},{"c","d"},{"d"}])==4
    assert matching([{"a"},{"a"},{"a"},{"a"}])==1
    assert len(set(PHASE))==8
    q=[{f"zz{c}zz":1}for c in "abcd"]
    r=do_pair(q,q,dict(item for a in q for item in a.items()),4,True)
    assert (r["D4_max"],r["D4_tied_candidates"])==(4,1)
    r=do_pair([{"zzaz":1}]*4,[{"zzaz":1}]*4,{"zzaz":1},4,True)
    assert (r["D4_max"],r["D4_tied_candidates"])==(0,8)

def main(a):
    self_test()
    g=json.loads(verify("78cfe6775fac08b2b66108f59ea9db163f2565af7625703ed7b7e55aa1d73552",HERE/"geometry.json"))
    z=zipfile.ZipFile(a.atlas)
    assert sha(a.atlas.read_bytes())==PINNED["ATLAS"]
    lay={k:json.loads(z.read(f"data/v1/folio/{g[k]['folio']}.json"))for k in ("A","B","H")}
    for k,d in lay.items():
        assert (d["width"], d["height"])==tuple(g[k]["size"])
        assert d["service"].endswith(g[k]["image"])
    assert lay["B"]["fields"]["words"][0]=="id" and lay["B"]["fields"]["words"][3:5]==["ZL3b","IT2a"]
    result={
      "scope": "Literal repeat among fixed physical fields, not a translation, not a language test.",
      "baselines": controls(g),"fixed_geometry":g,
      "first_layer": {"A_confirmed_name_fields":sum(g["A"]["confirmed_isolated"]),
                       "B_confirmed_name_fields":sum(g["B"]["confirmed_isolated"]),
                       "status":"not_entered_no_autonomous_four_name_fields"},
      "runs":{}
    }
    for key in ("ZL","IT"):
        S=source(a.project,key,[g[k]["folio"]for k in ("A","B","H")])
        reg=layout(S,lay["B"],g["B"],key)
        data={}
        for mode in ("strict","split","join"):
            A,details=get_wells(S,g["A"],mode)
            MID,LIB,RING,trace=score_inputs(reg,lay["B"],g["B"],mode)
            diag=dict(a_literal_counts=details,b_ring_alignment_boxes=trace,
                      b_readable_whole_ring=sum(RING.values()),
                      b_hard_sector_counts=[sum(q.values())for q in MID],
                      b_liberal_sector_counts_counting_multi_sector_opportunities=[sum(q.values())for q in LIB])
            modes={}
            for k in (1,4):
                r1=do_pair(A,MID,RING,k,True)
                r2=do_pair(A,LIB,RING,k,False)
                span=do_pair(A,MID,RING,k,False)
                assert r1["D4_max"]<=span["D4_max"]<=r2["D4_max"]
                modes[k]={"one_sector_only_center":r1,"center_unfiltered":span,
                          "any_plausible_position_unfiltered":r2}
                qualifies=[]
                for s,v in r1["distinct_words_at_best_positions"].items():
                    w={SHAPES[i]:p["words"][0]for i,p in enumerate(v)
                       if not p["could_remain_unmatched"] and len(p["words"])==1}
                    if r1["D4_tied_candidates"]==1 and len(w)>=3:qualifies.append((s,w))
                modes[k]["qualifies_at_mathematical_candidate_gate_for_both_position_and_unique_words"]=qualifies
            data[mode]=dict(diagnostics=diag,methods=modes)
        result["runs"][key]=data
    # Cue selection uses strict reading and 4-character minimum, in both editions.
    gq=[result["runs"][key]["strict"]["methods"][4]["qualifies_at_mathematical_candidate_gate_for_both_position_and_unique_words"]for key in ("ZL","IT")]
    if gq[0] and gq[0]==gq[1]:
        predicts=[]
        for key in ("ZL","IT"):
            held=source(a.project,key,{g["H"]["folio"]})
            H,details=get_wells(held,g["H"],"strict")
            phase,words=gq[0][0]
            # Record all eight H orientations without learning a new word.
            test={''.join(SHAPES[j]for j in perm):sum(w in H[perm[SHAPES.index(i)]]for i,w in words.items())for perm in PHASE}
            predicts.append(dict(edition=key,geometry_used="free_text_not_same_four_names_role",scores=test))
        result["H"]={"status":"conditional_literal_prediction_executed","results":predicts,
            "semantics":"cannot validate a language or a category without independent identical roles"}
    else:
        result["H"]={"status":"not_run_no_robust_A_B_candidate_set","A_B_strict_gate":gq,
            "four_outer_block_line_counts":[len(x)for x in g["H"]["role_lines"]]}
    print(json.dumps(result,sort_keys=True,ensure_ascii=False,separators=(",",":")))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path); p.add_argument("atlas",type=Path)
    main(p.parse_args())
