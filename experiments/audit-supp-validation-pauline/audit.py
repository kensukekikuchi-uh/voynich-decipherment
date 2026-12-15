"""Independent strict P0 audit and labelled, post-frozen sensitivity checks.
Inputs: original frozen study folder P; folder containing ZL3b-n.txt / structure/IT2a-n.txt; frozen reference folder.
Requires NumPy, Python 3.12. No network/writes.
"""
import csv, hashlib, json, math, re, random, sys, unicodedata as ud
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np

P,T,R=map(lambda s:Path(s).resolve(),sys.argv[1:4])
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
assert sha(P/"SHA256SUMS")=="96fb6622a5cea51dc16f0a64a1294c0ba702feee1d123eeb9a77a44d3313f138"
file_manifest={}
for row in (P/"SHA256SUMS").read_text().splitlines():
    s,n=row.split();assert sha(P/n)==s,n;file_manifest[n]=s
checked={}
for r in csv.DictReader((P/"sources.tsv").open(),delimiter="\t"):
    s,n=r["sha256"],r["file"]
    if s=="—":continue
    p=next((d/n for d in [P,T,R] if (d/n).is_file()),None)
    assert p is not None and sha(p)==s,n
    checked[n]=s
reference=json.loads((P/"results.json").read_text())
A="abcdefghijklmnopqrstuvwxyz"
old={}
latinflag="# source = Jerome's Vulgate, Matthew "
def folded(s):
    s="".join(c for c in ud.normalize("NFD",s.casefold()) if ud.category(c)!="Mn")
    return s if re.fullmatch("[a-z]+",s) else ""
for title in ["JokK","MunchK","JordK"]:
    text=(R/(title+".tsv")).read_text("utf-8-sig").splitlines()
    n=int(re.match(r"@locus = (\d+)",text[0])[1])
    col=n+1
    words=[]
    for line in text[1:]:
        cell=line.split("\t")
        if len(cell)<=col:continue
        w=ud.normalize("NFC",cell[col].strip().casefold())
        if w and all(u.isalpha() for u in w):words.append(w)
    old[title]=words
def matthew():
    active=False
    for ln in (R/"latin.conllu").read_text().splitlines():
        if ln.startswith("# source"):
            active=ln.startswith(latinflag)
        if ln.startswith("#") or not active:continue
        t=ln.split("\t")
        if len(t)==10 and t[0].isdecimal() and t[3]!="PUNCT" and all(c.isalpha() for c in t[1]):
            yield ud.normalize("NFC",t[1].casefold())
old["Vulgate_Matthew"]=list(matthew())

# Rule entries read separately from Section VIII of the public presentation, not the scoring program.
production={"e":"e","o":"o","a":"a","i":"i","y":"j","r":"r","m":"m","n":"n","l":"l","d":"d","k":"k","s":"s","t":"t","q":"k","ch":"cs","sh":"sz","kh":"k","th":"t","ph":"p","fh":"f"}
assert production==reference["M0_as_printed"] and len(production)==20
sym=sorted(production)
encode={s:j for j,s in enumerate(sym)}
emissions=np.array([[A.index(production[s][0]),A.index(production[s][-1])] for s in sym])
base=np.arange(20)
rng=random.Random(46242)
groups=[[encode[s] for s in sym if (s in "aeio")==q] for q in (True,False)]
idx=[]
for _ in range(10000):
    perm=base.copy()
    for g in groups:
        z=g.copy()
        rng.shuffle(z)
        perm[g]=z
    idx.append(perm)
rand=emissions[np.array(idx)]
def genes(w):
    dig={"ch","sh","th","kh","ph","fh"}
    i=0; v=[]
    while i<len(w):
        q=w[i:i+2]
        v.append(q if q in dig else w[i])
        i+=2 if q in dig else 1
    return v
def words(path):
    out=defaultdict(list); dropped=Counter()
    for line in path.read_text("latin-1").splitlines():
        bits=re.match(r"^<(f\d+[rv]\d*)\.\d+,[^>]+P0>\s*(.*)",line)
        if not bits:continue
        k,s=bits.groups()
        s=re.sub(r"<(?!->|~>)[^>]*>","",s.replace("<->",".").replace("<~>","."))
        s=re.sub(r"\[[^]]*]|@\d+;","?",s)
        for w in s.split("."):
            w=w.strip()
            if not w:continue
            if (not w.isascii()) or (not w.isalpha()) or (not w.islower()):
                dropped[k]+=1
                continue
            out[k].append(w)
    return out,dropped
def mat(S):
    C=np.zeros((26,26),dtype=float)+.5
    found=[y for a in S if (y:=folded(a))][:3444]
    assert len(found)==3444
    for w in found:
        for a,b in zip(w,w[1:]):
            C[A.index(a),A.index(b)]+=1
    return np.log2(C/C.sum(axis=1,keepdims=True))
lms={k:mat(s) for k,s in old.items()}
def sequence_cal(W):
    pairs=Counter((a,b) for w in W for a,b in zip(genes(w),genes(w)[1:]))
    have={(encode[a],encode[b]):n for (a,b),n in pairs.items() if a in encode and b in encode}
    sc=sum(have.values())
    assert sc
    X,Y=np.array(list(have)).T
    weights=np.array(list(have.values()),dtype=float)/sc
    real={}; null={}
    for name,L in lms.items():
        real[name]=float(np.dot(weights,L[emissions[X,1],emissions[Y,0]]))
        null[name]=L[rand[:,X,1],rand[:,Y,0]].dot(weights)
    return {"w":len(W),"eligible":sum(all(g in encode for g in genes(w)) for w in W),"n":sc,"all":sum(pairs.values()),"l":real,"r":null}

