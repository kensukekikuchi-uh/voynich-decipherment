#!/usr/bin/env python3
"""Recheck fixed R72 ledger, one externally cross-checked typesetting correction, and native grouping."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse,csv,hashlib,itertools,json,re,unicodedata as U

SOURCE_SHA='c785ac0ec762350d46cb8f3555b664a2bcb4366b24109cad27d170b959ba316e'
CORR=('f67v1','4','3')
TYPES={
  "ZL3b-n.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
  "IT2a-n.txt":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
  "RF1b-er.txt":"eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"
}
STRICT={'ch':['ق'],'o':['ح','ا','ه'],'l':['ا'],'r':['ر'],'y':['و','ى']}
WIDE={**STRICT,'ch':['ق','قا','قع'],'r':['ر','ا'],'l':['ا','ع','ء','ال']}
SCANS={
 'f2r':([1,2,3,4,5,6,7],'P0'),
 'f3r':([1,2,3,4,5,6,7],'P0'),
 'f67v1':(list(range(17,24)),'Ro')
}
SAMPLES=[
 ('r-pos','chor','قار'),('r-pos-reversed','chor','قار'), # reversed atoms are set separately below
 ('r-neg-last','chor','قال'),
 ('T1-5-6','chol','قاء'),('T1-7-5','chol','قاع'),
 ('T1-5-6-if-final-r','chor','قاء'),('T1-7-5-if-final-r','chor','قاع'),
 ('T1-3-6','chy','قاء'),('T2-1-4','chy','قاع'),('T2-2-2','chy','قاء')
]
def sha(b):
 return hashlib.sha256(b).hexdigest()
def nfc(s):
 return U.normalize('NFC',s)
def norm(s,mode):
 v=nfc(s);out=''
 for c in v:
  if c=='ـ' or U.category(c)=='Cf': continue
  u=ord(c)
  if mode=='original' and (0x64b<=u<=0x65f or u==0x670):continue
  if mode=='keep_hamza' and (0x64b<=u<=0x652 or u==0x670):continue
  out+=c
 return out
def id_hash(s):return sha(s.encode('utf-8'))[:20]
def rows(path):
 with path.open('r',encoding='utf-8',newline='') as f:
  return list(csv.DictReader(f,delimiter='\t'))
def assess(data,mode):
 v=defaultdict(Counter);u=defaultdict(list)
 for r in data:
  if r['arabic']=='-':continue
  roman=nfc(r['roman'])
  v[roman][norm(r['arabic'],mode)]+=1
  u[roman].append([r['unit'],r['row']])
 non_unique={}
 for roman,counts in sorted(v.items()):
  if len(counts)>1:
   non_unique[roman]={"rows":u[roman],"multiplicities":sorted(counts.values()),
        "lost":sum(counts.values())-max(counts.values())}
 return {"final_rows":len(data),"final_by_unit":[sum(r['unit']==str(i) for r in data) for i in range(1,8)],
         "arabic_rows":sum(sum(c.values()) for c in v.values()),"roman_types":len(v),
         "repeated_types":sum(sum(c.values())>1 for c in v.values()),"non_unique":non_unique,
         "min_lost":sum(x['lost'] for x in non_unique.values())}
def toks(raw,split_comma):
 # New lexer: treat only punctuation OUTSIDE IVTFF alternatives/ligature groups as space;
 # treat drawing gap tags as group separators, preserve unknown tokens, not a grammar.
 raw=re.sub(r'<([^>]*)>',lambda m:'.' if m[1] in ('-','~') else '',raw.strip())
 out=[]; active=[];pol=0
 for c in raw:
  if c in '[{':pol+=1
  if c in ']}':pol-=1
  if pol==0 and (c==' ' or c=='.' or (split_comma and c==',')):
   if active:out.append(''.join(active));active=[]
  elif pol==0 and c==',': continue
  else:active.append(c)
 if active:out.append(''.join(active))
 return out
def native(p,n,s):
 path=p/n if (p/n).is_file() else p/'calendar'/n
 raw=path.read_bytes();assert sha(raw)==s
 fields={}
 for line in raw.decode('latin1').splitlines():
  a,b,c=line.partition('>')
  if not b or not a.startswith('<') or ',' not in a:continue
  locus,tag=a[1:].split(',',1)
  fol,_,num=locus.rpartition('.')
  if fol in SCANS and num.isdecimal() and int(num) in SCANS[fol][0] and tag[1:]==SCANS[fol][1]:
   assert locus not in fields
   fields[locus]=c.strip()
 S={}
 for fol,(lins,typ) in SCANS.items():
  S[fol]={}
  for mode,split in [('join',False),('split',True)]:
   rec={f'{fol}.{i}':toks(fields[f'{fol}.{i}'],split) for i in lins}
   hits={w:{i:[n+1 for n,v in enumerate(z) if v==w] for i,z in rec.items() if w in z} for w in ['chol','chor','chy']}
   maybe={i:[w for w in z if w!='chy' and w.endswith('chy') and re.fullmatch('[a-z]+',w)] for i,z in rec.items()}
   S[fol][mode]={'groups':sum(map(len,rec.values())), 'whole':hits,
                 'suffix_chy':{k:v for k,v in maybe.items() if v}}
   if fol=='f2r':
    S[fol][mode]['first_group']=rec['f2r.1'][0]
    S[fol][mode]['targets_5_and_7']={k:[w for w in rec[k] if w.startswith('chol')] for k in ['f2r.5','f2r.7']}
 return S
def atoms(raw):
 return ('ch',*tuple(raw[2:]))
def emits(parts,k):
 return {''.join(v) for v in itertools.product(*(k[c] for c in parts))}
def dist(a,b):
 last=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  cur=[i]
  for j,y in enumerate(b,1):
   cur.append(min(last[j]+1,cur[j-1]+1,last[j-1]+(x!=y)))
  last=cur
 return last[-1]
def main():
 a=argparse.ArgumentParser()
 for k in ('author_tsv','published_ledger','transcript_dir'):a.add_argument(k,type=Path)
 p=a.parse_args()
 assert sha(p.author_tsv.read_bytes())==SOURCE_SHA
 data=rows(p.author_tsv)
 original_rows=rows(p.published_ledger)
 copied=[{**r} for r in data]
 assert len(copied)==95 and len(original_rows)==95
 for rr,b in zip(copied,original_rows):
  assert all(rr[k]==b[k] for k in ('table','unit','row','disposition'))
  assert id_hash(nfc(rr['roman']))==b['roman_id']
  assert (id_hash(norm(rr['arabic'],'original')) if rr['arabic']!='-' else '-')==b['arabic_id']
  if (rr['table'],rr['unit'],rr['row'])==CORR:
   assert rr['arabic']=='قفادة'
   rr['arabic']='ققادة'
 before_after={}
 for name,rs in [('original',data),('correct_one_printed_row',copied)]:
  before_after[name]={}
  for tab in ['f2r','f67v1']:
   q=[x for x in rs if x['table']==tab]
   before_after[name][tab]={m:assess(q,m) for m in ['original','keep_hamza','retain_all_marks']}
 adjusted=[x for x in copied if (x['table'],x['unit'],x['row'])!=CORR and x['table']=='f67v1']
 bs={}
 for m,k in [('narrow',STRICT),('generous',WIDE)]:
  bs[m]={}
  for nm,w,out in SAMPLES:
   part=('r','o','ch') if nm=='r-pos-reversed' else atoms(w)
   bs[m][nm]=out in emits(part,k)
 print(json.dumps({
  "matching_projected_rows":95,
  "ledger_replication_and_correction":before_after,
  "drop_probable_type_error_4_3":assess(adjusted,'keep_hamza'),
  "known_spellings":{
   "Q_A_rows_f2r":{'5/6':'قاء','7/5':'قاع'},
   "unaltered_key_short_vowels_only_cannot_add_initial_lam_or_replace_hamza_by_ayn": {
    'from_qa_hamza_to_liqa':dist('قاء','لقاء'),
    'from_qa_ayn_to_liqa':dist('قاع','لقاء')}},
  "finite_diagnostic_only":bs,
  "transcription_checks":{n:native(p.transcript_dir,n,s) for n,s in TYPES.items()}
 },ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
