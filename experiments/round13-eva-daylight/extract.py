"""Record only derived quantities, not the label strings or full external sources."""
import re,os,json,math,hashlib
from pathlib import Path
import numpy as np
DIR=Path(os.environ.get('END_DIR','/tmp/vm-units/end'))
ZL=Path(os.environ.get('ZL','../ZL3b-n.txt'))
sig='Pisces Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius'.split()
panels='f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r f73v'.split()
ssid=[0,1,1,2,2,3,4,5,6,7,8,9]
sheets=[10,10,11,11,11,11,11,11,11,11,12,12]
ALPHA='abcdefghijklmnopqrstuvwxyz'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(v):
 if isinstance(v,dict):return {str(k):clean(z) for k,z in v.items()}
 if isinstance(v,(list,tuple,np.ndarray)):return [clean(z)for z in v]
 if isinstance(v,(np.integer,)):return int(v)
 if isinstance(v,(np.bool_,)):return bool(v)
 if isinstance(v,(float,np.floating)):return round(float(v),8)
 return v
def write(path,obj):
 out=json.dumps(clean(obj),ensure_ascii=False,allow_nan=False,sort_keys=True,indent=1)+'\n'
 p=Path(path)
 if not p.exists():p.write_text(out)
 else:assert p.read_text()==out,path
def hours(lon):
 # Solar center on ideal geometric horizon, degree input; no atmospherics.
 dec=np.arcsin(np.sin(np.deg2rad(23.5146))*np.sin(np.deg2rad(lon)))
 return 24/np.pi*np.arccos(-np.tan(np.deg2rad(50.1))*np.tan(dec))
def roman(s):
 assert set(s)<=set('ivx')
 return sum({'i':1,'v':5,'x':10}[c]for c in s)
def spelling(w,lax):
 if not w:return ''
 if not lax and re.fullmatch('[a-z.,]+',w) is None:return ''
 w=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',w)
 w=re.sub(r'@\d+;','',w)
 return re.sub('[^a-z]','',w)
def extract():
 f=DIR/'all_299_figures.json';raw=DIR/'text.html';c=DIR/'th143kal.html'
 assert sha(f)=='4957d7a9671081f1e23447d8fd3240eb5f151d6f9409f3db6a4a85a1190b51ca'
 assert sha(c)=='cee5a802e6e1eb7acdb76a86464c785e996ada8e671c07f0fd50f186bd7abb1a'
 assert sha(ZL)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
 hrs=re.findall(r'Nox habet horas \.([ivx]+)\. Dies(?: \w+)? \.([ivx]+)\.',c.read_bytes().decode('latin1'))
 assert len(hrs)==12
 day=[roman(b) for a,b in hrs];night=[roman(a)for a,b in hrs]
 assert day==[16,14,12,14,16,18,16,14,12,10,8,6]
 assert all(x+y==24 for x,y in zip(day,night))
 controls={'daiin':37,'ol':27,'aiin':33,'chedy':45,'okear':50,'ytchody':100,'otykchs':101,'forye':69}
 plain=' '.join(re.sub('<[^>]+>',' ',raw.read_text()).split())
 for i,(word,target)in enumerate(controls.items()):
  key=' '.join(word)if word=='forye'else word
  gap=r' \d+'if i<4 else ''
  assert re.search(r'\b'+key+gap+' '+str(target)+r'\b',plain),key
  assert sum(ALPHA.index(q)+1 for q in word)==target
 heads=ZL.read_bytes().decode('latin1')
 for q,k in zip(panels,sheets):
  head=re.search('^<'+q+'>.*$',heads,flags=re.M).group()
  assert '$H=4'in head and '$I=Z'in head and '$Q='+chr(64+k) in head
 rows=json.loads(f.read_text());assert len(rows)==299
 got=[];ring={};seen=set()
 for row in rows:
  pi=panels.index(row['page']);si=sig.index(row['sign']);k=row['k']
  assert ssid[pi]==si and (si,k)not in seen
  seen.add((si,k))
  rid=ring.setdefault((pi,row['ring']),len(ring))
  b=spelling(row['label'],False);s=spelling(row['label'],True);assert not b or b==s
  # Retain only the *sum* and number of letters, no glyph order; counts by sign
  # for randomized transcription-value control are computed separately.
  got.append([pi,si,k,rid,len(s),sum(ALPHA.index(a)+1 for a in s),int(bool(b))])
 assert seen=={(si,k)for si in range(10)for k in range(1,31)if(si,k)!=(0,30)}
 agg={}
 for name,lax in [('primary',False),('sensitivity',True)]:
  mat=np.zeros((10,26),int)
  for row in rows:
   si=sig.index(row['sign'])
   for a in spelling(row['label'],lax):mat[si,ALPHA.index(a)]+=1
  agg[name]=mat
 return dict(sources={p.name:sha(p)for p in (f,c,ZL,raw)},panels=panels,sign=sig,sheet=sheets,control=controls,historical_day=day,historical_night=night,ring_id={str(i):[panels[p],z]for(p,z),i in ring.items()},fields=['panel','sign','k','ring','n_letters','letter_sum','primary'],rows=got,letter_histograms=agg)
if __name__=='__main__':
 d=extract();write('quantities.json',d)
 print('Records:',len(d['rows']),len(d['ring_id']),'rings; primary',sum(r[-1]for r in d['rows']),'; readable subset',sum(r[4]>0 for r in d['rows']))
