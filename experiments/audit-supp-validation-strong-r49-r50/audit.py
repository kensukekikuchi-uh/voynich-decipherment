"""Supplementary original-input audit of R49 and R50, no plaintext proposal.
Input: root containing frozen rounds 49/50, cache including Strong PDFs, image, Dee TCP.
"""
import csv,hashlib,itertools,json,re,sys,unicodedata
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from xml.etree import ElementTree as E
B,C=map(Path,sys.argv[1:])
R49=B/"round49-strong-casaubon"
R50=B/"round50-strong-worksheet"
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def manifests(p,want):
    assert sha(p/"SHA256SUMS")==want
    l=[s.split()for s in (p/"SHA256SUMS").read_text().splitlines()]
    for h,n in l:assert sha(p/n)==h,n
    return len(l)
m1=manifests(R49,"7cadba3894f9175b1d7ea0c1e6cacbb23929e6fdbdccf425fcd026d9fd2f309d")
m2=manifests(R50,"2f5881dad3d1a3bc04e53c0cf8eda73e5f01aad8cb7ee4176945a507cf492267")
x49=json.loads((R49/"comparison.json").read_text())
x50=json.loads((R50/"worksheet-results.json").read_text())
N="{http://www.tei-c.org/ns/1.0}"
def exact(a,b):
    na,nb=sum(a.values()),sum(b.values())
    return Fraction(sum(abs(a[k]*nb-b[k]*na)for k in a.keys()|b.keys()), 2*na*nb)
files={"dee.xml":"c81b3c6fa9babd6289374b64756baa59083bbde703973271d94622bc54824410",
       "dee-print.pdf":"be86019452c8e9761d694ecb19e6a00359af5405ae17debf8d3b952bac56fb03",
       "strong-archive.pdf":"33424b24695908088293a7a7e21693dd85e5fad394a354e877227e001634121c",
       "strong-letters.pdf":"1d0b3731f833bee2730f5e55823189bfe21f284fefa5d3f93d37af73a99d76d9",
       "1006214.jpg":"0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893"}
