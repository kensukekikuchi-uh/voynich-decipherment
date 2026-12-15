"""Read the frozen round's raw sources; independently recompute local and corpus checks.
Use: python -B audit.py VM_ROOT SOURCE_CACHE precompiled_audit_c
No candidate meaning or new folio transfer. Text outputs contain only aggregate evidence.
"""
from collections import Counter, defaultdict
from hashlib import file_digest
from html.parser import HTMLParser
from pathlib import Path
import itertools, json, random, re, subprocess, sys, unicodedata
import lxml.html
from PIL import Image

b,c,fast=map(Path,sys.argv[1:]); r=b/"round34-stojko"
def dig(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()
assert dig(r/"SHA256SUMS")=="640a2767ce90001520c3e31c6d714bcf26624991ac2f2465786a7a69bd3def60"
def lock(f,locate):
    n=0
    for l in (r/f).read_text().splitlines():
        h,p=l.split()
        assert dig(locate(p))==h,(f,p)
        n+=1
    return n
lock("SHA256SUMS",lambda p:r/p)
lock("PHASE",lambda p:r/p)
editions=("ZL3b-n.txt","structure/IT2a-n.txt","calendar/RF1b-er.txt")
lock("LOCK",lambda p: c/Path(p).name if p.startswith("../") else b/p if p in editions else r/p)
assert dig(c/"early2005.html")=="b61eac0e2dec01e16e8c3fcd7e1445bf85a24d0df5ff83885283746d849543fb"
a0,a1=[Image.open(c/f"ABC{i}.gif").convert("RGB") for i in (1,2)]
assert a0.size==a1.size and a0.tobytes()==a1.tobytes()

class ReadLists(HTMLParser):
    def __init__(self,p):
        super().__init__()
        self.lists=[];self.depth=0
        self.feed(p.read_bytes().decode("cp1251"))
        assert not self.depth and len(self.lists)==6
    def handle_starttag(self,tag,attrs):
        if tag=="ol":
            self.depth+=1
            assert self.depth==1
            self.lists.append([])
        elif self.depth and tag=="li":
            self.lists[-1].append([])
    def handle_endtag(self,tag):
        if tag=="ol":self.depth-=1
    def handle_data(self,s):
        if self.depth and self.lists[-1]:
            self.lists[-1][-1].append(s)
    def stable(self):
        out=[[" ".join(" ".join(row).split()) for row in ls] for ls in self.lists[1:3]]
        assert [len(x) for x in out]==[6,6]
        return out

V=set("АЕЄИІЇОУЮЯ")
signt={ord("В"):"o",ord("Л"):"l",ord("К"):"d",ord("Х"):"d"}
def project(s):
    return "".join(signt.get(ord(x),"") for x in s.upper())
def consonants(s,case=True,keep_signs=False):
    return ''.join(x.upper() for x in s if
                   (case or x.isupper()) and "CYRILLIC" in unicodedata.name(x,"")
                   and x.isalpha() and x.upper() not in V | (set() if keep_signs else set("ЬЪ")))
def add_only(a,z):
    itr=iter(z)
    return all(k in itr for k in a)
def signed(a,z):
    q=Counter(z);q.subtract(a)
    return {k:v for k,v in sorted(q.items()) if v}
def dp(a,z):
    row=list(range(len(z)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(z,1):
            new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
I,II=ReadLists(c/"att2.html").stable()
assert [I,II]==ReadLists(c/"early2005.html").stable()
clean=[[consonants(x) for x in grp] for grp in [I,II]]
cases=[]
for n,(a,z,raw,ex) in enumerate(zip(*clean,I,II),1):
    row=dict(n=n,length=[len(a),len(z)],distance=dp(a,z),
             literal_vowel_only_consonants_preserved=a==z,
             consonants_preserved_after_dropping_all_lower=consonants(raw,case=False)==consonants(ex,case=False),
             possible_by_insertion_of_even_arbitrary_consonants=add_only(a,z),
             three_shape_order_equal=project(raw)==project(ex),
             added_uppercase_vowels=[v for v in sorted(Counter(ex)-Counter(raw)) if v in V],
             signed_consonant_multiset=signed(a,z))
    if n in (2,3):
        row["positions_16_through_19_case_neutral"]=[a[15:19],z[15:19]]
        if n==3:assert a[:15]==z[:15] and a[19:]==z[19:]
    cases.append(row)
assert [(d["n"],d["distance"]) for d in cases if d["distance"]]==[(2,1),(3,2)]
assert not cases[2]["possible_by_insertion_of_even_arbitrary_consonants"]
assert all(d["three_shape_order_equal"] for d in cases)
all_a,all_z=map("".join,clean)
step=dict(part="Interpreted in publication order before any sentence-resegmentation",
          fixed_versions_same_lines=True,counts=[len(all_a),len(all_z)],
          strict_match_rows=sum(q["literal_vowel_only_consonants_preserved"] for q in cases),
          three_shape_counts=[len(project("".join(x))) for x in (I,II)],
          distance=dp(all_a,all_z),signed_consonant_multiset=signed(all_a,all_z),
          all_rows_concatenated_possible_by_insertion=add_only(all_a,all_z),
          rows=cases)
assert (len(all_a),len(all_z),dp(all_a,all_z))==(217,218,3)
assert step["signed_consonant_multiset"]=={"Б":-1,"Ж":1,"С":1}

def find_wiki_rows(p):
    doc=lxml.html.fromstring(p.read_bytes())
    dom=doc.xpath("//*[contains(concat(' ',normalize-space(@class),' '),' mw-parser-output ')]")[0]
    collecting=False; text=[]
    for e in dom:
        if not isinstance(e.tag,str):
            continue
        s=e.text_content().strip()
        if s.startswith("18R in Ukrainian"):
            collecting=True
            if e.tag=="pre":continue
            s=re.sub(r"^.*?(?=\b1\.)","",s,flags=re.S)
        elif s.startswith("18R in English"):
            break
        if collecting:text.append(s)
    q="\n".join(text)
    rows=re.findall(r"^\s*(\d{1,2})\.\s*(\S[^\r\n]*)",q,flags=re.M)
    assert [int(n) for n,_ in rows]==list(range(1,15))
    return [s for n,s in rows]
W,W2=[find_wiki_rows(c/n) for n in ("wk04.html","stojko.html")]
assert [project(x) for x in W]==[project(x) for x in W2]
assert [consonants(x) for x in W]==[consonants(x) for x in W2]
assert W[13] and not project(W[13])

def ivtxt(p):
    by=defaultdict(list); pc={}
    options=defaultdict(list)
    for row in p.read_text(encoding='latin-1').splitlines():
        header,mark,content=row.partition(">")
        if not mark or not header.startswith("<f") or "," not in header:continue
        filetag,typ=header[1:].split(",",1)
        page,_,index=filetag.partition(".")
        if not page or not index or typ[-2:] not in ("P0","Pc"):continue
        z=re.sub(r"<[^>]*>","",content.strip())
        z=z.replace("{","").replace("}","")
        def keep(s):return "".join(x for x in s if x in "dlo")
        base=keep(re.sub(r"\[([^\]:]+):[^\]]+\]",r"\1",z))
        if typ[-2:]=="Pc":
            if page=="f18r":pc[index]=base
            continue
        by[page].append((index,base))
        if page in {"f5v","f18r"}:
            branches=itertools.product(*[
                ["","d","l","o"] if s.startswith("@") else
                [keep(x) for x in s[1:-1].split(":")] if s.startswith("[") else [keep(s)]
                for s in re.split(r"(@[0-9]+;|\[[^\]]+\])",z)])
            options[page].append(sorted({"".join(xs) for xs in branches}))
    return by,pc,options
trans={e:ivtxt(b/e) for e in editions}
assert all((len(rows),pc)==(203,{"14":""}) for rows,pc,o in trans.values())
positive={}
inverse=str.maketrans({"o":"В","l":"Л","d":"К"})
for e,(pages,_,_) in trans.items():
    strings=["".join(v for _,v in entries) for entries in pages.values()]
    counts=Counter(strings)
    assert all(project(s.translate(inverse))==s for s in strings)
    positive[e]=sum(len(s)>=30 and counts[s]==1 for s in strings)
assert set(positive.values())=={202}
base=json.loads((r/"report.json").read_text())
null=json.loads((r/"null.json").read_text())
assert (null["seed"],null["replicates"])==(181805,999)
def hist(x):return Counter(x)
def hlow(a,z):
    aa,zz=hist(a),hist(z)
    return max(sum((aa-zz).values()),sum((zz-aa).values()))
results={}
for target,raw in zip(("f5v","f18r"),(I,W),strict=True):
    paths=[project(x) for x in raw]
    score=[]
    for e,(p,pc,opts) in trans.items():
        v={f:"".join(s for n,s in group) for f,group in p.items()}
        score.append((e,v))
    seq="".join(paths)
    def safe(s):return s or "-"
    rng=random.Random(181805);samples=[seq]
    for _ in range(999):
        one=[]
        for path in paths:
            items=list(path)
            rng.shuffle(items)
            one.extend(items)
        samples.append("".join(one))
    argv=[f"3 203 {len(samples)}"]
    refs=[]
    for e,v in score:
        names=sorted(v);refs.append(names)
        argv.extend(map(safe,(v[f] for f in names)))
        argv.append(str(names.index(target)))
        argv.extend(map(safe,samples))
    res=subprocess.run([str(fast.resolve())],input="\n".join(argv),text=True,capture_output=True,check=True)
    tt=[list(map(int,l.split())) for l in res.stdout.splitlines()]
    assert len(tt)==3000
    flat={}; results[target]=flat
    for j,((e,v),names) in enumerate(zip(score,refs)):
        af,*aa,best=tt[1000*j]; results_list=tt[1000*j+1:1000*(j+1)]
        assert len(aa)==203 and len(results_list)==999
        observations=dict(zip(names,aa)); named=observations[target]
        ranking=sorted((d,f) for f,d in observations.items())
        lows={f:hlow(seq,s) for f,s in v.items()}
        actual_bounds=sorted(lows.values())
        actual_rank=1+sum(x<lows[target] for x in actual_bounds)
        equal_count=sum(x==lows[target] for x in actual_bounds)
        pct={}
        for k,key in enumerate(("named","any")):
            Z=sorted(l[k] for l in results_list)
            border=[af,best][k]
            expect=null["controls"][target][e][key]
            assert border==expect["distance"]
            assert hist(Z)=={int(x):y for x,y in expect["null_hist"].items()}
            hits=sum(x<=border for x in Z)
            pct[key]=dict(distance=border,shuffle_min_med_max=[Z[0],Z[999//2], Z[-1]],hits=hits)
        lines=trans[e][0][target]
        matches=sum(a==z for a,(i,z) in zip(paths,lines))
        assert [list(t) for t in ranking[:5]]==base["score"][e][target]["best"]
        assert base["score"][e][target][target]["per_line_equal"]==matches
        flat[e]=dict(proposed_shape_count=len(seq),named_shape_count=len(v[target]),named=named,rank=ranking[0][1],
                    second_best=ranking[1][0],named_best_ties=[f for d,f in ranking if d==best],
                    matched_lines=matches,paired_lines=len(lines),replayed_shuffle=pct,
                    unordered_shape_count_control={"named_lower_bound_ed":lows[target],"rank":actual_rank,
                        "tied":equal_count,"best_distance":actual_bounds[0],"best_panels":[f for f in names if lows[f]==actual_bounds[0]]})
        if target=="f18r":
            alt=sorted(observations.values())
            flat[e]["f19r_negative_locus_sensitivity"]=[observations["f19r"],1+sum(x<observations["f19r"] for x in alt)]
        if e==editions[0]:
            opts=trans[e][2][target]
            arr=list(itertools.product(*opts))
            ab=min(dp(seq,"".join(v)) for v in arr)
            flat[e]["metadata_unit_combination_global_lower"]=[len(arr),ab]
            assert [len(arr),ab]==([1,4] if target=="f5v" else [26,6])
out=dict(frozen_run_sha256=dig(r/"SHA256SUMS"),step_comparison=step,
         wiki={"two_versions_consonants_equal":True,"two_versions_sign_projection_equal":True,"rows":len(W),
               "physical_P0_rows_18r":13,"physical_Pc_rows_18r":1,"Pc_vs_Wiki_last_row_projection":[0,0]},
         panel_test=results,mechanical_long_unique_counts=positive)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
