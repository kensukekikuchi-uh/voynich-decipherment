#!/usr/bin/env python3
"""Verify the audited bytes and enumerate only observed/uncertain visual traits."""
import argparse,csv,hashlib,itertools,json,math,subprocess,sys
from pathlib import Path

MANIFEST="518210855d36b201bf31839ad691e705a92f488f23d903aa9d130a54be7714fe"
ALL_TRAITS=("stack_opp","post_first","post_second","spanning_stroke","strict_mouth_line")
LITERAL_STRICT=("stack_opp","post_first","post_second","strict_mouth_line")
GRAPHIC=("stack_opp","post_first","post_second","spanning_stroke")
PICTURED=("BERN","H4","H2","W1")
PTS={
 "VMS-CAN":[[[6925,1365],[7101,1370]],[[7114,1500],[6911,1492]]],
 "H4":[[[630,2070],[730,1620]],[[1460,1930],[1030,1890]]],
 "W1":[[[681,985],[751,882]],[[799,1048],[909,913]]],
}
def sha(b):return hashlib.sha256(b).hexdigest()
def checks(root,name,expected=None):
    x=(root/name).read_bytes()
    if expected:assert sha(x)==expected,(name,sha(x))
    files={}
    for line in x.decode().splitlines():
        h,p=line.split(maxsplit=1);b=(root/p).read_bytes()
        assert sha(b)==h,(name,p,sha(b))
        files[p]=b
    return files
def unfold(r):
    f=[]
    for t in ALL_TRAITS:
        n=r[t]
        assert n in {"0","1","?"},(r["id"],t,n)
        f.append((0,1)if n=="?" else (int(n),))
    return [dict(zip(ALL_TRAITS,p))for p in itertools.product(*f)
            if p[-1]<=p[-2]]
def compare(a,b,keys):
    return sum(all(x[k]==y[k]for k in keys)for x in a for y in b)
def angle(p):
    (sx,sy),(ex,ey)=p
    return math.degrees(math.atan2(ey-sy,ex-sx))
def separation(p):
    a,b=map(angle,p)
    return round(abs((a-b+180)%360-180),1)
def main(a):
    f=checks(a.frozen,"SHA256SUMS",MANIFEST)
    for nf in ("PLAN-LOCK","A-B-LOCK","EXPLORATORY-LOCK"):
        checks(a.frozen,nf)
    replay=subprocess.check_output([sys.executable,"-B",str(a.frozen/"read_scores.py")])
    assert replay==f["RESULT.json"]
    scr=csv.DictReader(f["SCORES.tsv"].decode().splitlines(),delimiter="\t")
    rows={r["id"]:r for r in scr}
    b=[rows[k]for k in PICTURED[1:]if rows[k]["state"]=="primary"]
    assert len(b)==3
    matching={k:{
      "completions_of_native_and_source":len(unfold(rows["VMS-CAN"]))*len(unfold(rows[k])),
      "keeping_broad_visual_span":compare(unfold(rows["VMS-CAN"]),unfold(rows[k]),GRAPHIC),
      "if_only_comparing_exact_mouth_line_as_an_unknown":compare(unfold(rows["VMS-CAN"]),unfold(rows[k]),LITERAL_STRICT),
    }for k in PICTURED}
    assert all(not v["keeping_broad_visual_span"]for v in matching.values())
    assert matching["H2"]["if_only_comparing_exact_mouth_line_as_an_unknown"]==1
    ss=csv.DictReader(f["SOURCES.tsv"].decode().splitlines(),delimiter="\t")
    images={r["id"]:r["sha256_of_reviewed_original_or_master_derivative"]for r in ss
       if len(r["sha256_of_reviewed_original_or_master_derivative"])==64}
    output=dict(
      frozen_manifest=MANIFEST, payload_files=len(f), intermediate_stages_verified=3,
      independently_replayed_original_bytes=True, verified_picture_count_expected=len(images),
      pictured_fable_B=3, B_opp_stacked=sum(r["stack_opp"]=="1"for r in b),
      B_confirmed_posterior_detail_any_animal=sum("1"in (r["post_first"],r["post_second"])for r in b),
      B_posterior_detail_unknown_but_possible=[r["id"]for r in b if "?"in (r["post_first"],r["post_second"])],
      approximate_angle_between_axes_explanatory_not_a_threshold={k:separation(p)for k,p in PTS.items()},
      native_wall_to_wall_completions_count=len(unfold(rows["VMS-CAN"])),
      unresolved_values_not_converted_to_negative=matching,
      Basel_current_public_leaf_viewed_no_preserved_miniature_not_an_illustration_in_denominator=True,
      non_fable_positive_one_animal_only=rows["FRANK"]["animals"]=="1" and rows["FRANK"]["post_first"]=="1",
      Pisces_control_only_composition_not_anatomy=rows["VMS-PIS"]["stack_opp"]=="1" and rows["VMS-PIS"]["strict_mouth_line"]=="0",
      images_not_in_original_scored_set=[r["id"]for r in rows.values()if r["state"]!="primary"],
    )
    assert len(images)==7
    if a.images:
        output["images_sha256_verified"]={}
        for k,h in images.items():
            p=a.images/(k+".jpg");actual=sha(p.read_bytes());assert actual==h,(k,h,actual)
            output["images_sha256_verified"][k]=actual
    print(json.dumps(output,indent=2,sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("frozen",type=Path);p.add_argument("--images",type=Path)
    a=p.parse_args();a.frozen=a.frozen.resolve()
    main(a)
