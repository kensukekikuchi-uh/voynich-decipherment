"""Stolfi February 2026 Figs. 6–7, fixed f105v locus, and textual variants.
Usage: python check.py <full PDF> <ZL3b-n> <IT2a-n> <Wiki anchor> <Sun anchor>.
Only counts, coordinates, and conditioned geometric diagnostics leave this program.
"""
from collections import Counter
import hashlib,json,math,re,sys
from pathlib import Path
import fitz
import numpy as np

paths=list(map(Path,sys.argv[1:]))
digests=[
"0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160",
"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
"8bf7867c8d90eaeaf4524d608d20344b1fd34394b5c7a25bae308928037233f9",
"2dd02c54f8de057df5776bd04ff39e4ba35d8d155f89e8d7d34ab1a0d9feb874"]
assert len(paths)==len(digests)
for p,s in zip(paths,digests):
    with p.open("rb") as h:assert hashlib.file_digest(h,"sha256").hexdigest()==s,p
d=fitz.open(paths[0])
def han(s):
    return "".join(c for c in s if 0x3400<=ord(c)<=0x9fff or 0xf900<=ord(c)<=0xfaff)
def at(s,w):
    return [m.start()for m in re.finditer("(?="+w+")",s)]
def zh(s):
    return {"n":len(s),"sha_filtered":hashlib.sha256(s.encode()).hexdigest(),
            "markers":{w:at(s,w)for w in ("主","主治","主杀","主殺","主下")}}
def eva(s):
    return {"n":len(s),"sha_filtered":hashlib.sha256(s.encode()).hexdigest(),
            "markers":{w:at(s,w)for w in ("daiin","dair","laiin")}}
rows=d[7].get_text().splitlines()
rows=rows[:next(i for i,l in enumerate(rows)if l.startswith("Figure 7:"))]
fig_zh=han("".join(rows)); fig_eva="".join(t for t in rows if re.fullmatch("[A-Za-z]+",t)).lower()
cn_main=han(paths[3].read_text()); cn_sun=han(paths[4].read_text())
assert len(fig_eva)==361
assert len(cn_main)==92
A=eva(fig_eva); H=zh(fig_zh); W=zh(cn_main); S=zh(cn_sun)
def bundle(Q,which):
    return sorted(p for g in which for p in Q["markers"][g])
union=("daiin","dair","laiin")
fig6=[]
for ix in [149,150,151]:
    pix=fitz.Pixmap(d,ix)
    width,height=pix.width,pix.height
    assert (width,height)==(1100,70)
    raw=np.frombuffer(pix.samples,dtype=np.uint8).reshape(height,width,3).astype(np.int16)
    # Inspect the upper caps of colored dots only; the horizontal line joins them.
    a=raw[21:26]; col=(a.max(axis=2)-a.min(axis=2)>65)
    idx=np.where(col.any(axis=0))[0]
    gs=[g for g in np.split(idx,np.where(np.diff(idx)>1)[0]+1) if len(g)>=2]
    centers=[]
    for g in gs:
        sub=col[:,g]; x=(sub.sum(axis=0)*g).sum()/sub.sum()
        centers.append(float(x))
    fig6.append({"xref":ix,"centers_raster_x":np.round(centers,4).tolist(),
                 "approx_axis_units":np.round((np.array(centers)-38.0)/407.5,7).tolist()})
assert [len(o["centers_raster_x"])for o in fig6]==[7,5,8]
def resid(x,y,scale):
    # Approximate raster scale from tick spacing; no shift fit to the correspondence in this calculation.
    return np.round(np.asarray(x)/scale-np.asarray(y),5).tolist()
fig6[0]["residual_figure7_chars_per_printed_mean36.97"]=resid(H["markers"]["主"],fig6[0]["approx_axis_units"],36.97)
fig6[0]["residual_wiki92_chars_per_printed_mean36.97"]=resid(W["markers"]["主"],fig6[0]["approx_axis_units"],36.97)
# Diagnostic only: per-raster slope between extracted EVA text and plotted centers.
ps=np.polyfit(bundle(A,union),fig6[2]["centers_raster_x"],1)
estimated_eva_char_mean=170.
fig6[2]["linear_pixel_fit_eva_character_offsets"]=[round(float(q),5) for q in ps]
fig6[2]["residual_figure7_eva_chars_per_approx_mean170"]=resid(bundle(A,union),fig6[2]["approx_axis_units"],estimated_eva_char_mean)

def vms(p):
    out={}
    for l in p.read_text(encoding="latin1").splitlines():
        m=re.fullmatch(r"<(f\d+[rv])\.(\d+),.P0>\s*(.*)",l)
        if not m:continue
        f,n,s=m.groups();n=int(n)
        if f!="f105v" or not (32<=n<=38):continue
        assert n not in out
        # Keep a barrier for genuinely alternative or unreadable units. Simple braces are EVA spelling.
        s=re.sub(r"<[%$]>|<![^>]*>","",s).replace("<->",".").replace("<~>",".")
        s=re.sub(r"[\[][^]]*[\]]|@\d+;","?",s)
        s=s.replace("{","").replace("}","")
        out[n]=s.lower()
    assert list(out)==list(range(32,39))
    return out

