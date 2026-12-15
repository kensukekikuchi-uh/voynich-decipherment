#!/usr/bin/env python3
"""R72 source-bound counts and finite diagnostic subkey, not an Arabic decoder."""
from collections import Counter, defaultdict
import argparse, csv, hashlib, itertools, json, re
from pathlib import Path
import unicodedata as U

HERE=Path(__file__).resolve().parent
LOCKS={
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
}
RAW_LEDGER='c785ac0ec762350d46cb8f3555b664a2bcb4366b24109cad27d170b959ba316e'
PAGES={'f2r':(1,8,'P0'),'f3r':(1,8,'P0'),'f67v1':(17,24,'Ro')}
CODE = {'ch': ('ق',), 'o': ('ا','ح','ه'), 'r': ('ر',), 'l': ('ا',), 'y': ('و','ى')}
WIDE = dict(CODE, ch=('ق','قا','قع'), r=('ر','ا'), l=('ا','ع','ء','ال'))
SAMPLES={
 'f2r.3.5-T1-positive': (('ch','o','r'),'قار'),
 'f2r.3.6-T1': (('ch','y'),'قاء'),
 'f2r.5.6-T1': (('ch','o','l'),'قاء'),
 'f2r.7.5-T1': (('ch','o','l'),'قاع'),
 'f67v1-ray1.4-T2': (('ch','y'),'قاع'),
 'f67v1-ray2.2-T2': (('ch','y'),'قاء'),
}
# The T2 names above are article row IDs. Native alignment is .17 suffix and .18 complete respectively.
def sha(b):
 return hashlib.sha256(b).hexdigest()
def norm_ar(s):
 return ''.join(c for c in U.normalize('NFC',s) if c!='\u0640'
  and not '\u064b'<=c<='\u065f' and c!='\u0670' and U.category(c)!='Cf')
def slug(s):
 return sha(s.encode())[:20]
def read_tsv(path):
 with path.open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def project(rows):
 return [dict(table=r['table'],unit=r['unit'],row=r['row'],
         roman_id=slug(U.normalize('NFC',r['roman'])),
         arabic_id=slug(norm_ar(r['arabic'])) if r['arabic']!='-' else '-',
         disposition=r['disposition']) for r in rows]
def summary(rows):
 c=Counter(r['disposition'] for r in rows)
 words=defaultdict(list)
 for r in rows:
  if r['arabic_id']!='-': words[r['roman_id']].append(r)
 mix=[]
 for k,v in words.items():
  a=Counter(x['arabic_id'] for x in v)
  if len(a)>1: mix.append(dict(roman_id=k,arabic_class_sizes=sorted(a.values()),
   entries=[f"{x['table']}/{x['unit']}/{x['row']}" for x in v],min_changed=len(v)-max(a.values())))
 return dict(total=len(rows),by_unit=[sum(int(r['unit'])==i for r in rows) for i in range(1,8)],
    disposition=dict(c),distinct_roman=len(words),roman_types_repeated=sum(len(v)>1 for v in words.values()),
    non_unique=mix,least_errors_deterministic_unconditioned=sum(x['min_changed'] for x in mix))
def render(atoms,key):
 return {''.join(a) for a in itertools.product(*(key[x] for x in atoms))}
def branch_query(target, atoms, key):
 # Independent boolean of the explicit finite enumeration. No lexicon or filled blanks.
 starts={0}
 for a in atoms:
  starts={j+len(c) for j in starts for c in key[a] if target.startswith(c,j)}
 return len(target) in starts
def parse(path):
 b=path.read_bytes()
 assert sha(b)==LOCKS[path.name],path
 dat={}
 for ln in b.decode().splitlines():
  mat=re.match(r'^<(f[^.,]+)\.(\d+),.(P0|Ro)>\s*(\S.*)$',ln)
  if mat: dat[mat[1],int(mat[2]),mat[3]]=mat[4]
 return dat
def split(text,comma):
 # Marked bracket/brace contents (e.g. {cto}, [o:a]) travel intact and do not become assured tokens.
 text=re.sub('<->|<~>', '.', text)
 text=re.sub(r'<[^<>]*>','',text)
 text=text.replace(',', '.' if comma=='split' else '')
 return [x for x in re.split(r'[.\s]+',text) if x]
def loci(d,folio):
 a,b,ty=PAGES[folio]
 return [(i,d[folio,i,ty]) for i in range(a,b)]
def scan(d,folio):
 assertions={}
 for comma in ['join','split']:
  hits={w:[] for w in ['chor','chol','chy','daiin']}
  counts=[];groups=[];suffix_chy=[]
  for n,line in loci(d,folio):
   g=split(line,comma);counts.append(len(g));groups.append(g)
   for i,w in enumerate(g,1):
    if w in hits:
     hits[w].append([f'{folio}.{n}',i,g[i] if i<len(g) else None])
    if w!='chy' and re.fullmatch('[a-z]+',w) and w.endswith('chy'):
     suffix_chy.append([f'{folio}.{n}',i,w])
  assertions[comma]=dict(groups_by_line=counts,n=sum(counts),
      plain_groups=sum(bool(re.fullmatch('[a-z]+',x)) for g in groups for x in g),whole=hits,nonwhole_suffix_chy=suffix_chy)
 return assertions
def optional_path(d,n):
 return d/n if (d/n).is_file() else d/'calendar'/n
def main():
 p=argparse.ArgumentParser()
 p.add_argument('transcripts',type=Path)
 p.add_argument('--full-author-rows',type=Path,help='optional exact manually transcribed normalized source data')
 p.add_argument('--make-ledger',action='store_true')
 ns=p.parse_args()
 if ns.full_author_rows:
  assert sha(ns.full_author_rows.read_bytes())==RAW_LEDGER
  stats=project(read_tsv(ns.full_author_rows))
 else:
  if ns.make_ledger: p.error('--make-ledger requires --full-author-rows')
  stats=read_tsv(HERE/'entries.tsv')
 if ns.make_ledger:
  o=csv.DictWriter(__import__('sys').stdout,fieldnames=list(stats[0]),delimiter='\t',lineterminator='\n')
  o.writeheader();o.writerows(stats);return
 assert stats==read_tsv(HERE/'entries.tsv')
 assert len(stats)==95 and len({(r['table'],r['unit'],r['row']) for r in stats})==95
 statements={k:summary([r for r in stats if r['table']==k]) for k in ['f2r','f67v1']}
 statements['combined_where_same_roman']=summary(stats)
 statements['combined_where_same_roman'].pop('by_unit')
 variants={
   m:{s:{'target':target,'output_set':sorted(render(atoms,key)),
     'literal':target in render(atoms,key)} for s,(atoms,target) in SAMPLES.items()}
   for m,key in [('fixed_fig5_fig7',CODE),('wider_literals_fig5_fig6_fig7_p97',WIDE)]
 }
 for name,key in [('fixed_fig5_fig7',CODE),('wider_literals_fig5_fig6_fig7_p97',WIDE)]:
  for s,(atoms,target) in SAMPLES.items():
   assert variants[name][s]['literal']==branch_query(target,atoms,key)
  assert branch_query('قار',('ch','o','r'),key)
  assert not branch_query('قار',('r','o','ch'),key)
  assert not branch_query('قال',('ch','o','r'),key)
 scans={n:{folio:scan(d,folio) for folio in PAGES} for n in LOCKS for d in [parse(optional_path(ns.transcripts,n))]}
 print(json.dumps(dict(printed_in_article=statements,isolated_subkey_tests=variants,scans=scans),indent=2,
       ensure_ascii=False,sort_keys=True))
if __name__=='__main__':
 main()
