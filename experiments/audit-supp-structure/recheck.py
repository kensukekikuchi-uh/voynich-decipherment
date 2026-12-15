"""Independent bounded cross-check of 3 frozen packages. Stdlib, Python 3.12.
Does not import the three experiments, run author code, or write to inputs.
"""
from argparse import ArgumentParser
from ast import Assign, Name, literal_eval, parse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial, prod
from pathlib import Path
import hashlib
import json
import re
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

FROZEN = {
    "round25-safar": "0bef92ad6a7ed2121eda65446ffe10f8f273c860ad4af83e43aa962a8a61e663",
    "round30-basra": "19e9bb70f2d172148a2865c4dcef01af8c1f9a1c2790374011d9200f98c09c83",
    "round21-slovene": "cc326416b8f66cb9d1cea3ff6acdf288767c80d87c57f2e4a9a50ede4aa4dbe2",
}
FIXED_IVT = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "VT0e-n.txt": "e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426",
}
MARK = re.compile(r"<([^>]+)>[ \t]*(.*)")
LOWER = re.compile("[a-z]+")
P0 = re.compile(r"(f([0-9]+)[rv][0-9]*)\.([0-9]+),.P0")

def sha(b):
    return hashlib.sha256(b).hexdigest()

def obtain(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError(f"Different source revision: {path}")
    return data

def integrity(root):
    rows = {}
    for r,v in FROZEN.items():
        d = root/r
        lines = obtain(d/"SHA256SUMS", v).decode().splitlines()
        files = {}
        for line in lines:
            h,p = line.split("  ",1)
            assert p not in files and "/" not in p
            obtain(d/p,h)
            files[p] = h
        assert set(files) | {"SHA256SUMS"} == {p.name for p in d.iterdir()}
        rows[r] = {"package_manifest":v, "listed_files":len(files)}
    return rows

def safar(root, sources):
    def data(name,h):
        p = sources/name
        return obtain(p if p.is_file() else p.with_suffix(p.suffix+".txt"),h).decode()
    a = data("cappelli_filter.py","8d2982dd28e81cbe04ccca493123fd3c2f9f6727dc3aa1a182ec132d98e285bf")
    paper = data("README.md","62b30c0aa1d15c9159f4a63586855c9e927d71495601d527f3ecd3ceb09637f9")
    form = {}
    for statement in parse(a).body:
        if type(statement) is Assign and type(t:=statement.targets[0]) is Name and t.id in ("PREFIXES","STEMS","TOXICITY_LOCKS","VERSION"):
            form[t.id]=literal_eval(statement.value)
    P,S,L = map(form.__getitem__,("PREFIXES","STEMS","TOXICITY_LOCKS"))
    valid_heads = tuple(p+s for p,s in product(P,S))
    # Independent reference implementation: use explicit match locations and
    # replace only as specified by the public code; outgoing spelling is preserved.
    def fields(w):
        p = max((p for p in P if w.startswith(p)), key=len, default="")
        r = w.removeprefix(p)
        s = max((s for s in S if s in r),key=len,default="")
        return p,s,r.replace(s,"") if s else r
    def green(w):
        return any(x in w for x in L) or (w.startswith(tuple(P)) and any(s in w for s in S))
    samples = {}
    for line in paper.splitlines():
        if "**" in line and " -> " in line:
            bs = re.findall(r"\x60-?([a-z]+)-?\x60",line)
            if len(bs)!=4:
                continue
            w,*reported=bs
            f=fields(w)
            samples[w]={"documentation_matches":list(f)==reported,"green":green(w),"fields":list(f)}
    assert len(samples)==3 and not any(x["documentation_matches"] for x in samples.values())
    expected = {"IT2a-n.txt":(205,205,20,16,798,7980,374),"ZL3b-n.txt":(204,195,22,18,799,7956,380)}
    held={f"f{n}{side}" for n in (105,106,107,108,111,113,114,115) for side in "rv"}|{"f116r"}
    per, uniques = {}, {}
    for name, exp in expected.items():
        read = obtain((root/"structure" if name.startswith("IT") else root)/name,FIXED_IVT[name]).decode("latin1")
        allrows=[]
        for ln in read.splitlines():
            if not (m:=MARK.fullmatch(ln)) or not (loc:=P0.fullmatch(m[1])) or loc[1] not in held:
                continue
            allrows.append((loc[1]+"."+loc[3],m[2]))
        mrs = {}
        for comma in "split","join":
            B,H = [],[]
            n_possible=0
            for loc,row in allrows:
                head="<%>" in row
                assert not head or row.startswith("<%>")
                n_possible+=head
                s=re.sub(r"<[^>]+>","",row.replace("<->",".").replace("<~>","."))
                s=s.replace(",", "." if comma=="split" else "")
                tokens=[w for w in s.split(".") if w]
                B.extend((loc,w) for w in tokens if LOWER.fullmatch(w))
                if head and tokens and LOWER.fullmatch(tokens[0]):
                    H.append((loc,tokens[0]))
            GH=[(l,w)for l,w in H if green(w)]
            GB=[(l,w)for l,w in B if green(w)]
            exact=lambda pairs: sum(w.startswith(valid_heads)for _,w in pairs)
            exact_fields=lambda pairs: sum(bool((f:=fields(w))[1] and f[0]) and "".join(f)==w for _,w in pairs)
            no_stem=sum(not fields(w)[1]for _,w in GH)
            assert not exact(H) and not exact([x for x in B if x[1].startswith("pch")])
            assert all(w.startswith("pch") for _,w in GH)
            if comma=="split":
                assert (n_possible,len(H),len(GH),no_stem,len(allrows),len(B),len(GB))==exp
                assert exact(B)==280 and exact_fields(GB)==279
                uniques[name]=set(GH)
            mrs[comma]={"possible_heads":n_possible,"legible_heads":len(H),"green_heads":len(GH),
                         "green_head_faces":len({loc.split(".")[0] for loc,_ in GH}),
                         "green_head_spellings":len({w for _,w in GH}),"green_heads_missing_stem":no_stem,
                         "green_heads_inexact_fields_with_stem":len(GH)-no_stem,
                         "heads_any_ordered":exact(H),"body_lines":len(allrows),"legible_body":len(B),
                         "green_body":len(GB),"body_any_ordered":exact(B),"body_reported_ordered":exact_fields(GB)}
        per[name]=mrs
    assert len(set(valid_heads))==42 and all(green(k+"z") and "".join(fields(k+"z"))==k+"z" for k in valid_heads)
    common=set.intersection(*uniques.values())
    return {"source_internal_version":form["VERSION"],"docs_internal_version":re.search(r"\((v[\d.]+)\)",paper.splitlines()[0])[1],
            "worked_examples":samples,"legible_spelling_controls":len(valid_heads),"held_faces":len(held),
            "shared_green_head_location_and_spelling_split":len(common),"transcriptions":per}

def slots(db):
    con=sqlite3.connect(":memory:")
    con.deserialize(db)
    con.execute("pragma trusted_schema=off")
    con.execute("pragma query_only=on")
    available={r[1] for r in con.execute("pragma table_info(tokens)")}
    q="token_id,folio,line_no,position,eva,decoded_v17,paragraph"
    q+=",decoded_v20" if "decoded_v20" in available else ""
    return list(con.execute(f"select {q} from tokens order by token_id"))

def convolve(a,b):
    c=Counter()
    for j,w in a.items():
        for k,t in b.items():
            c[j+k]+=w*t
    return c

def shift_div(poly,k):
    # Density generating function divided by 1-q^k via formal power series.
    out=[]
    for j,v in enumerate(poly):
        out.append(v+(out[j-k] if j>=k else 0))
    return out

def inversion_poly(values):
    # q-multinomial via quotient of generating factors, independently
    # reconstructed from counts and bounded at the theoretical degree.
    counts=list(Counter(values).values())
    deg=comb(len(values),2)-sum(comb(c,2) for c in counts)
    p=[1]+[0]*deg
    for k in range(1,len(values)+1):
        p=[v-(p[j-k] if j>=k else 0)for j,v in enumerate(p)]
    for c in counts:
        for k in range(1,c+1):
            p=shift_div(p,k)
    assert sum(p)==factorial(len(values))//prod(factorial(c) for c in counts)
    assert min(p)>=0 and p==p[::-1]
    return p

def block_inversions(blocks):
    # Factor internal inversions out; append on the left and tally how many
    # times each smaller-vs-larger inversion pattern can occur.
    n=len(blocks)
    q=[[sum(x>y for x in a for y in b)for b in blocks]for a in blocks]
    di=[Counter({0:1})]
    for used in range(1,1<<n):
        c=Counter()
        b=used
        while b:
            start=b&-b
            b-=start
            j=start.bit_length()-1
            rest=used^start
            add=sum(q[j][k]for k in range(n)if rest>>k&1)
            for d,w in di[rest].items():
                c[d+add]+=w
        di.append(c)
    inside=sum(x>y for b in blocks for x,y in combinations(b,2))
    out={d+inside:w for d,w in di[-1].items()}
    assert sum(out.values())==factorial(n)
    return out

def basra(root, source):
    pack=root/"round30-basra"
    static={}
    for row in (pack/"sources.txt").read_text().splitlines():
        kind,name,h,_=row.split()
        if kind=="core" and name in ("m30kb2.zip","m30kb4.zip","m30paper7.md","m30manifest7.md"):
            static[name]=obtain(source/name,h)
    with zipfile.ZipFile(source/"m30kb2.zip")as z2,zipfile.ZipFile(source/"m30kb4.zip")as z4:
        old=z2.read("translation/voynich_v17_corpus.db")
        archive=z4.read("translation/voynich_v20_corpus.db")
        r2,r4=slots(old),slots(archive)
        assert len(r2)==len(r4)==36633 and r2==[r[:7] for r in r4]
        assert len({r[0]for r in r4})==len(r4)
        assert not [p for p in z4.namelist() if p.endswith("_decoder.py")]
        selected=json.loads(z4.read("supplementary/BM_FORMULA_MATCHES_V25.json"))
        ocr=z2.read("references/medical_corpus/bhesajja_manjusa_reocr.txt").decode().split("\n")
    by_short=defaultdict(list)
    for r in r4:
        by_short[r[1:4]].append(r)
    short_conflicts={k:v for k,v in by_short.items()if len(v)>1}
    assert (len(by_short),len(short_conflicts))==(34893,1157)
    assert sum(len({r[4]for r in v})>1 for v in short_conflicts.values())==1154
    assert len({(r[1],r[6],r[2],r[3])for r in r4})==len(r4)
    collision_examples={}
    for face,line in [("f42v",15),("f68r3",1),("f113r",1),("f113r",2),("f112v",45),("f75r",44)]:
        rr=[r for r in r4 if r[1:3]==(face,line)]
        collision_examples[face+"."+str(line)]=dict(Counter(r[6]for r in rr))
        if face not in ("f42v","f68r3"):
            assert len({r[3]for r in rr})==len(rr) and all(r[6]=="P"for r in rr)
    current=re.search(r"DB SHA256:\*\*\s*([a-f0-9]{64})",static["m30manifest7.md"].decode())[1]
    assert current!=sha(archive)
    full={r[:4]:r[4:]for r in r4}
    raw_sena=[r for r in selected if "sena" in r["hits"]]
    normalize=lambda s:unicodedata.normalize("NFC",s).casefold()
    bmtokens=[re.findall(r"[^\W_]+",normalize(r["bm_text"]))for r in raw_sena]
    whole=sum("sena" in w for w in bmtokens)
    start=sum(any(w.startswith("sena")for w in b)for b in bmtokens)
    top=[r for r in selected if r["score"]==4]
    keys=[(r["voynich"],r["bm_text"].strip())for r in selected]
    revised=Counter(r["score"]-int("sena" in r["hits"] and not re.search(r"\bsena\b",normalize(r["bm_text"])))for r in selected)
    assert (len(selected),len(top),len(raw_sena),whole,start,len(set(keys)))==(100,4,70,0,0,62)
    assert revised=={2:66,3:34}
    assert len({x[0] for x in keys})==43 and len({x[1] for x in keys})==24
    assert len({r["bm_text"].strip()for r in top})==1
    assert sum(any(w.endswith("ittiphalarasena")for w in b)for b in bmtokens)==60
    ov2_bytes = sha(old)
    v7_numbered = sha(archive)
    assert sum(r[5]!=r[7]for r in r4)==5973 and not any(r[5]=="pesaca" and r[1:4]!=("f113r",1,0)for r in r4)
    assert sum(r[5]=="pesaca"for r in r4)==1
    form=next((r[4],r[5],r[7])for r in r4 if r[1:4]==("f113r",1,7))
    assert form==("lkchy","laga","naga")
    pos5=Counter(r[7] for r in r4 if r[5]=="laga")
    assert sum(pos5.values())==69 and pos5["naga"]==66
    # Exact verify sequence and ranks from the pinned paper itself (V7 table).
    opts={}
    for line in static["m30paper7.md"].decode().splitlines()[858:882]:
        cols=line.split("|")
        if len(cols)<6 or not cols[1].strip().isdecimal():
            continue
        f=cols[2].strip()
        ch=re.search(r"^BM Ch\.(\d+)(?:[/-](\d+))?",cols[5].strip())
        opts[f]=tuple(int(x)for x in ch.groups()if x) if ch else (None,)
    assert len(opts)==23 and len([c for c in opts.values()if c!=(None,)])==20
    assert list(opts)==sorted(opts,key=lambda a:(int(a[1:-1]),a[-1]))
    rows=[]
    fixed=json.loads((pack/"order.json").read_text())
    for j,values in enumerate(product(*opts.values())):
        seq=[x for x in values if x]
        by_leaf=defaultdict(list)
        for k,v in zip(opts,values):
            by_leaf[k[:-1]].extend([v] if v else [])
        assert len(by_leaf)==12
        u=sum(a>b for a,b in combinations(seq,2))
        c=sum(a<b for a,b in combinations(seq,2))
        f=inversion_poly(seq)
        bp=block_inversions(list(by_leaf.values()))
        ug=[sum(f[:u+1]),sum(f)]
        bl=[sum(n for t,n in bp.items() if t<=u),sum(bp.values())]
        assert (c,u,ug,bl)==(fixed[j]["C"],fixed[j]["D"],fixed[j]["ungrouped"][:2],fixed[j]["physical_blocks"][:2])
        rows.append({"choices":{f:v for f,v in zip(opts,values) if len(opts[f])>1},"C":c,"D":u,
                     "ungrouped":ug,"block":bl})
    assert len(rows)==8
    assert all(
        re.fullmatch(r"P\d*", "/".join(r[6]for r in r4 if r[1:4]==(f,1,0)))for f in opts
    )
    cosmo_preview=[a["words"]for a in top if a["voynich"]=="f68r3 COSMO L1"]
    cosmo_groups=defaultdict(list)
    for r in r4:
        if r[1:3]==("f68r3",1):
            cosmo_groups[r[6]].append(r[7])
    prefix_groups=[p for p,w in cosmo_groups.items()if all(" ".join(w).startswith(s)for s in cosmo_preview)]
    assert prefix_groups==["C1"]
    def pdf_page(index):
        return "".join(ocr[:index-1]).split("=== VOLUME 2")[-1].count("\f")+1
    # Split by LF, not str.splitlines; page breaks inside the OCR are form feeds.
    assert [pdf_page(x)for x in (40285,44808,44951)]==[188,253,255]
    assert "sena" in ocr[40285-1].lower() and not re.search(r"\bsena\b",ocr[40285-1].lower())
    return {"v2_db_sha":ov2_bytes,"old_release_db_sha":v7_numbered,"v7_manifest_named_db_sha_unavailable":current,
            "equal_archive_rows_v17":len(full),"v20_not_v17":5973,
            "archive_partial_locus_unique":len(by_short),"archive_partial_locus_conflicts":len(short_conflicts),
            "archive_full_locus_unique":len(r4),"archive_partial_locus_different_EVA":1154,
            "archive_paragraph_groups_locus":collision_examples,
            "v25_top_cosmo_preview_prefix_matches_only_group":prefix_groups,
            "v7_main_sample_and_openers_locus_collision_free":len(opts),"old_v17_pesaca_unique_at_f113r_1_1":True,
            "f113r_1_8_EVA_v17_v20":list(form),"old_laga_to_naga":[66,sum(pos5.values())],
            "selected_v25":{"nominal":len(selected),"unique_vms_display_label_bm_text_pair":len(set(keys)),"top_count":len(top),
                            "top_distinct_bm_text":1,"sena_hit_rows":len(raw_sena),"whole_sena":whole,
                            "beginning_sena":start,"sena_same_tail":60,"remove_nonword_sena_hist":revised},
            "ocr_to_pdf_1_based":{"40285":188,"44808":253,"44951":255}, "chapter_order":rows}

def dataset_mss(slov):
    groups=defaultdict(list)
    for name in ("IT2a-n.txt","VT0e-n.txt","ZL3b-n.txt"):
        for line in obtain(slov/name,FIXED_IVT[name]).decode("latin1").splitlines():
            if not (start:=MARK.fullmatch(line)) or not (loc:=P0.fullmatch(start[1])):
                continue
            fol=int(loc[2])
            if fol in (1,3,35,58,78,112):
                continue
            group="main" if 103<=fol<=116 else "other"
            label=loc[1]+"."+loc[3]
            for segment in start[2].split("<->"):
                clean=re.sub(r"<[%$]>|<![^>]*>|<@[^>]*>","",segment)
                clean=re.sub(r"\[[^]]*\]|<[^>]*>|@\d+;","?",clean)
                clean=clean.translate({ord("{"):None,ord("}"):None,ord(","):"? ?"})
                words=re.sub("[^a-z.? ]","?",clean.replace("."," ")).split()
                groups[(name,group)].append((loc[1],label,words))
    return groups

def dataset_tei(slov):
    obtain(slov/"goo.zip","670f69b58a56ac4e9dbbd1b0117d833eb86bb5563487bfae6a199c1e5d9526d4")
    with zipfile.ZipFile(slov/"goo.zip")as f:
        for p in sorted(n for n in f.namelist()if "/pages/" in n and n.endswith(".xml")):
            root=ET.fromstring(f.read(p))
            key=root.get("{http://www.w3.org/XML/1998/namespace}id").split(".pb.")[0]
            year=int(key.split("-")[-1])
            for s in root.iterfind(".//{*}s"):
                out=[]
                for el in s:
                    local=el.tag.split("}")[-1]
                    if local=="w":
                        out.append((el.text or "").lower())
                    elif local=="choice":
                        out.extend((e.text or "").lower() for e in el.findall("./{*}reg/{*}w"))
                yield key,year,out

def finite_tail(groups):
    polynomial={0:1}
    total=1
    for (m,N),(a,B) in groups:
        # m target hits amongst N occurrences, a control hits amongst B.
        # Condition on m+a qualifying positions and N target labels.
        nh=m+a
        window={j:comb(nh,j)*comb(N+B-nh,N-j)
                for j in range(max(0,nh-B),min(N,nh)+1)}
        polynomial=convolve(polynomial,window)
        total*=comb(N+B,N)
    assert sum(polynomial.values())==total
    return {j:Fraction(sum(n for k,n in polynomial.items() if k>=j),total)
            for j in sorted(polynomial)}

def count_around(rows,pivots,near):
    groups=defaultdict(lambda:[[0,0],[0,0]])
    for k,_,seq in rows:
        ix=[i for i,w in enumerate(seq)if w in near]
        for j,w in enumerate(seq):
            if w not in pivots:
                continue
            cell=groups[k][pivots.index(w)]
            cell[1]+=1
            cell[0]+=any(0<abs(i-j)<=3 for i in ix)
    result=[[sum(pair[c][i]for pair in groups.values())for i in (0,1)]for c in (0,1)]
    dist=finite_tail(groups.values())
    return {"counts":result,"p_plus":float(dist[result[0][0]]),
            "finite_tail_ratio_if_max3":{j:str(w)for j,w in dist.items()}if max(dist)<=3 else None}

def slovene(sources):
    ms=dataset_mss(sources)
    hist=list(dataset_tei(sources))
    assert len(hist)==22065 and len({w for w,y,s in hist})==89
    assert sum(len(s)for w,y,s in hist)==293919
    assert sum(len(s)for w,y,s in hist if y>=1800)==256529
    aux=('saiin','seiin','sy','ye','shoiin','sho','shos','shy')
    control=('sam','sem','si','je','bom','bo','boš','bi')
    full=count_around(hist,("dal","dam"),control)
    early=count_around([x for x in hist if x[1]<=1695],("dal","dam"),control)
    assert full["counts"]==[[95,133],[2,22]] and early["counts"]==[[6,7],[0,2]]
    t={}
    for (version,part),rows in sorted(ms.items()):
        t[version+"/" + part]=count_around(rows,("dal","daiin"),aux)
    exp={"IT2a-n.txt/main":[[0,26],[3,116]],"IT2a-n.txt/other":[[4,156],[36,643]],
         "VT0e-n.txt/main":[[0,26],[3,116]],"VT0e-n.txt/other":[[6,156],[46,644]],
         "ZL3b-n.txt/main":[[0,18],[3,104]],"ZL3b-n.txt/other":[[3,124],[28,584]]}
    assert {k:v["counts"]for k,v in t.items()}==exp
    IT=ms["IT2a-n.txt","main"]
    per_aux=Counter(w for _,_,words in IT for w in words if w in aux)
    assert sum(len(w)for _,_,w in IT)==9854 and sum(per_aux.values())==50
    on=[(l,len(words),words.index("saiin")+1,words.index("dal")+1)
        for _,l,words in ms["IT2a-n.txt","other"] if "saiin"in words and "dal"in words]
    assert [(l,n)for l,n,_,_ in on]==[("f39r.12",10),("f77v.25",9),("f89r1.15",8),("f89v1.18",10),("f94r.6",10)]
    assert [l for l,n,a,b in on if abs(a-b)==1]==["f77v.25"]
    p=1-prod(Fraction(n-2,n)for _,n,_,_ in on)
    directed=1-prod(Fraction(n-1,n)for _,n,_,_ in on)
    assert p==Fraction(263,375) and directed==Fraction(433,1000)
    return {"historical":full,"years_1584_1695":early,"near_written_forms_IT_main":dict(per_aux),
            "groups":t,"other_IT_co_presence_rows":on,"other_IT_adjacent_null_either":str(p),
            "other_IT_adjacent_null_directed":str(directed)}

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("research","safar_source","basra_source","slovene_source"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps({"integrity":integrity(a.research),"safar":safar(a.research,a.safar_source),
                      "basra":basra(a.research,a.basra_source),"slovene":slovene(a.slovene_source)},
                     indent=2,sort_keys=True,ensure_ascii=False))
