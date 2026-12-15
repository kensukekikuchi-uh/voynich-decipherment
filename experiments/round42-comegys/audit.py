"""Test the literal 2022 comparison chart as a hypothesis, not an author translation."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import os,json,hashlib,unicodedata,re
root=Path(os.environ['VOY_MARG_DATA'])
alphabet="abcdefghijklmnopqrstuvxyz"
values="a d c s c ts ch r/i/ç i s tl e ts o o ts t l/r l tl a~ ~ x y tl".split()
key={k:tuple(v.split('/')) for k,v in zip(alphabet,values,strict=True)}
assert len(key)==25 and key['n']==('o',)
tails=('k','t','z','qr','qs')
@lru_cache(None)
def spell(w,with_h=False):
 if not w:return ('',)
 return tuple(k+a for k in sorted(key) for val in key[k]+(('h',) if with_h and k in 'rs' else ()) if w.startswith(val) for a in spell(w[len(val):],with_h))
def encode(s):
 return sorted({''.join(x) for x in product(*(key[c] for c in s))})
assert set(spell('tl'))==set(tails)
for x in ('acatl','ocelotl','xochitl','ati'):
 assert spell(x) and all(x in encode(s) for s in spell(x))
def read_sheet(p):
 raw=p.read_text()
 row=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw).group(1))['props']['pageProps']['data']
 assert str(row['book_number'])=='11' and 'm42get'+row['folio']==p.stem
 for lg in ('nahuatl','spanish'):
  tx=[t for t in row['texts'].get(lg+'_col',()) if t.get('type')=='transcription']
  if not tx:continue
  assert len(tx)==1
  yield lg,tx[0]['markdown']
def words(s,clean):
 if clean:
  s=re.sub(r'(?m)^\[\^.*$', '',s)
  s=re.sub(r'\S*\[.*?\]\S*',' ',s,flags=re.S)
 s=unicodedata.normalize('NFC',s.lower())
 s=''.join(c if (unicodedata.category(c).startswith('M') or 'LATIN' in unicodedata.name(c,'') and c.isalpha()) else ' ' for c in s)
 return s.split()
def hist_summary(ws):
 ts=[w for w in ws if w.endswith('tl')]
 n=sum(1 for w in ws if spell(w))
 return dict(N=len(ws),tl=len(ts),kinds=len(set(ts)),spell=n,tl_spell=sum(bool(spell(w)) for w in ts),
  with_h=sum(bool(spell(w,True)) for w in ws),with_h_tl=sum(bool(spell(w,True)) for w in ts),
  impossible_alphabet=sum(not set(w)<=set(''.join(values).replace('/','')) for w in ws))
def prop(flags):
 return dict(N=sum(r['N'] for r in flags.values()),tl=sum(r['tl'] for r in flags.values()),
  any=sum(bool(r['tl']) for r in flags.values()),surfaces=len(flags))
def get_hist():
 out={};titles=[]
 for start in [117,196]:
  for lg in ('nahuatl','spanish'):
   for clean in (False,True):
    names=[str(i)+s for i in range(start,start+10) for s in 'rv']
    rows={};texts={};digests={}
    for pos in names:
     data=dict(read_sheet(root/('m42get'+pos+'.html'))).get(lg)
     if data is None:continue
     digests[pos]=hashlib.sha256(data.encode()).hexdigest()
     texts[pos]=ws=words(data,clean)
     rows[pos]=hist_summary(ws)
    if lg=='nahuatl' and not clean:
     s=texts[names[0]]
     titles.extend(list(dict.fromkeys(w for w in s if len(w)>=3 and spell(w)))[:2])
     titles.extend([next((w for w in s if w.endswith('tl')),'-')])
    out[f'{start}.{lg}'+('.clean' if clean else '')]=dict(total=hist_summary(sum(texts.values(),[])),pages=prop(rows),by_page=rows,sha256=digests)
 return out,titles
def source(vers):
 for ln in (root/vers).read_text('latin1').splitlines():
  if h:=re.match(r'<(f[^.>]+)>.*?\$I=(\w)',ln): folio,reg=h.groups()
  if not (m:=re.match(r'<(f[^.>]+\.\d+),.(\w\w)>\s*(.*)',ln)):continue
  loc,typ,s=m.groups()
  assert loc.partition('.')[0]==folio
  if loc=='f89v2.26':continue
  ix=['ALL']
  if reg=='H' and typ.startswith('P'):ix+=['H.P']
  if reg=='H' and typ=='P0':ix+=['H.P0']
  if reg=='P' and typ=='Lf':ix+=['P.Lf']
  s=re.sub('<![^>]*>','',s).replace('<%>','').replace('<$>','').replace('<->','.')
  for num,w in enumerate(s.split('.'),1):
   if w:yield ix,folio,loc+'.'+str(num),w
def rawkeys(vers,targets):
 cnt=defaultdict(Counter);cases=defaultdict(list);fits=defaultdict(Counter);hist=defaultdict(lambda:defaultdict(Counter)); anymap=defaultdict(set)
 for w in targets:
  for s in spell(w):anymap[s].add(w)
 for ix,f,loc,w in source(vers):
  strict=all(c in key for c in w)
  terminal=bool(strict and w.endswith(tails))
  for group in ix:
   c=cnt[group];c['units']+=1
   if strict:c['N']+=1
   if terminal:c['tl']+=1
   hist[group][f]['N']+=strict;hist[group][f]['tl']+=terminal
   if not strict or 'u' in w or 'v' in w or terminal:
    c['loose']+=1+w.count(',')
   if set(w)<=set(alphabet+',') and not set(w)&set('uv'):
    c['medium']+=sum(b.endswith(tails) for b in w.split(','))
   else:c['medium']+=1+w.count(',')
   if not strict:c['uncertain']+=1
   if terminal:
    trail=next(t for t in tails if w.endswith(t));c['end_'+trail]+=1
    if group=='H.P0' or group=='P.Lf':cases[group].append({'at':loc,'eva':w})
   if w in anymap:
    for target in anymap[w]:
     fits[target][group]+=1
  if strict and w in anymap:
   for target in anymap[w]:cases[target].append(dict(at=loc,eva=w))
 return dict(group=cnt,distribution={g:prop(rows) for g,rows in hist.items()},first_examples={k:v[:6] for k,v in cases.items()},found=fits)
def main():
 hist,titles=get_hist()
 targets=['auiacaxochitl','cahuitl','ocelotl','acatl','yehuatl','xochitl','chalchiuhocoxochitl']+titles
 out={}
 for w in targets:
  forms=spell(w)
  assert not w.endswith('tl') or all(s.endswith(tails) for s in forms)
  out[w]=dict(n=len(forms),n_h=len(spell(w,True)),first=forms[:4])
 records={v:rawkeys(v,targets) for v in ('ZL3b-n.txt','IT2a-n.txt')}
 artifact=dict(historical=hist,examples=out,florentine_first=titles,ms408=records)
 print(json.dumps(artifact,indent=2,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
