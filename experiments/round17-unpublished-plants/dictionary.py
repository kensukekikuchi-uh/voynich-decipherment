"""Literal candidate retrieval only from the archival transcription. No MS408 transcription used."""
from pathlib import Path
from urllib.request import urlopen
import os,sys,hashlib,unicodedata,json,re
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(x):return hashlib.sha256(x).hexdigest()
def clean(x):return ''.join(c for c in unicodedata.normalize('NFD',x.lower()) if c.isalpha())
def source(fname):
 p=D/fname
 rec=json.loads((H/'sources.json').read_text())[fname]
 if not p.exists() and '--fetch' in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  b=urlopen(rec['url'],timeout=120).read()
  if sha(b)!=rec['sha256']:raise ValueError(fname)
  p.write_bytes(b)
 if sha(p.read_bytes())!=rec['sha256']:raise ValueError(fname)
 return p
def main():
 for f in json.loads((H/'sources.json').read_text()):source(f)
 lines=source('m16fltor.txt').read_text(encoding='utf8').splitlines()
 classes={'hawkweed':r'ha[wuv](?:c?k|c)(?:e?s?)?(?:w|v|u|vv|uu)e+d','sundew':r'(?:sun+n?e?d[eai]+[wvu]|d[eai]+[wvu]e?of(?:the)?sunne?)',
 'hierac':r'h?ieraci','rossolis':r'rosa?sol[iy]s|rore?solis|droser','lungwort':r'lungw[oau]rt'}
 out={}
 for k,regex in classes.items():
  hits=[]
  for i,ln in enumerate(lines):
   if not ln:continue
   if not re.search(regex,clean(ln+(lines[i+1] if i+1<len(lines) else ''))):continue
   if re.search(regex,clean(ln)):hits.append([i+1,ln.split(',')[0].strip()[:50]])
   elif not re.search(regex,clean(lines[i+1])):hits.append([i+1,'across rows: verify'])
  out[k]=hits
 print(out)
 (H/'candidate_scan.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
