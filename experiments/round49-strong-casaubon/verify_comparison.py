#!/usr/bin/env python3
"""Exact word-length audit of Strong's named Casaubon 1659 comparison."""
import hashlib, json, re, statistics, sys, unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

D={
 'TCP':'c81b3c6fa9babd6289374b64756baa59083bbde703973271d94622bc54824410',
 'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'CD':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5',
 'DeePDF':'be86019452c8e9761d694ecb19e6a00359af5405ae17debf8d3b952bac56fb03',
 'StrongNotes':'33424b24695908088293a7a7e21693dd85e5fad394a354e877227e001634121c',
 'StrongLetters':'1d0b3731f833bee2730f5e55823189bfe21f284fefa5d3f93d37af73a99d76d9',
}
NS='{http://www.tei-c.org/ns/1.0}'
TAG=lambda x:x.tag.removeprefix(NS)
TARGET=('I:448','II:45','FINIS')
CONTROL=tuple([f'I:{j}' for j in range(441,448)]+[f'II:{j}' for j in range(38,45)])
STOP={'figure','table','stage','fw','trailer'}
SEP={'p','div','list','item','head','closer','opener','salute','lg','l','ab','quote','label'}
LAMBDA=re.compile(r"[A-Z]" )
GAPS='\ue000'

def read(f,k):
 z=Path(f).read_bytes()
 assert hashlib.sha256(z).hexdigest()==D[k],f'{f}: wrong revision'
 return z

def tei_pages(z,margin=False):
 root=ET.fromstring(z); text=root.find(NS+'text').find(NS+'body')
 out=defaultdict(list); missing=defaultdict(Counter)
 page=None; notes=[]; fin=False
 def app(t):
  if page is not None and t: out[page].append(t)
 def rec(a):
  nonlocal page,fin
  tag=TAG(a)
  if tag=='pb':
   facs=a.get('facs','').rsplit(':',1)[-1]; n=a.get('n','')
   if n.isdigit() and facs.isdigit():
    f=int(facs)
    page=(('I:' if int(n)>=353 and f<221 else 'II:' if f>=239 else 'OTHER:')+n)
   elif facs=='243' and not fin: page='FINIS'; fin=True
   else: page=None
   return
  if tag in STOP or (tag=='note' and not margin): return
  if tag=='gap':
   if page is not None:
    missing[page][a.get('extent','unspecified')]+=1
   app(GAPS)
   return
  if tag=='g':
   if a.get('ref')!='char:EOLhyphen':
    app(' ')
   return
  if tag in SEP: app(' ')
  if page=='FINIS' and tag=='p' and a.get('n'):
   app(' §'+a.get('n')+'§ ')
  app(a.text)
  for x in a:
   rec(x)
   tail=x.tail
   if TAG(x)=='g' and x.get('ref')=='char:EOLhyphen' and tail is not None:
    tail=tail.lstrip()
   app(tail)
  if tag in SEP: app(' ')
 rec(text)
 return {k:(' '.join(''.join(v).split()),dict(missing[k])) for k,v in out.items()}

def lex(s,split=False,initials=True):
 s=unicodedata.normalize('NFC',s).lower()
 # Printed Latin letters count; punctuation runs and editorial TEI markers do not.
 # A token touching an illegible placeholder is omitted, not read as fragments.
 latent=[]; b=[]
 for c in s:
  if c==GAPS or (c.isalpha() and 'LATIN' in unicodedata.name(c,'')) or c in ("'","’","-"):
   b.append(c)
  else:
   if b: latent.append(''.join(b)); b=[]
 if b: latent.append(''.join(b))
 result=[]
 for t in latent:
  if GAPS in t: continue
  for x in re.split("[-’']",t) if split else [re.sub("[-’']", "",t)]:
   if x and (initials or len(x)>1): result.append(x)
 return result

def voy(z,currier,strict):
 d=defaultdict(list); lang='N'; excluded=Counter(); seen=set()
 for l in z.decode('ascii').splitlines():
  h=re.match(r'^<(f\d+[rv]\d*)>\s*<![^>]*\$L=(\w)',l)
  if re.match(r'^<f\d+[rv]\d*>',l): lang=h[2] if h else 'N'
  m=re.fullmatch(r'<(f\d+[rv]\d*)\.(\d+),.(P.)>\s*(.+)',l)
  if not m or (strict and m[3]!='P0'): continue
  f,i,_,v=m.groups()
  assert (f,i) not in seen,(f,i)
  seen.add((f,i))
  v=v.replace('<->','?')
  v=re.sub(r'<[^>]*>', '',v)
  v=re.sub(r'\[[^\]]*\]', '?',v)
  v=v.replace('!', '')
  for w in v.strip().split('.'):
   if not w: continue
   if re.fullmatch('[A-Z0-9]+' if currier else '[a-z]+',w):
    for k in ('all',lang,f):
     d[k].append(w)
   else:
    for k in ('all',lang,f): excluded[k]+=1
 return d,excluded

