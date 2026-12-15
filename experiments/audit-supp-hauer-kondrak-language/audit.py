#!/usr/bin/env python3
"""Independent occurrence-vector and direct signature audit of round48-hauer-kondrak."""
from collections import Counter, defaultdict
from html.parser import HTMLParser
from itertools import product, permutations
from pathlib import Path
from statistics import median
import hashlib, json, random, re, sys, unicodedata
import fitz

HASHES={
 'paper.pdf':'1f172d0af13cd1b2be3b261201d9a6ab03342f7c8fb4829d168c7d50e87818a6',
 'CD2a-n.txt':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5',
 'witness.json':'d2f5337123bc2f9f303dad98838f4923b1689213d75ca007951e56d13f258519',
 'prior-align.jpg':'7f3a744bc38d2a774cde5217988f73e082ebf7704be6b2e4ec1613607bc928f4'}
RAWDIR=Path(sys.argv[1])
for k,h in HASHES.items():
 assert hashlib.sha256((RAWDIR/k).read_bytes()).hexdigest()==h,k
old=Path(sys.argv[2])
assert hashlib.sha256((old/'SHA256SUMS').read_bytes()).hexdigest()=='cb4d2bb25f21b931cf77799592d12cf4d15af1736263cf5b3a9323f4926b924c'
AUD=json.loads((old/'result.json').read_text())
pdf=fitz.open(RAWDIR/'paper.pdf')
assert pdf[9].get_xobjects()[0][0]==101
assert '113 0 R' in pdf.xref_object(114) and '/ToUnicode' not in pdf.xref_object(114)
enc={}
for x in re.findall(r'\d+|/[A-Za-z]+',pdf.xref_object(113).split('/Differences')[1]):
 if x.isdigit(): ptr=int(x)
 else: enc[ptr]=x[1:]; ptr+=1
gl=dict(alef='א',bet='ב',he='ה',vav='ו',het='ח',yod='י',kaf='כ',lamed='ל',mem='מ',nun='נ',nunfinal='ן',ayin='ע',tsadi='צ',resh='ר',shin='ש',tav='ת',shinshindot='ש')
S=pdf.xref_stream(101)
C=[x.decode('ascii')for x in re.findall(rb'\(([A-Z0-9]+)\)',S[S.index(b'(VAS92)'):].split(b'/F56',1)[0])]
F=S[S.index(b'/F72',S.index(b'(VAS92)')):].split(b'/F56',1)[0]
rows=re.findall(rb'\[(.*?)\]TJ',F)
def lit(row):
 def frombytes(p):
  z=re.sub(rb'\\([0-7]{1,3})',lambda m:bytes([int(m.group(1),8)]),p)
  return ''.join(gl[enc[c]]for c in reversed(z))
 return list(reversed([frombytes(p)for p in re.findall(rb'\((.*?)\)',row)]))
visual,wrap=map(lit,rows)
assert (len(C),len(visual),len(wrap))==(10,9,1)
P=wrap+visual
assert enc[120]=='het' and enc[116]=='tav' and enc[78]=='nunfinal'
assert P[6][3]=='ח' and P[0][-1]=='ת' and P[3][-1]=='ן'
V=P[:6]+[P[6][:3]+'ת'+P[6][4:]]+P[7:]
suffix=str.maketrans('ךםןףץ','כמנפצ')
def bags(w):return ''.join(sorted(w))
def roles(words):
 b=defaultdict(list)
 for u in sorted(set(''.join(words))):
  b[tuple(w.count(u)for w in words)].append(u)
 return b
def solve(src,dst):
 a,b=roles(src),roles(dst)
 if {k:len(v)for k,v in a.items()}!={k:len(v)for k,v in b.items()}:return []
 return [dict(pair for a in x for pair in a)for x in product(
    *[tuple(tuple(zip(a[k],p))for p in permutations(b[k]))for k in sorted(a)])]
