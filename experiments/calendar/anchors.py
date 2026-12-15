"""Audits of IVTFF circular labels; no lexical readings are assumed."""
from pathlib import Path
import re,json,hashlib, itertools,collections,math,random,os,csv
BASE=Path(__file__).resolve().parent
ZL=BASE/'ZL3b-n.txt'
if not ZL.exists() and (BASE.parent/ZL.name).exists():ZL=BASE.parent/ZL.name
PATH={'ZL':ZL,'IT':BASE/'IT2a-n.txt','RF':BASE/'RF1b-e.txt'}
HASH={'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','RF':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
signs=['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
folio={'f70v2':11,'f70v1':0,'f71r':0,'f71v':1,'f72r1':1,'f72r2':2,'f72r3':3,'f72v3':4,'f72v2':5,'f72v1':6,'f73r':7,'f73v':8}
fo2=['f71v','f72r1']
numbers=[11,0,1,3,4,5,6,7,8]
def read(v,alt=0):
 p=PATH[v]; assert hashlib.sha256(p.read_bytes()).hexdigest()==HASH[v]
 loci={}
 for row in p.read_text('latin-1').splitlines():
  m=re.match(r'^<([^. >]+)\.(\d+),(.)(..)(?:;.)?>\s*(.*)',row)
  if not m:continue
  f,num,lead,kind,x=m.groups()
  lab=f+'.'+num
  assert lab not in loci
  raw=re.sub(r'<[^>]*>','',x.replace('<->','.').replace('<~>','?'))
  w=re.sub(r'\[([^\]]*)\]',lambda m: m[1].split(':')[alt],raw)
  w=re.sub(r'@(\d+);',lambda m:chr(0xe000+int(m[1])),w)
  w=re.sub(r"[{}!\s]","",w)
  words=tuple(j for j in re.split('[.,]',w) if j)
  clean=''.join(words)
  loci[lab]={'raw':raw,'text':w,'words':words,'join':clean,'page':f,'kind':kind,'n':int(num),'lead':lead}
 return loci
def panels(loci):
 ret={}
 for f in folio:
  bands=[]
  for k,d in loci.items():
   if d['page']==f and d['kind']=='Lz':
    if d['lead']=='@':bands.append([])
    bands[-1].append(k)
  ret[f]=bands
 return ret
def strong(loci):
 # exact; consider unsure explicit choices in sensitivity run
 look=[('doaro','doaro'),('doary','doary'),('stem','doar.*'),('extended','doa[rnm].*'),('neighbour','oalcheol')]
 out={}; 
 for kind in ['whole','Taurus','other zodiac','non-zodiac']:
  a=[]
  for k,x in loci.items():
   f=x['page']
   if kind=='Taurus' and f not in fo2 or kind=='other zodiac' and (f not in folio or f in fo2) or kind=='non-zodiac' and f in folio: continue
   a.extend((k,w) for w in x['words'] if w)
  out[kind]={'words':len(a),'label_loci':len({k for k,w in a if loci[k]['kind']=='Lz'}),'data':{}}
  for name,patt in look:
   match=[(k,w) for k,w in a if re.fullmatch(patt,w)]
   out[kind]['data'][name]={'count':len(match),'locations':match}
  if kind=='Taurus':
   out[kind]['forms_in_concatenated_loci']={name:[k for k,x in loci.items() if x['page'] in fo2 and re.search(patt,x['join'])] for name,patt in look}
 return out
def equality(w):return tuple(w.index(c) for c in w)
def dihedral(l):
 for i,j in itertools.product([-1,1],range(len(l))):
  yield i,j,[l[(i*k+j)%len(l)] for k in range(len(l))]
def families():
 groups={'f67r1_spokes':('f67r1',8,20),'f67r2_red':('f67r2',1,13),'f67r2_faces':('f67r2',52,64),'f67v1_outer':('f67v1',1,13)}
 names={
 'roman_sign':'aries taurus gemini cancer leo virgo libra scorpio sagittarius capricornus aquarius pisces',
 'roman_month':'ianuarius februarius martius aprilis maius iunius iulius augustus september october november december',
 'glyph_3_sign':'ari tau gem can leo vir lib sco sag cap aqu pis',
 'glyph_3_month':'ian feb mar apr mai iun iul aug sep oct nov dec',
 'latin_ordinal':'primus secundus tertius quartus quintus sextus septimus octavus nonus decimus undecimus duodecimus',
 'roman_number':'i ii iii iv v vi vii viii ix x xi xii',
 'roman_alternative':'i ii iii iiii v vi vii viii viiii x xi xii',
 }
 return groups,names
def label12(loci):
 groups,names=families()
 out={}
 for tag,(f,a,b) in groups.items():
  ids=[f+'.'+str(i) for i in range(a,b)]
  assert all(k in loci for k in ids)
  data=[loci[k] for k in ids]
  out[tag]={'kinds':[d['kind'] for d in data]}
  for form in ['join','first','last']:
   seq=[d['join'] if form=='join' else d['words'][0 if form=='first' else -1] for d in data]
   for glyphmode in ['eva','compact']:
    words=[re.sub('ckh|cth|cph|cfh|sh|ch',lambda m:dict(ckh='K',cth='T',cph='P',cfh='F',sh='S',ch='C')[m[0]],w) for w in seq] if glyphmode=='compact' else seq
    tests={}
    for name,candidates in names.items():
     results=[]
     for i,j,plain in dihedral(candidates.split()):
      lens=[len(a)==len(b) for a,b in zip(words,plain)]
      shape=[equality(a)==equality(b) for a,b in zip(words,plain)]
      stable=[g for g,(a,b) in enumerate(zip(words,plain)) if len(a)==len(b) and all(b[k]==b[i] for i,c in enumerate(a) for k in range(i) if a[k]==c)]
      # Number of whole entries representable by a SINGLE deterministic (not necessarily injective) character substitution.
      best=0
      for size in range(len(stable),0,-1):
       for idx in itertools.combinations(stable,size):
        mapping={}; ok=True
        for t in idx:
         for c,d in zip(words[t],plain[t]):
          if mapping.setdefault(c,d)!=d:ok=False;break
         if not ok:break
        if ok:best=size;break
       if best:break
      results.append((sum(lens),sum(shape),best))
     tests[name]={k:max(x[i] for x in results) for i,k in enumerate(['length','shape','shared_deterministic_key'])}
    out[tag][form+'_'+glyphmode]={'tests':tests,'lengths':[len(w) for w in words]}
 return out
if __name__=='__main__':
 data={}
 for version in PATH:
  loci=read(version)
  p=panels(loci)
  calwords=[v['join'] for k,v in loci.items() if v['kind']=='Lz' and v['page'] in folio]
  assert len(calwords)==299
  per={}
  for s in numbers+[2]:
   seq=[v['join'] for k,v in loci.items() if v['kind']=='Lz' and folio.get(v['page'])==s]
   counts=collections.Counter(seq)
   per[signs[s]]={'records':len(seq),'distinct':len(counts),'repeats':{w:c for w,c in counts.items() if c>1}}
  data[version]={'label_loci':len(calwords),'label_types':len(set(calwords)),'individual_signs':per,'band_sizes':{k:list(map(len,v)) for k,v in p.items()},'seven_stars_label':loci['f68r3.11']['raw'],'Bax':strong(loci),'12_sets':label12(loci)}
  print(version,'sign label types:',len(set(calwords)), 'f68r3.11:',data[version]['seven_stars_label'])
  print(data[version]['band_sizes'])
  print('Bax',[(k,d['words'],{z:k2['count'] for z,k2 in d['data'].items()}) for k,d in data[version]['Bax'].items()])
  print('Taurus',data[version]['Bax']['Taurus'])
  for k,d in data[version]['12_sets'].items():
   print(k, d['kinds'], {z:max(v['tests'][z]['shared_deterministic_key'] for key,v in d.items() if key!='kinds') for z in d['join_eva']['tests']})
 (BASE/'anchors.json').write_text(json.dumps(data,indent=2))
