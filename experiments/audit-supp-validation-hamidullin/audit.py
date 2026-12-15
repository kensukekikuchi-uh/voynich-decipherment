"""Independent replay plus checks; use existing SHA-pinned cache, write no originals.
Usage: python -B audit.py <round38-hamidullin> <cached-inputs-dir> <fresh-web-witness.json>
Argument 3 is a verbatim-token JSON recreated by the auditor from the author's Web rendition.
"""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,unicodedata

bundle,D,W=map(lambda v:Path(v).resolve(),sys.argv[1:])
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
fixed="31c0d81ea66900e1391628d843dbefda59bff1da40d0f938d473861e7dabe6da"
assert sha(bundle/"SHA256SUMS")==fixed
def verify(path, directory):
    rows=[l.split() for l in path.read_text().splitlines() if l.strip()]
    for h,n in rows: assert sha(directory/n)==h,n
    return len(rows)
files=verify(bundle/"SHA256SUMS",bundle)
locked=verify(bundle/"LOCK",bundle)
rows=[l.split() for l in (bundle/"sources.txt").read_text().splitlines() if l.strip()]
for kind,n,h,_ in rows:
    assert sha(D/n)==h,n
print("source manifest files, pre-plan locks, outside inputs:",files,locked,len(rows))
cached={l[1]:l[2] for l in rows}
def replay(*args):
    return subprocess.check_output([sys.executable,"-B",args[0],*args[1:]],cwd=bundle,env=os.environ|{"VOY_MARG_DATA":str(D)})
assert replay("author.py",str(W))==(bundle/"witness.json").read_bytes()
assert replay("probe.py")==(bundle/"score.json").read_bytes()
assert replay("latin.py")==(bundle/"latin.json").read_bytes()
authors=json.loads(W.read_text())
print("fresh author Web view: x/y source digests and target positions match frozen witness")
for f,v in authors.items():
    assert len(v["x"])==len(v["y"])
    d=Counter((a,b.casefold()) for a,b in zip(v["x"],v["y"]) if a in ("daiin","dain"))
    print(f,len(v["x"]),sorted((a,b,n) for (a,b),n in d.items()))
print("fixed replay: score.json and latin.json byte-identical")

def edit(file):
    # Separate parser, drop duplicate IDs and keep ambiguous comma (not a word boundary).
    result=defaultdict(list)
    for line in (D/file).read_text("latin1").splitlines():
        token,_,body=line.partition(">")
        if "," not in token or not re.fullmatch(r"<f[0-9]+[rv][0-9]*\.[0-9]+",token.split(",")[0]):
            continue
        name=token.split(",")[0][1:]
        stripped=re.sub(r"<[%$]>","",body.partition("<!")[0].strip())
        result[name].append(stripped)
    return {k:v[0] for k,v in result.items() if len(v)==1}

names={"ZL":"ZL3b-n.txt","IT":"IT2a-n.txt","VT":"VT0e-n.txt","RF":"RF1b-e.txt"}
ed={k:edit(v) for k,v in names.items()}
extra="GC2a-n.txt"
extra_sha="b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"
with_gc=(D/extra).is_file()
if with_gc:
    assert sha(D/extra)==extra_sha
    ed["GC(native v101)"]=edit(extra)
focus={"f36r.3":(2,3),"f37r.6":(-1,),"f37r.7":(-1,),"f37r.9":(-1,),"f37r.11":(-2,-1),"f42r.17":(-3,)}
print("fixed locus shape tokens (comma stays ambiguous; GC only native, auxiliary):")
for k,ix in focus.items():
    print(k,[(a,[re.split(r"[.]|<->",d[k].strip('.'))[i] for i in ix]) for a,d in ed.items()])
known={}
variants=defaultdict(list)
for k,s in ed["RF"].items():
    if s.count("@152;")!=1 or k not in ed["IT"]: continue
    known[k]=s
    left,right=s.replace("<->",".").split("@152;"); it=ed["IT"][k].replace("<->",".")
    if not it.startswith(left) or (right and not it.endswith(right)): continue
    pos=len(left)
    tail=-len(right) if right else len(it)
    middle=it[pos:tail]
    if re.fullmatch(r"[a-z]",middle):variants[middle].append(k)
assert len(known)==1075
assert {k:len(v) for k,v in variants.items()}=={"d":291,"g":2,"l":1}
print("RF→IT exact replacements:",len(known),sum(map(len,variants.values())),{k:len(v) for k,v in variants.items()})
print("RF→IT non-d 3 exact loci:",{k:v for k,v in variants.items() if k!="d"})
print("RF→IT nonmatching opportunity count:",len(known)-sum(map(len,variants.values())))
# Non-equivalence of four data files versus physical or independent readings is evaluated in report.
def letters(token):
    return "".join(c for c in unicodedata.normalize("NFD",token.lower().replace("j","i")) if not unicodedata.combining(c))
def latin_classes(split):
    toks=[]
    for f in sorted(D.glob("la_*ud-"+split+".conllu")):
        if f.name not in cached:continue
        for ln in f.open():
            cols=ln.rstrip("\n").split("\t")
            if len(cols)!=10 or not cols[0].isdecimal():
                continue
            form=letters(cols[1].strip())
            if re.fullmatch("[a-z]+",form):toks.append(form)
    r={}
    for end in ["i","o"]:
        c=Counter()
        for original in toks:
            token=original.replace("h","")
            visible=[s for s in token if s not in "aeio"]
            if token.endswith(end) and "".join(visible) in {"l","ll"} and token.count("l")==len(visible) and ("ll" in token or len(visible)==1):
                c[original]+=1
        r[end]=c
    return len(toks),r

n_tr,tr=latin_classes("train");n_te,te=latin_classes("test")
assert (n_tr,n_te)==(718103,80807)
print("Latin training/test tokens:",n_tr,n_te)
for k in ["i","o"]:
    ss=sorted(tr[k],key=lambda v:(-tr[k][v],v))[0]
    print(k,"train",tr[k].total(),len(tr[k]),"test",te[k].total(),len(te[k]),"train mode",ss,"test hits",te[k][ss],"named forms",te[k]["ali"+k],te[k]["hal"+k],"test retained",sorted(te[k].items()))
target=json.loads((bundle/"score.json").read_text())
print("fixed author-family hits and same-sample best context-free hit counts:", [(k,target["stats"][k]["n"],target["stats"][k]["hits"]["form_ok"],target["stats"][k]["max_contextfree"]) for k in ("author_later","strict_later")])
