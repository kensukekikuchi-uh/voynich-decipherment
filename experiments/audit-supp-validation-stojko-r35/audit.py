"""Independent R35 replay; no translation, new target, or modification of either round."""
from pathlib import Path
from hashlib import file_digest
from collections import Counter, defaultdict
from html.parser import HTMLParser
import itertools, json, math, random, re, subprocess, sys
import lxml.html

B,A,C=map(Path,sys.argv[1:4]); C=C.resolve()
R=B/"round35-stojko16"; OLD=B/"round34-stojko"
F=("ZL3b-n.txt","structure/IT2a-n.txt","calendar/RF1b-er.txt")
FIG="71e8d5e3ff8fef83a4a53e1102019c84c7c081b4a42c9799abe03ef7d6af25e4"
def sha(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()
assert sha(R/"SHA256SUMS")=="6debf741fdde4660dd0bdb7c4a62d4578af33aed8fd233c814a45b9d3012d674"
assert sha(R/"LOCK")=="5b15989f8efd4f6780056c6a0cce7f6062ccb904763d6a8c4eef581c4d38bcad"
assert sha(OLD/"SHA256SUMS")=="640a2767ce90001520c3e31c6d714bcf26624991ac2f2465786a7a69bd3def60"
def verify(p,base):
    for row in (p/base).read_text().splitlines():
        h,name=row.split()
        if name.startswith("../lstrong/"):q=A/Path(name).name
        elif name.startswith("../round34-stojko/"):q=OLD/Path(name).name
        elif name in F:q=B/name
        else:q=p/name
        assert sha(q)==h,(p,base,name)
for D in (R,OLD):
    for L in ("SHA256SUMS","LOCK"):verify(D,L)
assert sha(A/"f15v-rows.jpg")==FIG
orig,shf,ext=[json.loads((R/i).read_text()) for i in ("result.json","shuffle.json","extra.json")]

def english(p):
    doc=lxml.html.fromstring(p.read_bytes())
    # Extract numbered paragraphs (not the global text-node stream).
    sect=[e for e in doc.xpath("//p") if re.fullmatch(r'\s*Page 16L\s*',e.text_content())]
    assert len(sect)==1
    box=sect[0].getparent()
    qs=[" ".join(e.text_content().split()) for e in box if e.tag=="p"]
    rows=[re.fullmatch(r"(\d+)\.\s*(.+)",q).groups() for q in qs if re.match(r"\d+\.",q)]
    assert [int(n) for n,_ in rows]==list(range(1,13))
    return [s for _,s in rows]
def ukrain(p):
    doc=lxml.html.fromstring(p.read_bytes())
    exact=[s for s in doc.xpath("//text()") if "сторінки (16L)" in s]
    assert len(exact)==1
    box=exact[0].getparent()
    while len([z for z in box.iter("br") if re.match(r"\s*\d+\.",z.tail or "")])<7:box=box.getparent()
    qs=[re.fullmatch(r"\s*(\d+)\.\s*(.*?)\s*", " ".join((z.tail or "").split())).groups()
        for z in box.iter("br") if re.match(r"\s*\d+\.",z.tail or "")]
    assert [int(n) for n,_ in qs]==list(range(1,8))
    return [s for _,s in qs]
def found(rows,w):
    s=re.compile(r"(?<!\w)"+re.escape(w)+r"(?!\w)",re.I)
    return {i:[m.start() for m in s.finditer(t)] for i,t in enumerate(rows,1) if s.search(t)}
E=english(A/"v-translated-2.html")
U=ukrain(A/"zcrit.html")
Sa=found(E,"Sust"); Sb=found(E,"Eye of God")
assert list(Sa)==[5,8] and list(Sb)==[3,8,11] and Sa[8][0]<Sb[8][0]
assert list(found(E,"God's Eye"))==[2] and 12 in found(E,"Eye") and 12 not in Sb
assert list(found(U,"Суст"))==[5] and list(found(U,"Око Боже"))==[3] and list(found(U,"Бозі Око"))==[2]
mp=dict(zip("ВЛКХ","oldd"))
PW=["".join(mp.get(x,"") for x in s.upper()) for s in U]
assert sum(map(len,PW))==31 and PW==orig["projected"]

class Steps(HTMLParser):
    def __init__(self,f):
        super().__init__()
        self.ol=[];self.iol=False
        self.feed(f.read_bytes().decode("cp1251"))
    def handle_starttag(self,t,attrs):
        if t=="ol": self.ol.append([]);self.iol=True
        if t=="li" and self.iol:self.ol[-1].append([])
    def handle_endtag(self,t):
        if t=="ol":self.iol=False
    def handle_data(self,d):
        if self.iol and self.ol[-1]:self.ol[-1][-1].append(d)
base=Steps(A/"att2.html").ol
def skeleton(s):
    return ''.join(x for x in s.upper() if x in "БВГҐДЖЗЙКЛМНПРСТФХЦЧШЩ")
cal=[[[skeleton(' '.join(q)).count(w) for w in ("ССТ","КБЖ")] for q in seq] for seq in base[1:3]]
assert cal[0]==orig["calibration_consonants"] and len(cal[0])==len(cal[1])==6
assert [i for i,q in enumerate(base[2],1) if found([" ".join(q)],"Суст")]==[1,3]

def iv(p):
    by=defaultdict(list)
    for ln in p.read_text("latin1").splitlines():
        head,sep,text=ln.partition(">")
        if not sep or not head.endswith("P0") or not re.match(r"<f\d+[rv]\d*\.",head):continue
        a,_,t=head[1:].partition(",")
        f,_,idx=a.partition(".")
        pre=re.sub(r"\[([^\]]+)\]",lambda m:m[1].split(":",1)[0],text)
        serial=re.sub(r"<[^>]*>|@[0-9]+;","",pre)
        local=re.sub(r"<[^>]*>|@[0-9]+;"," ",pre)
        groups=re.findall("[a-z]+",local)
        by[f].append((idx,groups,"".join(k for k in serial if "a"<=k<="z"),
                      "".join(k for k in serial if k in "dlo")))
    return dict(by)
tr={f:iv(B/f) for f in F}
def locate(groups):
    o=0;ya=[];db=[]
    for g in groups:
        ya.extend(o+m.start() for m in re.finditer("yt",g))
        db.extend(o+m.start() for m in re.finditer("daii",g))
        o+=len(g)+1
    return bool(ya),bool(db),any(a<b for a in ya for b in db),len(ya),len(db)
def flags(c,a,b,q1,q2):
    return c[a][0],c[b][0],c[b][1],c[q1][1],c[q2][1],c[b][2]
def hits(c):
    v=flags(c,4,7,2,10)
    return sum(v[:5]),v[5]
def control(c):
    sig=Counter();solutions=[]
    for i in range(12):
        for k in range(12):
            if i==k:continue
            rem=set(range(12))-{i,k}
            for a,b in itertools.combinations(sorted(rem),2):
                vals=flags(c,i,k,a,b)
                sig[sum(vals[:5]),vals[5]]+=1
                if all(vals):solutions.append([i+1,k+1,a+1,b+1])
    assert sum(sig.values())==12*11*math.comb(10,2)==5940
    return sig,solutions
def boards(f,loose):
    by=tr[f]
    merged={p:[locate([all_s] if loose else gs) for _,gs,all_s,_ in row] for p,row in by.items()}
    cal=merged["f5v"]
    assert [[x[3],x[4],int(x[2])] for x in cal]==orig[("across_gaps" if loose else "primary")][f]["f5v_presence_and_counts"]
    c={p:r for p,r in merged.items() if len(r)>=12}
    vals={p:hits(x) for p,x in c.items()}
    rows={}
    for p in ("f15v","f16v"):
        z=c[p][:12]
        n,v=vals[p]
        hist,success=control(z)
        expected=orig[("across_gaps" if loose else "primary")][f][p]
        assert n==expected["n"] and v==expected["order"]
        assert len(success)==expected["permutation"]["all_and_order"]
        assert {str(k):v for k,v in hist.items()}==expected["permutation"]["breakdown"]
        rows[p]=dict(A_rows=[i for i,t in enumerate(z,1) if t[0]],
                     B_rows=[i for i,t in enumerate(z,1) if t[1]],
                     both_in_order=[i for i,t in enumerate(z,1) if t[2]],
                     fixed_hits=n,fixed_correct_order=v,
                     subset_of_5940_passing=success)
    exact={}
    for p,tt in by.items():
        at={i:locate([all_s] if loose else gs) for i,gs,all_s,_ in tt}
        if all(str(n) in at for n in range(1,13)):
            exact[p]=hits([at[str(n)] for n in range(1,13)])
    yes=[p for p,v in vals.items() if v==(5,True)]
    possible=[p for p,v in vals.items() if v[0]==5]
    assert len(vals)==129 and yes==["f15v"]
    assert len(exact)==99 and [k for k,x in exact.items() if x==(5,True)]==["f15v"]
    return dict(first_12_all=len(vals),all_other_first_12=len(vals)-1,
                passing_first_12=yes,first_12_passing_ignoring_order=possible,
                literal_1_to_12_all=len(exact),literal_1_to_12_passing=[k for k,v in exact.items() if v==(5,True)],
                sample_solutions=rows,calibration=[[x[3],x[4]] for x in cal])
 
def dp(a,b):
    v=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        w=[i]
        for j,y in enumerate(b,1):
            w.append(min(v[j]+1,w[-1]+1,v[j-1]+int(x!=y)))
        v=w
    return v[-1]
def projected_counts():
    # Replay fixed seed with same random draws but a separate ordinary C DP for the entire search.
    rng=random.Random(160716)
    samples=[''.join(PW)]
    for _ in range(999):
        parts=[]
        for old in PW:
            a=list(old);rng.shuffle(a);parts.extend(a)
        samples.append("".join(parts))
    proto=[f"6 188 {len(samples)}"]
    all_names={}
    for f,rows in tr.items():
        parts={p:"".join(q[3] for q in a[:7]) for p,a in rows.items() if len(a)>=7}
        names=sorted(parts);all_names[f]=names
        assert len(parts)==188
        for x in ["f15v","f16v"]:
            proto.extend(parts[n] or "-" for n in names)
            proto.append(str(names.index(x)))
            proto.extend(v or "-" for v in samples)
    raw=subprocess.run([str(C)],input="\n".join(proto),capture_output=True,text=True,check=True)
    rr=[list(map(int,l.split())) for l in raw.stdout.splitlines()]
    assert len(rr)==6000
    result={}
    for j,f in enumerate(F):
        names=all_names[f]
        z=rr[2000*j]
        z2=rr[2000*j+1000]
        rank=sorted((s,p) for p,s in zip(names,z[1:-1],strict=True))
        assert z[1:-1]==z2[1:-1] and [list(x) for x in rank[:6]]==orig["projection"][f]["best"]
        vals={}
        for k,name in enumerate(("f15v","f16v")):
            data=rr[2000*j+1000*k:2000*j+1000*k+1000]
            st=data[0][0]
            suf=[v[0] for v in data[1:]]
            assert Counter(suf)=={int(x):v for x,v in shf[f][name]["hist"].items()}
            assert Counter(v[1] for v in data[1:])=={int(x):v for x,v in shf[f]["best"]["hist"].items()}
            lines=[p[3] for p in tr[f][name][:7]]
            assert sum(dp(p,q)==0 for p,q in zip(PW,lines,strict=True))==orig["projection"][f][name]["equal_rows"]
            vals[name]=dict(distance=st,rank=1+sum(v<st for v,_ in rank),eligible=len(rank),
                            equality_on_lines=sum(p==q for p,q in zip(PW,lines)),
                            shuffled_named_hits=sum(v<=st for v in suf))
        vals["any"]={"best_distance":rank[0][0],"best_panels":[p for s,p in rank if s==rank[0][0]],
                     "best_cutoff_hits":sum(r[1]<=rank[0][0] for r in rr[2000*j+1:2000*j+1000]),
                     "with_same_cutoff_as_f15v_hits":sum(r[1]<=vals["f15v"]["distance"] for r in rr[2000*j+1:2000*j+1000])}
        result[f]=vals
    return result

def can_embed(x,q):
    # Greedy earliest positive embedding in the same known target row.
    k=0
    for h in q:
        if k<len(x) and x[k]==h:k+=1
    return k==len(x)
def exact7(f):
    target=[r[3] for r in tr[f]["f15v"][:7]]
    opts=[sorted({"".join(p) for p in itertools.permutations(x)}) for x in PW]
    N=math.prod(len(a) for a in opts)
    assert N==37800
    support=[sum(can_embed(a,b) for a in opts[k]) for k,b in enumerate(target)]
    joined=''.join(target)
    glob=sum(can_embed(''.join(x),joined) for x in itertools.product(*opts))
    ans=dict(N=N,distance_shortfall_pair=len(joined)-len(''.join(PW)),
             global_hit=glob,rowwise_joint=math.prod(support))
    for k in ('global_hit','rowwise_joint'):assert ans[k]==ext[f][k]
    assert all(can_embed(p,q) for p,q in zip(PW,target))
    return ans
a=boards(F[0],False)
b=a["sample_solutions"]["f15v"]["B_rows"]
broader=list(found(E,"Eye"))
out=dict(strict={f:boards(f,False) for f in F},loose={f:boards(f,True) for f in F},
         seven_row_projection=projected_counts(),postdeclared_7_line_permutations={f:exact7(f)for f in F},
         lexical_source={"Sust_lines":list(Sa),"Eye_of_God_lines":list(Sb),"both_order_8_is_A_before_B":Sa[8][0]<Sb[8][0],
                         "primary_literal_excess_f15v_B_lines":[i for i in b if i not in Sb],
                         "any_Eye_lexical_sensitivity_not_primary":broader,"broadening_to_any_Eye_still_missing":[i for i in broader if i not in b]},
         calibration_public_step_I_and_II_consonant_counts=cal)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
