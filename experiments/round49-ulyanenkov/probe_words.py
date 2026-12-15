#!/usr/bin/env python3
"""Predesignated literal form and historical spelling counts; no semantic classification."""
import json,re,sys,hashlib
from collections import Counter
from pathlib import Path
from lxml import html
P,T,R=map(Path,sys.argv[1:4])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'PLAN.md')=='e2529657c48272ec23a1750d726a39232bb17ed11d260189de9df475532e502f'
F={
 'ZL': ('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT': ('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
H={'f13r','f13v','f39r','f39v','f105r','f105v'}
rowpat=re.compile(r'^<(f\d+[rv][\d]*)\.(\d+),.P0>\s*(.+?)\s*$')
excl={11,17,33,70,78,100}
def group(file):
 a=[]
 for line in file.read_text(encoding='latin1').splitlines():
  m=rowpat.fullmatch(line)
  if not m:continue
  page,ln,raw=m.groups()
  dot=re.sub(r'^(?:<%>)|(?:<\$>)$','',raw)
  so=[s.strip('.').split('.') for s in dot.split('<->')]
  a.extend((page,int(ln),sub+1,words)for sub,words in enumerate(so))
 return a
def table(a):
 exact=Counter()
 lengths7=Counter()
 prefix=Counter()
 pos={}
 split=[]
 for f,l,i,words in a:
  for j,w in enumerate(words,1):
   if not re.fullmatch('[a-z]+',w): continue
   exact[w]+=1
   lengths7[len(w),'y' if w.endswith('y') else 'other']+=1
   if w.startswith('shcph'):
    prefix[w]+=1
    pos.setdefault(w,[]).append([f,l,i,j])
   if w=='shcph' and j<len(words) and words[j]=='y':split.append([f,l,i,j])
 return {'valid_tokens_total':sum(exact.values()),'faces_with_valid_tokens':len({f for f,l,i,W in a if any(re.fullmatch('[a-z]+',w)for w in W)}),
 'exact_counts':{w:exact[w]for w in ['shcph','shcphy','chockhol']},
 'literal_prefix_counts':dict(sorted(prefix.items())),'literal_prefix_locations':pos,'strict_dot_base_then_y':split,
 'same_letter_length_terminal_y':[lengths7[len('shcphy'),'y'],sum(n for (l,a),n in lengths7.items()if l==len('shcphy'))]}
trans={}
for code,(f,h) in F.items():
 assert sha(T/f)==h
 a=group(T/f)
 trans[code]={'six_fixed_faces':table([u for u in a if u[0]in H]),
              'by_held_face':{n:table([u for u in a if u[0]==n]) for n in sorted(H)},
              'f11v_first_two':table([u for u in a if u[0]=='f11v' and u[1]<=2]),
              'corpus_without_named_training_leaves':table([u for u in a if int(re.match(r'f(\d+)',u[0])[1]) not in excl]),
              'all_p0':table(a),
              'f17v3_text': next(w for f,l,j,w in a if (f,l,j)==('f17v',3,1))}
 assert trans[code]['f17v3_text'][4]=='chockhol'
Q=R/'guten.html'
assert sha(Q)=='c980b6a9f11aa45e3a5d13a68a2b7cba15fd1bfab500ba4aa5d26a7f1aceb13e'
root=html.fromstring(Q.read_bytes(),parser=html.HTMLParser(encoding='UTF-8'))
cells=root.xpath('//td[@class="maintext"]')
for z in cells:
 for x in z.xpath('.//a[@class="tag" or @class="tag conjecture"] | .//span[@class="pagenum"] | .//span[@class="linenum"]'):x.drop_tree()
def lexical(s):
 return re.findall(r'[^\W\d_]+',s.casefold(),re.UNICODE)
words=[tok for z in cells for tok in lexical(z.text_content())]
ret=['retort','retorte','retorts','retortes','retortat']
alt=[w for w in sorted(set(words))if re.fullmatch(r'a?l[ei]m+b[ei](?:k|c)(?:e|es|s)?',w)]
c=Counter(words)
hist={'source':'Furnivall, Quinte Essence revised text; maintext cells only',
      'cell_count':len(cells),'tokens':len(words),'exact_orthographic_family':{w:c[w]for w in ret},
      'alembic_family_literal':{w:c[w]for w in alt},
      'non_neutral_editors_reconstruction_warning':'HTML italics mark expanded abbreviations, not in-autograph literal character casing; modern apparatus excluded.',
      'source_sha':sha(Q)}
J=R/'baker-mirror.html'
assert sha(J)=='902f4f8b7f790838d4ed2906722646da09e2bc1246aee1c8fd0b5f7baf395762'
z=html.fromstring(J.read_bytes(),parser=html.HTMLParser(encoding='UTF-8')).text_content()
spellings=[]
for term,needle,expected in [('Retort','named a Crooked Body or Retort','19'),('Retortes','named Retortes','34')]:
 at=z.index(needle)
 pg=list(re.finditer(r'\bPage[ \t\r\n]+(\d+)',z[:at]))[-1][1]
 assert pg==expected
 spellings.append({'literal_form':term,'page':int(pg),'use':'vessel noun'})
hist['baker_1576_later_anchor']={'transcription_sha':sha(J),'attested_forms':spellings,
  'limit':'public edition transcription, not independently read against a physical scan; these attest English forms, not manuscript semantics'}
print(json.dumps({'held_fixed_faces':sorted(H), 'trans':trans,'history':hist},ensure_ascii=False,indent=2,sort_keys=True))
