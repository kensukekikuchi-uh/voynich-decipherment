#!/usr/bin/env python3
"""Text-only verification of Z&D's printed grids and independent shape controls."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import itertools
import json
from pathlib import Path
import re
import unicodedata

import fitz
from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import label
from scipy.stats import spearmanr
from scipy.sparse import csr_array
from scipy.sparse.csgraph import maximum_bipartite_matching

G='acdefiklmnopqrsty'
NAME='Zelinka & Dao (2020)'
REG={
'khojki':('NotoSansKhojki-Regular.ttf',0x11200,0x1124f),
'khojki_serif':('NotoSerifKhojki-Regular.ttf',0x11200,0x1124f),
'gujarati':('NotoSansGujarati-Regular.ttf',0x0a80,0x0aff),
'modi':('NotoSansModi-Regular.ttf',0x11600,0x1165f),
'takri':('NotoSansTakri-Regular.ttf',0x11680,0x116cf),
'devanagari':('NotoSansDevanagari-Regular.ttf',0x0900,0x097f),
'gurmukhi':('NotoSansGurmukhi-Regular.ttf',0x0a00,0x0a7f),
'armenian':('NotoSansArmenian-Regular.ttf',0x0561,0x0587),
'georgian':('NotoSansGeorgian-Regular.ttf',0x10d0,0x10ff),
'coptic':('NotoSansCoptic-Regular.ttf',0x2c80,0x2cff),
'latin':('NotoSans-Regular.ttf',0x61,0x79),
}
HERE=Path(__file__).resolve().parent
def digest(p):
 return sha256(p.read_bytes()).hexdigest()

def percentages(ary):
 return dict(n=int(ary.size), ink=int(ary.sum()),fraction=round(float(ary.mean()),6))

def pdfaxes(doc,i):
 p=doc[i]; ims=p.get_image_info(xrefs=True)
 if i==2: xband=(322,530); yband=(310,316)
 else: xband=(79,272); yband=(64,70)
 xx=sorted((x for x in ims if xband[0]<x['bbox'][0]<xband[1] and 270<x['bbox'][1]<274),key=lambda x:x['bbox'][0])
 yy=sorted((x for x in ims if yband[0]<x['bbox'][0]<yband[1] and 67<x['bbox'][1]<260),key=lambda x:x['bbox'][1])
 assert len(xx)==len(yy)==25, (i,len(xx),len(yy))
 def items(src):
  for x in src:
   pix=fitz.Pixmap(doc,x['xref'])
   # Image styles in these two axes have only gray or RGB, with no embedded mask.
   assert pix.n in (1,3) and doc.xref_get_key(x['xref'],'SMask')[1]=='null'
   a=np.asarray(Image.frombytes('RGB' if pix.n==3 else 'L',(pix.width,pix.height),pix.samples).convert('L'))
   yield x,a<128
 return (list(items(yy)),list(items(xx)))

def grid(p,xyxy):
 ws=[w for w in p.get_text('words',clip=fitz.Rect(*xyxy)) if re.fullmatch(r'[0-9]+',w[4])]
 assert len(ws)==625,(p.number,len(ws))
 # Row and column center coordinates are spaced by ~7.86 pt, independent of digit width.
 w=sorted(ws,key=lambda q:(q[1]+q[3])/2)
 rows=[sorted(w[i:i+25],key=lambda q:(q[0]+q[2])/2) for i in range(0,625,25)]
 for rr in rows:
  yc=[(q[1]+q[3])/2 for q in rr];assert max(yc)-min(yc)<0.45, yc
 for col in zip(*rows):
  xc=[(q[0]+q[2])/2 for q in col];assert max(xc)-min(xc)<0.45,xc
 return np.array([[int(q[4]) for q in r] for r in rows])

def gridstats(M):
 rowsets=[(np.flatnonzero(row==row.max())+1).tolist() for row in M]
 nz=M[M!=0]
 nonv=(M>0).any(axis=0)
 cl=Counter(i for j in rowsets for i in j)
 unique_best=Counter(j[0] for j in rowsets if len(j)==1)
 return dict(nz=int(nz.size),zeros=int(M.size-nz.size),nonzero_range=[int(nz.min()),int(nz.max())],
  distinct_best_columns=len(cl),uniquely_picked_columns=len(unique_best),rows_with_unique_max=sum(len(v)==1 for v in rowsets),
  best_per_row=rowsets, best_per_col=[(np.flatnonzero(col==col.max())+1).tolist() if col.max() else [] for col in M.T],
  positive_cells_per_col=(M>0).sum(axis=0).tolist())

def fontmask(fontpath,ch):
 font=ImageFont.truetype(str(fontpath),192)
 l,t,r,b=font.getbbox(ch)
 canvas=Image.new('L',(r-l+10,b-t+10))
 ImageDraw.Draw(canvas).text((5-l,5-t),ch,fill=255,font=font)
 a=np.asarray(canvas)>=128
 assert a.any(),(fontpath,ch)
 return a

def folio_mask(filepath,roi):
 L=np.asarray(Image.open(filepath).crop(roi).convert('L'))
 a=L < 0.7*np.median(L)
 cc,k=label(a,structure=np.ones((3,3),int))
 ok=np.bincount(cc.ravel())>=3;ok[0]=False
 return ok[cc]

def standard(a,shape):
 y,x=np.where(a)
 if not len(x): return None
 crop=a[y.min():y.max()+1,x.min():x.max()+1]
 h,w=crop.shape
 if shape=='fit':
  ww,hh=(max(1,round(w*48/max(h,w))),max(1,round(h*48/max(h,w))))
 else: ww,hh=48,48
 vv=np.asarray(Image.fromarray((255*crop).astype('uint8')).resize((ww,hh),Image.Resampling.BILINEAR))>=128
 f=np.zeros((64,64),bool)
 yy,xx=(64-hh)//2,(64-ww)//2
 f[yy:yy+hh,xx:xx+ww]=vv
 return f.ravel() if vv.any() else None

def matrix(A,B,metric):
 aa,bb=np.array(A).astype('int32'),np.array(B).astype('int32')
 v,w=aa.sum(axis=1),bb.sum(axis=1)
 inter=aa@bb.T
 if metric=='cos':
  den=np.sqrt(v[:,None]*w)
  return 1-np.divide(inter,den,out=np.full_like(inter,np.nan,dtype=float),where=den>0)
 return (v[:,None]+w-2*inter)/aa.shape[1]

def normgroup(A,s):
 out=[(id,standard(a,s)) for id,a in A]
 return [(id,a) for id,a in out if a is not None]

def compare(q,refs,mode,metric):
 out={}
 for k,cs in refs.items():
  A=normgroup(q,mode);B=normgroup(cs,mode)
  keys=[u for u,m in B]
  D=matrix([m for u,m in A],[m for u,m in B],metric)
  mn=D.min(axis=1); idx=[np.flatnonzero(np.abs(D[i]-v)<1e-10).tolist() for i,v in enumerate(mn)]
  out[k]=dict(mean=round(float(mn.mean()),8),median=round(float(np.median(mn)),8),max=round(float(mn.max()),8),
   choices={key:[keys[j] for j in r] for (key,_),r in zip(A,idx)},n_query=len(A),n_candidates=len(B))
 return dict(ranking=sorted(out,key=lambda k:(out[k]['mean'],k)), details=out)

def controls(q,fonts):
 out={}
 for name,(path,lo,hi) in REG.items():
  src=fonts/path
  with TTFont(src) as tf:
   cmap=tf.getBestCmap()
  cs=[cp for cp in range(lo,hi+1) if cp in cmap and unicodedata.category(chr(cp)) in ('Lo','Lu','Ll')]
  assert len(cs)>=25,(name,len(cs))
  out[name]=[(f'U+{cp:04X}',fontmask(src,chr(cp))) for cp in cs[:25]]
 return out

NUMSTR='A B C D E F G H I J K L M N O P R Q S T U V X Y Z'.split()
def figures(doc):
 f3a=pdfaxes(doc,2);f4a=pdfaxes(doc,3)
 def same(v,w): return [i+1 for i,(a,b) in enumerate(zip(v,w)) if not np.array_equal(a[1],b[1])]
 out={'Fig3_Fig4_axes_diff':[same(*a) for a in zip(f3a,f4a)]}
 for i,(box,axes) in enumerate([((322,62,536,271),f3a),((79,62,293,271),f4a)],3):
  M=grid(doc[i-1],box)
  n,m=axes
  for z,v in [('voy',n),('kho',m)]:
   out[f'Fig{i}_axis_{z}']=[{'id':j+1,'xref':o['xref'],'bbox':[round(t,3) for t in o['bbox']],**percentages(a)} for j,(o,a) in enumerate(v)]
  out[f'Fig{i}_grid']=M.tolist();out[f'Fig{i}_stats']=gridstats(M)
  good=np.array([b.mean()>=.01 for o,b in m]); best=M==M.max(axis=1,keepdims=True)
  out[f'Fig{i}_stats'].update(best_rows_any_blank_or_sparse=int(best[:,~good].any(axis=1).sum()),
   best_rows_only_blank_or_sparse=int((~best[:,good].any(axis=1)).sum()),
   row_best_distinct_max_match=int((maximum_bipartite_matching(csr_array(best))>=0).sum()))
  # Same-position and size independent binary-image diagnostic, not a claim about the paper's code.
  A=np.stack([a.ravel() for o,a in n]);B=np.stack([b.ravel() for o,b in m])
  non=np.flatnonzero(np.array([a.mean()>=0.01 for o,a in m]))
  rec=(1-matrix(A,B,'mismatch' if i==3 else 'cos'))*100
  sel=(M>0)&np.isin(np.arange(25)[None,:],non)
  err=np.abs(M-rec)
  out[f'Fig{i}_raw_axis_probe']=dict(positive_nonblank=int(sel.sum()),
      equal_after_rounding=int((M[sel]==np.rint(rec[sel])).sum()),
      mean_abs_error=round(float(err[sel].mean()),6),
      spearman=round(float(spearmanr(M[sel],rec[sel]).statistic),6),
      best_raw=[(non[np.flatnonzero(row[non]==row[non].max())]+1).tolist() for row in rec])
 # Figure 6 axes are labeled explicitly in a separate 25x25 matrix.
 seen=[w[4] for w in sorted(doc[4].get_text('words',clip=fitz.Rect(326,272,529,282)),key=lambda x:x[0]) if re.fullmatch(r'[A-Z]+',w[4])]
 out['Fig6_abscissa_extracted']=seen
 C=grid(doc[4],(322,70,530,271))
 T=C.copy()  # printed abscissa and top-to-bottom ordinate both A...Z
 diag=np.diag(T);assert np.array_equal(T,T.T) and min(diag)>0
 out['Fig6_stats']={'direction':'A...Z on both axes, x left to right and y top to bottom','raw_min_diag':int(diag.min()),'raw_max_diag':int(diag.max()),'diag':diag.tolist(),
 'offdiag_positions':int((T!=np.diag(diag)).sum()),'strict_diag_max_rows':int(sum(1 for i,r in enumerate(T) if r[i]>np.delete(r,i).max()))}
 out['Fig10_text']=[w[4] for w in doc[6].get_text('words',clip=fitz.Rect(53,293,289,487))]
 pairs=[('A','D',1,4),('N','D',14,4),('G','R',7,17),('S','J',19,10),('Z','J',25,10),('D','K',4,11)]
 assert [t for j,t in enumerate(out['Fig10_text']) if j%3!=2]==[x for a,b,c,d in pairs for x in (a,'→'+b)]
 out['Fig10_pairs']=[dict(khoji=a,voynich=b,fig3fig4_col=c,fig3fig4_row=d, fig3=out['Fig3_grid'][d-1][c-1],fig4=out['Fig4_grid'][d-1][c-1],
  highest_in_voynich_row=[i for i in (3,4) if c in out[f'Fig{i}_stats']['best_per_row'][d-1]]) for a,b,c,d in pairs]
 return out,f3a

def main():
 p=argparse.ArgumentParser()
 p.add_argument('pdf',type=Path);p.add_argument('eva',type=Path);p.add_argument('f51r',type=Path);p.add_argument('f103r',type=Path)
 p.add_argument('--fonts',type=Path,default=Path('/usr/share/fonts/truetype/noto'))
 args=p.parse_args()
 doc=fitz.open(args.pdf)
 out,axes=figures(doc)
 eva=[(g,fontmask(args.eva,g)) for g in G]
 original_v=[(str(i+1),a) for i,(o,a) in enumerate(axes[0])]
 original_k=[(str(i+1),a) for i,(o,a) in enumerate(axes[1]) if a.mean()>=0.01]
 out['Fig3_Khoji_usable_positions']=[i for i,a in original_k]
 out['font_tools']={'unicode':unicodedata.unidata_version, 'pdf':fitz.VersionBind}
 fol={k:[] for k in ['f51r','f103r']}
 with (HERE/'loci.tsv').open() as f:
  for r in csv.DictReader(f,delimiter='\t'):
   f=r['folio']; q=tuple(int(r[key]) for key in ('x1','y1','x2','y2'))
   a=folio_mask(getattr(args,f),q)
   if not a.any(): raise ValueError(r)
   fol[f].append((r['glyph'],a))
 refs=controls(eva,args.fonts)
 equalK={k:v[:len(original_k)] for k,v in refs.items()};equalK['printed_khoji']=original_k
 withEva=refs|{'eva_design':eva}
 experiments={'eva25':(eva,refs),'print25':(original_v,refs),'print_equal':(original_v,equalK),
             'f51r25':(fol['f51r'],withEva),'f103r25':(fol['f103r'],withEva)}
 for k,(Q,R) in experiments.items():
  out[k]={f'{s}_{m}':compare(Q,R,s,m) for s,m in itertools.product(('fit','stretch'),('cos','mismatch'))}
  if k in ('f51r25','f103r25'):
   for vv in out[k].values():
    vv['positive_control_unique_exact']=sum(g==z[0] and len(z)==1 for g,z in vv['details']['eva_design']['choices'].items())
 out['files']={k:digest(getattr(args,k)) for k in ('pdf','eva','f51r','f103r')}|{f'dir/{path}':digest(args.fonts/path) for path,*_ in REG.values()}
 print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1))
if __name__=='__main__': main()