for k,h in files.items():assert sha(C/k)==h,k
for n,p,h in [("ZL",B/"ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
              ("IT",B/"structure/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
              ("CD",B/"calendar/CD2a-n.txt","edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5")]:
    assert sha(p)==h,n

class Tee:
    # Structure-local reader for just the physically named XML division; count language and headings nowhere else.
    def __init__(self):
        x=E.parse(C/"dee.xml").getroot()
        nodes=[e for e in x.iter(N+"div")if e.attrib.get("type")=="section" and
               any(y.attrib.get("facs","").endswith(":243") for y in e if y.tag==N+"pb")]
        assert len(nodes)==1
        pp=[p for p in nodes[0] if p.tag==N+"p"];assert [p.get("n")for p in pp]==[str(i) for i in range(1,18)]
        self.p=[self.flat(q) for q in pp]
    def flat(self,x):
        sent=self.build(x)
        return " ".join(sent.split())
    def build(self,node):
        if node.tag in {N+y for y in ("note","figure","table","fw","trailer")}:return ""
        if node.tag==N+"gap":return "\ue000"
        if node.tag==N+"g":return "" if node.get("ref")=="char:EOLhyphen" else " "
        txt=node.text or ""
        for q in node:
            next=q.tail or ""
            if q.tag==N+"g" and q.get("ref")=="char:EOLhyphen":next=next.lstrip()
            txt+=self.build(q)+next
        return txt

def token(s):
    s=unicodedata.normalize("NFC",s).lower()
    # Distinct scanning implementation; Latin-only with unfinished glyph run masked.
    def char(c):
        return c.isalpha() and "LATIN" in unicodedata.name(c,"")
    z="".join(c if char(c) or c in "'’-"+chr(0xe000) else " " for c in s)
    return [p for t in z.split() if chr(0xe000) not in t
            if (p:="".join(c for c in t if char(c)))]
def wl(ws):
    return Counter(map(len,ws))
t=Tee()
vseq=[]
for line in (B/"ZL3b-n.txt").read_text("ascii").splitlines():
    s=re.match(r"<f[0-9]+[rv][0-9]*\.\d+,.P0>\s+(.*)$",line)
    if not s:continue
    v=s[1].strip().replace("<->","?")
    v=re.sub(r"<[^>]*>|\!","",v)
    v=re.sub(r"\[[^]]*]","?",v)
    vseq+=list(filter(lambda w:bool(re.fullmatch(r"[a-z]+",w)),v.split(".")))
Z=wl(vseq); assert Z.total()==27245
# Interim rows read directly in Strong Notes, PDF65 upper first line and PDF57 total.
sc=Counter(dict(enumerate([5,29,54,53,68,59,29,14,13,3,2,1,2,2,1,0,1,1,1],1)))
sv=Counter(dict(enumerate([15,60,107,127,186,135,50,19,6,1],1)))
assert (sc.total(),sv.total())==(338,706)
rational=exact(sc,sv)
assert str(rational)==x49["Strong_Casaubon_first_vs_own_VMS"]["tv_fraction"]
pword=[token(s)for s in t.p]
all_w=list(itertools.chain.from_iterable(pword))
up=all_w[:len(all_w)//2]; dn=all_w[len(all_w)//2:]
groups8=[list(itertools.chain.from_iterable(pword[:8])),list(itertools.chain.from_iterable(pword[8:]))]
assert (len(up),len(dn),len(groups8[0]),len(groups8[1]))==(338,338,294,382)
def pair(t_name,ws):
    h=wl(ws); dist=exact(h,Z)
    assert str(dist)==x49["targets"][t_name]["comparisons"]["ZL_raw_P0_all"]["tv_fraction"],t_name
    return [len(ws),str(dist),round(float(dist),7)]
result49={
    "own_5_character_fractions":[str(Fraction(sc[5],sc.total())), str(Fraction(sv[5],sv.total()))],
    "own_5_character_cross_products":[sc[5]*sv.total(),sv[5]*sc.total()],
    "own_word_length_tv":[str(rational),round(float(rational),7)],
    "TCP_finis_equal_tokens":[pair("FINIS-equal_tokens-top",up),pair("FINIS-equal_tokens-bottom",dn)],
    "TCP_finis_cut_after_paragraph_8":[pair("FINIS-end_para_8-top",groups8[0]),pair("FINIS-end_para_8-bottom",groups8[1])],
}
rows=list(csv.DictReader((R50/"worksheet.tsv").open(),delimiter="\t"))
cy="135797531474"
offset=3
def indexed(which,shape):
    parts=[q for q in rows if q["set"]==which]
    j0=0 if which=="C" else sum(len(r["alphabet_numbers"])for r in rows if r["set"]=="C")+4
    ans=[]
    for group,row in enumerate(parts,1):
        entry=row["pelling_or_modern_gallows" if shape=="conditional" else "symbols_neutral"]
        mask=tuple(map(int,row["masked_positions_1based"].split(","))) if row["masked_positions_1based"] else ()
        for j,(g,b,v) in enumerate(zip(entry,row["alphabet_numbers"],row["plain_working_letters"],strict=True),1):
            phase=(offset+j0)%12
            assert cy[phase]==b,(which,group,j)
            ans.append((group,j,g,b,v,phase,(j in mask)))
            j0+=1
    return ans
def experiment(digit_edits,encoding,shape,masked):
    a=indexed("C",shape);b=indexed("T",shape)
    buf=defaultdict(list)
    reverse=defaultdict(set)
    for group,j,g,n,v,phase,mark in a:
        if g=="?" or (masked and mark): continue
        d1=digit_edits.get((group,j),n)
        st=d1 if encoding=="visible_digit" else phase
        buf[(st,g)].append((group,j,v,phase, n))
        reverse[(st,v)].add(g)
    k1={key:obs[0][2]for key,obs in buf.items() if len({v[2]for v in obs})==1}
    mismatches=[];matches=[];stopped=Counter()
    for group,j,g,n,v,phase,mark in b:
        key=(n if encoding=="visible_digit" else phase,g)
        if g=="?" or (masked and mark):
            stopped["ambiguous"]+=1
        elif key in k1 and k1[key]==v:
            matches.append((group,j,g,n,v,k1[key],phase))
        elif key in k1:
            mismatches.append((group,j,g,n,v,k1[key],phase))
        else:
            stopped["cal_conflict" if key in buf else "no_key"]+=1
    collide={str(key):v for key,v in buf.items() if len({x[2]for x in v})!=1}
    returned={str(k):sorted(v)for k,v in reverse.items() if len(v)>1}
    return dict(cal_unique=len(k1),C_conflicts=collide,C_reverse=returned,
                test_size=len(b),match=len(matches),mismatch=len(mismatches),no_score=stopped,
                mismatches=mismatches,matches=matches)
root={}
for shape,mask,label in [("cautious",True,"primary"),("cautious",False,"normalized_nominal_digit"),("conditional",False,"conditional_gallows")]:
    x=experiment({},"visible_digit",shape,mask);y=experiment({},"phase_slot_0based",shape,mask)
    got=x50[label]["transfer_counts"]
    assert (x["cal_unique"],x["match"],x["mismatch"])==(x50[label]["calibration_unique_pairs"],got["match"],got["mismatch"])
    root[label]={"visible_digit":x,"phase_slot_sensitivity":y}
misc=[]
for a,b,c in itertools.product("72","49","49"):
    x=experiment({(1,1):a,(4,4):b,(4,6):c},"visible_digit","cautious",False)
    # Exact cycle is an independent comparison, not the rule used to score alternative visible digits.
    misc.append({"alternatives_C1.1_C4.4_C4.6":a+b+c,"C_conflict_3o_preserved":str(("3","o")) in x["C_conflicts"],
                 "C_reverse_collision_count":len(x["C_reverse"]),"test_covered":x["match"]+x["mismatch"],"test_mismatch":x["mismatch"]})
assert all(x["C_conflict_3o_preserved"] for x in misc)
# Independent f93r coverage enumeration; no claimed author's locus supplied.
# Boundaries are editorial. Test only groups with six classes after sh is joined.
q93=[]
for ln in (B/"ZL3b-n.txt").read_text("ascii").splitlines():
    header,sep,body=ln.partition(">")
    if not sep or not re.fullmatch(r"<f93r\.\d+,.P0",header):continue
    body=re.sub(r"<[^>]+>", "",body.replace("<->","?")).strip()
    q93+=re.findall(r"(?:(?<=\.)|\A)[a-z]+(?=\.|\Z)",body)
packed=[x.replace("sh","S") for x in q93 if len(x.replace("sh","S"))==6]
tables=defaultdict(set)
for group,j,g,n,v,slot,mark in indexed("C","conditional"):
    if g!="?":tables[n,g].add(v)
tab={k:next(iter(v)) for k,v in tables.items() if len(v)==1}
# Treat repeated equal spellings as separate physical groups, but the 12 phases
# of each group are opportunities, not independent tests of the author claim.
complete=sum(all((cy[(i+j)%12],g) in tab for j,g in enumerate(w))
             for w in packed for i in range(12))
f93=dict(whole_clean_P0_groups=len(q93),classes_6_length=len(packed),
         phase_windows=len(packed)*12,fully_scoreable_phase_windows=complete)
for k,v in f93.items():assert x50["different_folio_coverage_only_no_author_line"][k]==v
assert f93["phase_windows"]==216 and not complete
assert set("ASKHAM")-set(tab.values())=={"K"} and set("ASCHAM")<=set(tab.values())
d=dict(manifests=[m1,m2],comparison=result49,worksheet=root,worksheet_digits_all_8_sensitivity=misc,
       f93r_independent_coverage_only=f93)
print(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True))
