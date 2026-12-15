"""An independent R64 source-locus count with Rosettes and nonempty-left sensitivities."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re

ROOT='c43c205278e508663f9162aaa7c9fa66e30b88edc6b5d59ed11c6cc69149f93a'
FOLIO=re.compile(r'^f([0-9]+)[rv][0-9]*$')
LOC=re.compile(r'^<([^.>,]+)\.([0-9]+),.([A-Za-z0-9]+)>\s*(.*)$')
CLEAR=re.compile('[a-z]+')
TRAIN={30,99}
END='ldy'
KNOWN=('oldy','okoldy','otoldy','sheoldy')
EXACT={'lentibus','olentibus','colentibus','ovulentibus','oculenti','oculentum','bovinum','bobium'}
def pin(p,h):
 b=p.read_bytes()
 assert sha256(b).hexdigest()==h,p
 return b

def parse(text,soft=False,ros=False,minor_boundary=False):
 by=[]
 for s in text.splitlines():
  m=LOC.fullmatch(s)
  if not m: continue
  fol,loc,typ,t=m.groups()
  q=FOLIO.fullmatch(fol)
  if not (q or ros and fol=='fRos'):continue
  pole=int(q[1]) if q else 'Rosettes'
  # <-> is retained as a written interruption. The supplementary arm separately
  # retains the ambiguous graphic/drawing separation <~> as the same barrier.
  if minor_boundary:t=t.replace('<~>','.')
  t=t.replace('<->','.')
  t=re.sub(r'<[^<>]*>','',t)
  if soft:
   t=re.sub(r'\[([^]:|]*)(?:[:|][^]]+)\]',r'\1',t)
   t=t.replace(',','.')
  for j,w in enumerate((v for v in t.strip().split('.') if v),1):
   if CLEAR.fullmatch(w):
    by.append((pole,fol,f'{fol}.{loc}',typ,j,w))
 return by

def ords(rows,known=True):
 found={}
 for r in rows:
  if r[0] in TRAIN or r[0] in found:continue
  if (r[-1] in KNOWN) if known else r[-1].endswith(END):found[r[0]]=r
  if len(found)>=2:break
 return list(found.values())

def summary(rows):
 total=Counter(w[-1] for w in rows)
 held=Counter(w[-1] for w in rows if w[0] not in TRAIN)
 p0=Counter(w[-1] for w in rows if w[3]=='P0')
 a=lambda d:sum(v for k,v in d.items()if k.endswith(END))
 return dict(eligible=len(rows),total=a(total),types=sum(k.endswith(END) for k in total),bare=total[END],
  nonempty_left=a(total)-total[END],p0=a(p0),existing_whole_form=sum(held[k]for k in KNOWN),held=a(held),held_nonempty_left=a(held)-held[END],
  existing_whole_form_types=sum(held[k]>0 for k in KNOWN),
  existing_word_lists=[(k,held[k])for k in KNOWN])

def latin(paths):
 counts=Counter()
 matches=defaultdict(list)
 exact=Counter()
 for p in paths:
  with p.open(encoding='utf-8') as f:
   for line in f:
    if line.startswith('#'):continue
    spl=line.rstrip('\n').split('\t')
    if len(spl)!=10 or not spl[0].isdigit():continue
    word=spl[1].casefold();lemma=spl[2].casefold()
    fs=dict(k.split('=',1) for k in spl[5].split('|') if '=' in k)
    case=set(fs.get('Case','').split(','))
    number=set(fs.get('Number','').split(','))
    same=bool(case) and case <= {'Abl','Dat'} and number=={'Plur'}
    counts['all']+=1
    if same:counts['annotated_dat_abl_plur']+=1
    if word in EXACT:exact[word]+=1
    for tail in ('lentibus','entibus','ibus'):
     if word.endswith(tail):
      counts[tail]+=1
      counts[tail+'_grammatical']+=int(same)
      if tail=='lentibus':matches[word].append(lemma)
 return counts,{w:counts for w,counts in exact.items()},dict(sorted(matches.items()))

def main():
 a=ArgumentParser()
 a.add_argument('frozen',type=Path)
 a.add_argument('cached_inputs',type=Path)
 s=a.parse_args()
 r=s.frozen
 hs=pin(r/'SHA256SUMS',ROOT).decode().splitlines()
 assert len(hs)==13
 for line in hs:
  h,name=line.split(maxsplit=1)
  pin(r/name,h)
 p=s.cached_inputs
 pins={}
 for l in (r/'INPUTS.tsv').read_text().splitlines():
  if l and not l.startswith('#'):
   _,f,h,_=l.split('\t');pins[f]=h
 for n,h in pins.items():pin(p/n,h)
 print('original 13/13 and input manifest source files',len(pins),'verified')
 for n,expect in [('ZL3b-n',(250,97,37,235)),('IT2a-n',(274,101,41,257)),('RF1b-er',(288,117,41,270)),('VT0e-n',(274,101,41,257))]:
  txt=(p/(n+'.txt')).read_bytes().decode('latin1')
  main=parse(txt)
  v=summary(main)
  assert tuple(v[k]for k in ('total','types','existing_whole_form','held'))==expect
  for on in (False,True):
   incl=parse(txt,on,True)
   special=[r for r in incl if r[0]=='Rosettes']
   wider=parse(txt,on,True,True)
   base=parse(txt,on,False,False)
   print(n,'soft',on,'numbered faces',summary(base))
   print(n,'soft',on,'with fRos',summary(incl),'extra fRos -ldy',[(r[2],r[3],r[-1])for r in special if r[-1].endswith(END)],
       'fRos total eligible',len(special),'only <~> alternative delta in totals',
       summary(wider)['total']-summary(incl)['total'])
  print(n,'fixed ZL loci reviewed')
  for f,l,g in [('f13r','f13r.9',1),('f22r','f22r.11',5),('f99v','f99v.14',1)]:
   z=[r[-1]for r in main if r[1]==f and r[2]==l and r[4]==g]
   print(n,l,g,z)
  print(n,'first known-form site by folio rule',ords(main))
 for b in ('udante','ittb'):
  files=[p/f'la_{b}-ud-{sp}.conllu' for sp in ('train','dev','test')]
  z,h,k=latin(files)
  print(b,dict(sorted(z.items())),h,k)
  assert not h and z['lentibus']==z['lentibus_grammatical'] and z['entibus']==z['entibus_grammatical']
 print('No lexical reading or contents inferred from the input shapes.')
if __name__=='__main__':main()