K=solve(C,V)
assert len(solve(C,P))==0 and len(K)==4
assert sorted(sorted(k.items())for k in K)==sorted(sorted(k.items())for k in AUD['prior_tav_edit_exact_keys'])
def drop(A,n):return A[:n]+A[n+1:]
om=[(i+1,len(solve(drop(C,i),drop(P,i))))for i in range(len(C)) if solve(drop(C,i),drop(P,i))]
assert om==[(1,4),(7,12)]
over=lambda x,y: sorted((Counter(x)&Counter(y)).elements())
over1,over2=over(C[0],C[6]),over(P[0],P[6])
assert over1==['2','9'] and over2==['ו']
names=sorted(K[0])
stable=[x for x in names if len({k[x]for k in K})==1]
assert len(stable)==10 and len(solve(C,[x.translate(suffix)for x in V]))==0
normalized=[{a:b.translate(suffix)for a,b in k.items()}for k in K]
H=''.join(sorted(set(ch for k in normalized for ch in k.values())))
assert len(H)==13
# Post-result, constrained one-cell sensitivity, not proposed readings.
rare=[]
for i,w in enumerate(P):
 for j,oldchar in enumerate(w):
  for code in range(0x05d0,0x05eb):
   newchr=chr(code)
   if newchr==oldchar:continue
   a=P[:i]+[w[:j]+newchr+w[j+1:]]+P[i+1:]
   if z:=solve(C,a):rare.append([i+1,j+1,oldchar,newchr,len(z)])
assert len(rare)==12 and [7,4,'ח','ת',4] in rare
# Raw companion transcription. File order within each P0 face is already physical line order.
ls=(RAWDIR/'CD2a-n.txt').read_text(encoding='ascii').splitlines()
rows=defaultdict(list)
meta={}
for s in ls:
 if m:=re.match(r'^<(f[\d]+[rv]\d*)>\s*<!\s*(.*?)>\s*$',s):
  meta[m[1]]=dict(re.findall(r'\$(\w)=(\w)',m[2]))
 if m:=re.match(r'^<(f\d+[rv]\d*)\.(\d+),[^,]P0>\s*(.+)$',s):
  rows[m[1]].append((int(m[2]),m[3]))
assert 'f107v' not in meta and 'f107v' not in rows and not any(v.get('Q')=='T'for v in meta.values())
def slots(t,mode='none'):
 o=[]
 for ln,s in sorted(rows[t]):
  x=re.sub(r'<->', '.' if mode=='picture' else '?', s)
  x=re.sub(r'<[^>]*>', '', x).strip().replace('!','')
  x=re.sub(r'\[[^\]]*\]','?',x)
  if mode in ('split-comma','join-comma'):x=x.replace(',', '.' if mode=='split-comma' else '')
  o.extend(z for z in x.split('.') if z)
 return o
assert slots('f1r')[:10]==C
class Pass(HTMLParser):
 def handle_data(self,x):self.chunks.append(x)
def norm_paragraph(s):
 p=Pass(convert_charrefs=True);p.chunks=[];p.feed(s)
 # Tags mark explicit markup boundaries like the audited filter. Measure mismatches as a side check.
 # Natural grouping below additionally uses each plain-text chunk directly.
 return [''.join(u for u in unicodedata.normalize('NFKD',q)if not unicodedata.combining(u)) for q in p.chunks]
w=json.loads((RAWDIR/'witness.json').read_text(encoding='utf-8'))
historical=[t.translate(suffix)for para in w['he'] for chunk in norm_paragraph(para)
            for t in re.findall(r'[\u05d0-\u05ea]+',chunk)]
wbag=defaultdict(set)
for x in historical:wbag[bags(x)].add(x)
assert len(w['he'])==23 and len(historical)==1492 and len(set(historical))==730 and len(wbag)==699
assert sum(len(q)>1 for q in wbag.values())==29
def parsed(T):
 return [ {bags(''.join(k[x]for x in t))for k in normalized}
           if t and set(t)<=set(names) else set() for t in T]
def sample_stats(T):
 options=parsed(T)
 valid=[opts for opts in options if opts]
 matched=[opts for opts in valid if opts&wbag.keys()]
 return {'slots':len(T),'fully_mapped':len(valid),'same_set':sum(len(o)==1 for o in valid),
         'any_match':len(matched),'all_match':sum(o<=wbag.keys()for o in valid),
         'matched_lengths':dict(sorted(Counter(len(next(iter(s)))for s in matched).items()))}