def deva(w):return re.sub(r'c[ktpf]h|ch|sh','Z',w)
def exactinfo(a):
 tot=sum(a.values())
 return {'n':tot, 'bins':dict(sorted(a.items())),
         'mean':round(sum(l*n for l,n in a.items())/tot,7) if tot else None,
         'modal_lengths':[l for l,v in sorted(a.items()) if v==max(a.values())] if a else []}
def hist(x,transform=lambda a:a):return Counter(len(transform(w)) for w in x)
def ar(h):return Counter({i+1:v for i,v in enumerate(h) if v})
def tv(a,b):
 n,m=sum(a.values()),sum(b.values())
 if not n or not m:return None
 return Fraction(sum(abs(m*a[x]-n*b[x]) for x in a.keys()|b.keys()),2*n*m)
def cmp(a,b):
 q=tv(a,b)
 return {'exact':q==0 if q is not None else None,
         'tv':round(float(q),7) if q is not None else None,
         'tv_fraction':str(q) if q is not None else None}
def boundary_tokens(s,mark):
 s=s.lower(); i=s.index(mark.lower())
 assert s.count(mark.lower())==1,(mark,s.count(mark.lower()))
 return s[:i],s[i:]

def verify(pdf,notes,letters):
 import fitz
 d=fitz.open(stream=pdf,filetype='pdf');n=fitz.open(stream=notes,filetype='pdf');b=fitz.open(stream=letters,filetype='pdf')
 assert len(d)==498 and len(n)==99 and len(b)==111
 assert 'fin' in d[487].get_text().lower() or 'fi:niis' in d[487].get_text().lower()
 assert 'same frequency distribution' in b[94].get_text()
 return {'1659_print_pdf_pages_1based':{'I:448':442,'II:45':487,'FINIS':488},
         'notes_pdf_pages_1based':{'photo_halves':[41,42],'Voynich_plate_counts':57,'Casaubon_counts':65,'overlay_graph':67},
         'typed_letter_excerpt_pdf_page_1based':95}

