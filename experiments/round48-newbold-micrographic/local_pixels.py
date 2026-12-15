"""Diagnostic, not a shorthand classifier; all coordinates raw x0 y0 x1 y1.
Run python local_pixels.py original.pdf Yale-1006196.jpg Yale-1006277.jpg
Use Pillow, NumPy, SciPy, PyMuPDF. Data table adjacent to script.
"""
from pathlib import Path
import csv, hashlib, sys
from PIL import Image
import fitz
import numpy as np
from scipy.ndimage import gaussian_filter,label,find_objects

def sha(p):
    return hashlib.file_digest(open(p,"rb"),"sha256").hexdigest()
want=(
    "69e9f37fbafe3b76c96bae9fba5b6c459f639e97824f7f9bb9e9cf4504a9c891",
    "4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5",
    "0f2e8691a66f255159b28f3fc2984633016f96c30c6d4d89cff6396708e5bb17",
)
assert len(sys.argv)==4
for p,h in zip(sys.argv[1:], want):
    assert sha(p)==h,p
d=fitz.open(sys.argv[1])
print("pdf_page\tfirst_scan_bitdepth\tsize\tencoding")
for i in [119,151,159,166,179]:
    vals=d[i-1].get_images(full=True)
    id,mask,w,h,depth,col,alt,name,encoding,ref=max(vals,key=lambda row:row[2]*row[3])
    print(i,depth,f"{w}x{h}",encoding,sep="\t")
f={k:Image.open(p).convert('RGB') for k,p in zip(("1006196","1006277"),sys.argv[2:])}
rows=csv.DictReader(Path(__file__).with_name('sites.tsv').open(),delimiter="\t")
print("\nsite\tpixels\tall_rgb_candidates\tpixels_in_candidates\tdimensions_of_candidates(w,h,area)")
for r in rows:
    a,b,c,d=[int(r[q]) for q in ("x0","y0","x1","y1")]
    pad=20
    x=np.array(f[r["file"]].crop((a-pad,b-pad,c+pad,d+pad)),dtype=np.float64)
    delta=gaussian_filter(x,(4,4,0))-gaussian_filter(x,(.65,.65,0))
    mask=np.min(delta[pad:pad+d-b,pad:pad+c-a,:],axis=-1)>=10.
    labs,n=label(mask,np.ones((3,3)))
    cts=[]
    for k,box in enumerate(find_objects(labs),1):
        if box is None:
            continue
        h,w=[sl.stop-sl.start for sl in box]
        area=int(np.count_nonzero(labs[box]==k))
        # An operational w/h floor, not a sufficient sign criterion and not a physical size.
        if min(w,h)>=3 and max(w,h)>=4 and area>=12:
            cts.append((w,h,area))
    print(r['site'],mask.size,len(cts),sum(ct[2] for ct in cts),';'.join(','.join(map(str,ct)) for ct in cts) or "-",sep="\t")