def mutual(W,front_back,candidates,tokenizer):
    E=Counter();S=Counter()
    for w in W:
        row=tokenizer(w)
        seq=[(i,ch) for i,ch in enumerate(row) if ch in candidates]
        for (i,a),(j,b) in zip(seq,seq[1:]):
            ab=(a,b) if front_back is None else (a in front_back,b in front_back)
            (E if j-i==1 else S)[ab]+=1
    def value(C):
        m1,m2=Counter(),Counter()
        for (i,j),count in C.items():
            m1[i]+=count;m2[j]+=count
        tot=sum(C.values())
        return [tot,round(sum(c/tot*math.log2(tot*c/(m1[i]*m2[j])) for (i,j),c in C.items()),8)]
    return {"adjacent":value(E),"spans":value(S),"ai_bits_counts":[E["a","i"]+E["i","a"],S["a","i"]+S["i","a"]] if front_back is None else None}
history={}
for k,W in old.items():
    if k=="Vulgate_Matthew":continue
    H=Counter(W)
    keep=reference["ref_level_diagnostics"][k]
    assert len(W)==keep["n_annotated_normal_forms_any"]
    tt={w:"".join(production[g] for g in genes(w)) for w in ["daiin","ol","chedy","aiin","ar","chol","qokeey"]}
    assert tt==reference["literal_7_predictions"]
    exact={a:H[b] for a,b in tt.items()}
    assert exact==keep["lexical_exact_counts_one_of_7"] and not any(exact.values())
    # Sound/word sense is not inferred from folding. After reading the original test only.
    fold_hits={a:{t:c for t,c in sorted(H.items()) if folded(t)==b} for a,b in tt.items()}
    lit=mutual(W[:3444],None,"aáeéiíoóöőuúüű",list)
    fb=mutual(W[:3444],"eéiíöőüű","aáeéiíoóöőuúüű",list)
    for h,ref in [(lit,keep["historical_vowel_MI_first_3444_no_accent_folding"]),(fb,keep["historical_front_back_MI_first_3444_no_accent_folding"])]:
        assert h["spans"]==[ref["tokens"]["spans_other_sign"]["opportunities"],ref["tokens"]["spans_other_sign"]["MI_bits"]]
    history[k]={"records":len(W),"fixed_exact":exact,"supp_fold_aliases":fold_hits,"spanning_literal":lit["spans"],"spanning_two_classes":fb["spans"]}

def comb(items,opts):
    ret={}
    for k in lms:
        vals=[it["l"][k] for it in items]
        nul=[it["r"][k] for it in items]
        v=float(np.dot(vals,opts))
        s=np.asarray(opts).dot(nul)
        a=int(np.sum(s>=v-1e-12))
        ret[k]={"null_at_least":a,"rank_add1":round((1+a)/10001,8),"score":round(v,8)}
    return ret

result={}
for j,file in (("IT","structure/IT2a-n.txt"),("ZL","ZL3b-n.txt")):
    wt,dropped=words(T/file)
    fol=[22,83,111]
    sets={f"held_f{p}":wt[f"f{p}r"]+wt[f"f{p}v"] for p in fol}
    held=sum(sets.values(),[])
    whole=sum(wt.values(),[])
    fd={k:sequence_cal(W) for k,W in sets.items()}
    original=reference["sites"][j]["strict"]
    local={}
    for key,item in [*fd.items(),("held_all",sequence_cal(held)),("all_P0",sequence_cal(whole))]:
        expected=original[key]["M0"]["author_digraph"]
        assert item["w"]==expected["n_exact_words"]
        assert item["eligible"]==expected["n_whole_M0_eligible"]
        assert item["n"]==expected["n_scored_adjacent_edges"]
        assert item["all"]==expected["n_all_glyph_pairs"]
        rank=comb([item],[1.])
        for m,r in rank.items():
            rr=expected["reference_scores"][m]
            assert r["score"]==rr["observed_bits_per_adjacent_decodable_edge"],(m,key,r,rr)
            assert r["null_at_least"]==rr["nulls"]["vowel_consonant"]["at_least_as_high"],(j,m,key,r,rr)
        local[key]={"groups":item["w"],"scored_edges":item["n"],"all_edges":item["all"],"rank":{m:v["null_at_least"] for m,v in rank.items()}}
    a,b,c=fd.values()
    actual=original["all_P0"]["EVA_vowel_MI"]["tokens"]
    basic=mutual(whole,None,"aeio",genes)
    assert basic["adjacent"]==[actual["next_char"]["opportunities"],actual["next_char"]["MI_bits"]]
    assert basic["spans"]==[actual["spans_other_sign"]["opportunities"],actual["spans_other_sign"]["MI_bits"]]
    assert basic["ai_bits_counts"]==[actual[t]["ai_or_ai_reversed"]for t in ("next_char","spans_other_sign")]
    result[j]={
        "fixed_strict_reproduced":local,
        "fixed_apparent_vowel_MI":basic,
        "supp_two_classes_whole":mutual(whole,"ei","aeio",genes),
        "supp_two_classes_pooled":mutual(held,"ei","aeio",genes),
        "supp_equal_leaf_site_ranks":comb([a,b,c],[1/3]*3),
        "supp_equal_edge_weight_without_f111":comb([a,b],[a["n"]/(a["n"]+b["n"]),b["n"]/(a["n"]+b["n"])]),
        "f22_fraction_of_scored_edges":round(a["n"]/(a["n"]+b["n"]+c["n"]),8),
    }
data={"manifest_checked_files":len(file_manifest),"frozen_sources_checked_files":len(checked),
      "author_public_assignments":len(production),"ref_diagnostics":history,"sites":result}
print(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2))