def eva_bound(loci,commas):
    s=".".join(loci.values())
    s=s.replace(",","." if commas=="split" else "")
    ww=[w for w in s.split(".")if w]
    assert all(re.fullmatch("[a-z?]+",w)for w in ww)
    core="".join(ww)
    raw=eva(core)
    raw["hastyp_unknowns"]=core.count("?")
    raw["words"]=len(ww)
    raw["whole_words"]={w:sum(t==w for t in ww)for w in union}
    starts=np.cumsum([0]+[len(w) for w in ww])
    raw["embedded_detail"]={}
    for key,pos in raw["markers"].items():
        pos_groups=[int(np.searchsorted(starts,t,side="right")-1) for t in pos]
        raw["embedded_detail"][key] = [dict(i_x=i,i_word=j,inside=int(i-starts[j]),
            exact_word=(i==starts[j] and len(ww[j])==len(key)),within_one_word=bool(i+len(key)<=starts[j+1])) for i,j in zip(pos,pos_groups)]
    return raw
alts={name:{sep:eva_bound(vms(path),sep)for sep in ("join","split")}for name,path in zip(("ZL3b","IT2a"),paths[1:3])}

def linked(a,b,tol,shift):
    # Lexicographic DP [count, minus L1], then show pair indices and residues.
    n,m=len(a),len(b)
    t=[[None]*(m+1)for _ in range(n+1)]
    for i in range(n+1): t[i][0]=(0,0,[])
    for j in range(m+1): t[0][j]=(0,0,[])
    for i in range(1,n+1):
        for j in range(1,m+1):
            scores=[t[i-1][j],t[i][j-1]]
            r=a[i-1]+shift-b[j-1];rr=abs(r)
            if rr<=tol+1e-12:
                k,c,prev=t[i-1][j-1]
                scores.append((k+1,c-rr,prev+[(i-1,j-1,round(r,7))]))
            t[i][j]=max(scores,key=lambda q:q[:2])
    return t[-1][-1]
def score(a,b,tol,shifts):
    best=min(((linked(a,b,tol,x),x)for x in shifts),key=lambda it:(-it[0][0],-it[0][1],abs(it[1]),it[1]))
    (m,negative,pairs),s=best
    return {"matched":m,"shift_added_to_eva":round(float(s),5),"l1":round(-negative,8),"pairs_0index":pairs}

def drawcounts(X,Y,shifts,tol,m):
    # Batch dynamic program; same statistic on every random positioning and shift.
    n=0
    S=np.array(shifts,dtype=np.float64)[None,:]
    for g in range(0,len(X),400):
        xa,ya=X[g:g+400],Y[g:g+400]
        prev=[np.zeros((len(xa),len(shifts)),dtype=np.int8)for j in range(ya.shape[1]+1)]
        for i in range(xa.shape[1]):
            nxt=[prev[0]]
            for j in range(ya.shape[1]):
                ok=np.abs(xa[:,i,None]+S-ya[:,j,None])<=tol+1e-12
                nxt.append(np.maximum(np.maximum(prev[j+1],nxt[-1]),prev[j]+ok))
            prev=nxt
        n+=int(np.count_nonzero(prev[-1].max(axis=1)>=m))
    return n
seed=482216
N=20000
rng=np.random.default_rng(seed)
def sampleuni(num,limit):
    return np.sort(np.argpartition(rng.random((N,limit)),num-1,axis=1)[:,:num],axis=1)
def compare(a,b,la,lb,tol,shifts,mode,simulate=False):
    out=score(np.array(a)/la,np.array(b)/lb,tol,shifts)
    out["units"]=mode;out["tol"]=tol
    if simulate:
        X=sampleuni(len(a),len(fig_eva)-4)/la
        Y=sampleuni(len(b),len(cn_main))/lb
        v=drawcounts(X,Y,shifts,tol,out["matched"])
        out["draws_at_least"]=v;out["draws"]=N;out["plus1_fraction"]=round((v+1)/(N+1),7)
    return out
fit_window=np.round(np.arange(-.30,.3001,.005),5)
fit_fractions=np.round(np.arange(-.15,.1501,.005),5)
tested={}
for k,markers,figidx in [("exact",("daiin",),1),("named_union",union,2)]:
    v=bundle(A,markers); c=W["markers"]["主"]
    pp=np.array(fig6[figidx]["approx_axis_units"]); h=np.array(fig6[0]["approx_axis_units"])
    tested[k]={
        "plot_fixed_plus0.15":score(pp,h,.08,[.15]),
        "plot_no_shift":score(pp,h,.08,[0.]),
        "plot_fit_shift":score(pp,h,.08,fit_window),
        "wiki_pair_u_character_means_approx":compare(v,c,170.,36.97,.08,[.15],"EVA char anchor per figure-implied mean 170; wiki Han per paper's mean 36.97",True),
        "wiki_pair_u_character_mean_fit_approx":compare(v,c,170.,36.97,.08,fit_window,"same; fitted shift grid",True),
        "wiki_pair_u_fraction_no_shift":compare(v,c,len(fig_eva),len(cn_main),.06,[0.],"relative individual character lengths",True),
        "wiki_pair_u_fraction_shift_supplement":compare(v,c,len(fig_eva),len(cn_main),.06,fit_fractions,"relative individual character lengths, fitted only as sensitivity",True),
        "sun_other_recension_fraction_no_shift":compare(v,S["markers"]["主"],len(fig_eva),len(cn_sun),.06,[0.],"different Sun recension displayed entry; no shift"),
    }
dOut={"pdf_fig6":fig6,"pdf_fig7_chinese":H,"pdf_fig7_eva":A,"historical_wiki_anchor":W,"sun_other_recension":S,
      "published_locus_in_other_editions":alts,"same_pair_geometric_calibration_only":tested,
      "source_locus":"f105v.32–38 x y unpinned in translation; published local start fixed", "random_seed":seed}
print(json.dumps(dOut,ensure_ascii=False,sort_keys=True,indent=2,default=lambda x:x.item()))