sites={}
for f in ['f26r','f75r','f6r']:
 raw=slots(f)
 sites[f]={'metadata':meta[f], 'first72':sample_stats(raw[:72]),'all_p0':sample_stats(raw),
           'picture_split':sample_stats(slots(f,'picture')[:72]),
           'comma_splits':sample_stats(slots(f,'split-comma')[:72]),
           'comma_joins':sample_stats(slots(f,'join-comma')[:72])}
 j=AUD['transfer_status'][f]
 for u,v in [('first72','first72'),('all_p0','whole_P0')]:
  for a,b in [('slots','slots'),('fully_mapped','fully_mapped_profiles'),('same_set','unambiguous_profiles'),
              ('any_match','chapter_any'),('all_match','chapter_all')]:
   assert sites[f][u][a]==j[v][b],(f,u,a)
pool=[z for f in sites for z in slots(f)[:72]]
pall=[z for f in sites for z in slots(f)]
po=[x for x in parsed(pool)if x]
fixed=Counter(tuple(sorted(s))for s in po)
rng=random.Random(4861137)
d=[]
for i in range(8192):
 trans=list(H);rng.shuffle(trans)
 T=str.maketrans(H,''.join(trans))
 d.append(sum(n for o,n in fixed.items() if any(bags(u.translate(T)) in wbag for u in o)))
obs=sum(1 for o in po if o&wbag.keys())
assert (len(pool),len(po),obs,min(d),median(d),max(d),sum(x>=obs for x in d))==(216,79,13,1,13,37,4700)
assert not any(bags('אש')in o for o in parsed(pall))
assert (len(pall),sum(bool(o) for o in parsed(pall)))==(542,172)
# Independently replay the reference synthetic positive control, not an author model.
heb22=''.join(sorted(set(chr(x).translate(suffix) for x in range(0x05d0,0x05eb))))
control_map=dict(zip(heb22,'RXWJIGLH4Q53PM6ONKECFY'))
pt=historical[:72]
ct=[''.join(control_map[x] for x in reversed(t))for t in pt]
ck=solve(ct[:36],pt[:36])
assert len(ck)==1 and set(ck[0])
known=[(c,t)for c,t in zip(ct[36:],pt[36:])if set(c)<=ck[0].keys()]
ok=sum(bags(''.join(ck[0][k]for k in c))==bags(t) for c,t in known)
assert (len(known),ok)==(33,33)
assert not solve(['X','X'],['א','ב'])
out={'font_names':{i:enc[i]for i in (78,116,120)},
     'pdf_words_per_rtl_row':[len(visual),len(wrap)],
     'print_witness_overlap_crypto_and_plain':[over1,over2],
     'print_exact_keys':len(solve(C,P)),'corrected_exact_keys':len(K),'corrected_forced_types':len(stable),
     'corrected_merged_finals_keys':len(solve(C,[u.translate(suffix)for u in V])),
     'one_word_drop_keys':om,
     'posthoc_single_printed_letter_repair_pos_1based_old_new_keycount':rare,
     'cd_header_count':len(meta),'cd_quires':sorted({v['Q']for v in meta.values()}),
     'f107v_header':False,'f107v_p0':False,'witness_paragraphs_words_types_bags_collisions':[len(w['he']),len(historical),len(set(historical)),len(wbag),sum(len(q)>1 for q in wbag.values())],
     'sites':sites,'pooled72':sample_stats(pool),'pooled_all_p0':sample_stats(pall),
     'historical_lexical_null':{'shuffled_letters':H,'trials':len(d),'observed':obs,'min':min(d),'median':median(d),'max':max(d),'ge_observed':sum(x>=obs for x in d)},
     'unsupported_cited_terms':sum(bool(set(s)-set(H))for s in ['הצר','איכר','אור','אויר','אש']),
     'fire_form_hits_all_p0':0,
     'synthetic_known_and_correct_of_test36':[len(known),ok]}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