def study(files):
 src={k:read(f,k) for k,f in zip(D,files)}
 visual=verify(src['DeePDF'],src['StrongNotes'],src['StrongLetters'])
 txt=tei_pages(src['TCP']); nm=tei_pages(src['TCP'],True)
 assert all(x in txt for x in TARGET+CONTROL),tuple(x for x in TARGET+CONTROL if x not in txt)
 assert txt['FINIS'][0].count('§')==34
 # The current-to-source calibration only uses letters in unambiguous bins.
 strong={
  'Voynich_Plate_II_III_V_VI':ar([15,60,107,127,186,135,50,19,6,1]),
  'Casaubon_first':ar([5,29,54,53,68,59,29,14,13,3,2,1,2,2,1,0,1,1,1]),
  'Casaubon_second_visible_bin_provisional':ar([7,106,106,53,42,38,14,10,5,3,5,1,1,0,0,1,1])
 }
 out={'visual_indexes':visual,'Strong_own_written_counts':{k:exactinfo(v) for k,v in strong.items()},
      'Strong_Casaubon_first_vs_own_VMS':cmp(strong['Casaubon_first'],strong['Voynich_Plate_II_III_V_VI']),
      'Strong_own_written_margin_totals':{'Voynich_Plate_II_III_V_VI':706,'Casaubon_first':338,
         'Casaubon_second_margin_looks_like':403,'Casaubon_second_exact_histogram_claim_tested':False,
         'isolated_length_5_counts_Casaubon_first_VMS':[68,186]}}
 assert all(sum(strong[k].values())==n for k,n in (('Casaubon_first',338),('Voynich_Plate_II_III_V_VI',706)))
 assert not out['Strong_Casaubon_first_vs_own_VMS']['exact']
 ref={}
 excl={}
 for ed in ('ZL','IT','CD'):
  for strict in ((True,False) if ed=='ZL' else (True,)):
   words,excluded=voy(src[ed],ed=='CD',strict)
   for mode in (('raw','bench') if ed=='ZL' and strict else ('raw',)):
    for sub in ('all','A','B','f78r','f93r'):
     k=f'{ed}_{mode}_{"P0" if strict else "Pany"}_{sub}'
     ref[k]=hist(words[sub],deva if mode=='bench' else lambda x:x)
     excl[k]=excluded[sub]
  # Ensure location comparison uses explicit transcription line IDs, not fixture recovery.
 out['Voynich_comparators']={q:{**exactinfo(v),'unresolved_dot_groups':excl[q]}for q,v in ref.items()}
 controls={}
 for para in CONTROL:
  s,missing=txt[para]
  w=lex(s); i=len(w)//2
  for k,v in zip(('top','bottom'),(w[:i],w[i:])):
   if len(v)>=40: controls[f'{para}_{k}']=hist(v)
 out['adjacent_page_controls']={k:{**exactinfo(v),**cmp(v,ref['ZL_raw_P0_all'])} for k,v in controls.items()}
 ds={}
 for page in TARGET:
  s,missing=txt[page]
  w=lex(s)
  out.setdefault('all_target_body_counts',{})[page]={**exactinfo(hist(w)),'marked_gaps':missing}
  m=len(w)//2
  if page=='FINIS':
   before_after=boundary_tokens(s,'ledoh vaxma')
   early_late=boundary_tokens(s,'§9§')
   early_photo_incomplete=boundary_tokens(s,'nostradg ansel unsa')[1]
   mk={'physical':before_after,'end_para_8':early_late,
        'original_photo_visible':(early_late[0],early_photo_incomplete)}
   assert len(lex(early_photo_incomplete))<len(lex(early_late[1]))
  elif page=='I:448':
   mk={'physical':boundary_tokens(s,'Mora interposita, parte hora ¼'),
          'after_central_line':boundary_tokens(s,'E. K. Here appear Letters')}
  else:
   mk={'physical':boundary_tokens(s,'2. The end of the Polish troubles'),
          'after_central_line':boundary_tokens(s,'3. O that I might be fit')}
  for br,(a,b) in mk.items():
   for name,x in zip(('top','bottom'),(a,b)):
    ds[f'{page}-{br}-{name}']=(hist(lex(x)),True)
  ds[f'{page}-equal_tokens-top']=(hist(w[:m]),True)
  ds[f'{page}-equal_tokens-bottom']=(hist(w[m:]),True)
  if page=='FINIS':
   for mode in ('split_hyphen_apostrophe','remove_initial_singles','include_Tei_margin'):
    raw=nm[page][0] if mode=='include_Tei_margin' else s
    for name,x in zip(('top','bottom'),boundary_tokens(raw,'§9§')):
     ds[f'{page}-end_para_8-{mode}-{name}']=(hist(lex(x,split=mode=='split_hyphen_apostrophe',initials=mode!='remove_initial_singles')),False)
 main=ref['ZL_raw_P0_all']
 expected=[tv(v,main) for v in controls.values()]
 out['targets']={}
 for k,(h,is_main) in ds.items():
  eligible=sum(h.values())>=40
  out['targets'][k]={**exactinfo(h),'rankable':eligible,'baseline_split':is_main,
       'comparisons':{name:cmp(h,r) for name,r in ref.items()},
       'vs_strong_written_VMS':cmp(h,strong['Voynich_Plate_II_III_V_VI']),
       'adjacent_controls_at_least_as_close_to_ZL_main':sum(x<=tv(h,main) for x in expected) if eligible else None}
 out['control_reference_count']=len(expected)
 out['control_reference_median_TV_to_ZL_main']=round(float(statistics.median(expected)),7)
 out['print_target_sensitivity_to_archive_nominal']={
      'FINIS_end_para_8_top_vs_Strong_338':cmp(ds['FINIS-end_para_8-top'][0],strong['Casaubon_first']),
      'FINIS_original_photo_visible_bottom_vs_Strong_provisional':cmp(ds['FINIS-original_photo_visible-bottom'][0],strong['Casaubon_second_visible_bin_provisional'])}
 p=lex(txt['FINIS'][0]); assert tv(hist(p),hist(w[::-1] for w in p))==0
 q=p[:]; q[0]+='x'; assert tv(hist(p),hist(q))>0
 out['positive_control_exact_reversed_word_characters']=True
 out['negative_control_change_one_token_length']=cmp(hist(p),hist(q))
 return out

if __name__=='__main__':
 if len(sys.argv)!=8:sys.exit('verify_comparison.py dee.xml ZL3b-n.txt IT2a-n.txt CD2a-n.txt dee-print.pdf strong-archive.pdf strong-letters.pdf')
 print(json.dumps(study(sys.argv[1:]),ensure_ascii=False,indent=2))
