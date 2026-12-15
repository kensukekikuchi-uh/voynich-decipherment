"""Fixed Per-Ankh examples and independent yer-reconstruction test; no third-party code execution."""
import gzip, hashlib, json, os, re, subprocess, sys
from pathlib import Path
def main():
 d=Path(os.environ['VOY_MARG_DATA'])
 files=json.loads(Path('sources.json').read_text())
 for f,p in files.items():
  name=d/f
  if '--get' in sys.argv and not name.exists():
   data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',p['url']])
   assert hashlib.sha256(data).hexdigest()==p['sha256'], f
   with name.open('xb') as out: out.write(data)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==p['sha256'],f
 out={}
 import ast,random,collections,statistics
 from collections import Counter,defaultdict
 assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='ce327935df8d8f01308b8e646a9fb2def1776d423d3f91ff24cf1879d877f219'
 data={a.targets[0].id:ast.literal_eval(a.value) for a in ast.parse((d/'m51pa1.py').read_text()).body if isinstance(a,ast.Assign)}
 legend=data['PER_ANKH_DATABASE']
 allowed={s.upper() for s in data['ALLOWED_ONSETS']}
 vowels=set('АОУЕИЫ')
 soft=set('ЗМДЦ')
 values=set(legend.values())
 def restore(raw):
  # Use uppercase input, in keeping with the published mapping.
  return ''.join(c if c in vowels or (i+1<len(raw) and (raw[i+1] in vowels or raw[i:i+2] in allowed))
   else c+('ь' if i+1<len(raw) and c in soft else 'ъ')
   for i,c in enumerate(raw))
 def code(w,key=legend):
  return ''.join(key[c] for c in w.lower())
 given={f:(d/('m51pa%d.txt'%i)).read_text().split() for i,f in enumerate(('f1r','f1v','f2r'),4)}
 assert all(set(w)<=set(legend) for ws in given.values() for w in ws)
 out['examples']={f:[[w,code(w),restore(code(w))] for w in ws] for f,ws in given.items()}
 out['examples']['joined_codes']={w:[code(w),restore(code(w))] for w in ['cth','cfh','cfhar','ch','sh']}
 spoken='КОСИЦЫ'
 assert spoken in (d/'m51pa3.md').read_text() and 'КъСьХСИ' in (d/'m51pa3.md').read_text()
 letters={v for k,v in legend.items() if k.isalpha()}
 out['attainable']={'values':''.join(sorted(values)),'alphabetic_only':''.join(sorted(letters)),
   'missing_for_kositsy_any_key':sorted(set(spoken)-values),'missing_for_kositsy_from_letters':sorted(set(spoken)-letters)}
 def ivtff(suffix):
  for ln,t in enumerate((d/suffix).read_text(encoding='latin1').splitlines(),1):
   m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
   if not m:continue
   loc,kind,s=m.groups()
   s=s.replace('<->','.').replace('<~>','.')
   s=re.sub(r'<[^>]*>','',s).strip()
   s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
   s=s.translate(str.maketrans('','','{}!\'')) # unknowns retained
   yield loc,kind,s,ln
 def normalize(w):
  return w.lower().translate(str.maketrans({'і':'и','ѹ':'у','ꙋ':'у','ꙑ':'ы'})).upper()
 def noyer(w):
  return w.replace('Ь','').replace('Ъ','')
 def corpus(file):
  included=[]
  totals=Counter();origins=Counter();ks=Counter();witness={}
  for line in (d/file).read_text().splitlines():
   if line.startswith('# source = '): src=line[11:].split(',')[0]
   if line.startswith('# sent_id = '): sent=line[12:]
   if not line or not line.split('\t')[0].isdigit():continue
   no,form,lemma,*_=line.split('\t');tok=normalize(form);base=noyer(tok)
   totals['all']+=1
   if tok==spoken:ks['published_form']+=1
   if tok.startswith('КОСИЦ') or normalize(lemma).startswith('КОСИЦ'):ks['stem_or_lemma']+=1
   if set(base)-values:totals['out_of_alphabet']+=1;continue
   if len(base)<3: totals['too_short']+=1;continue
   included.append((base,tok));origins[src]+=1;totals['eligible']+=1
   witness.setdefault((base,tok),[src,sent,no,form])
  return included,dict(totals),dict(origins),dict(ks),witness
 train,trainN,trainO,trainK,_=corpus('m51ocs0.conllu')
 test,testN,testO,testK,refs=corpus('m51ocs1.conllu')
 dictionary={y for x,y in train}
 def test_rate(items):
  return {'N':len(items),'unchanged':sum(x==y for x,y in items),
          'last_only':sum(x+('Ъ' if x[-1] not in vowels else '')==y for x,y in items),
          'restored':sum(restore(x).upper()==y for x,y in items),
          'before_loss_in_train':sum(y in dictionary for x,y in items),
          'after_restore_in_train':sum(restore(x).upper() in dictionary for x,y in items)}
 bybase=defaultdict(Counter)
 for b,t in test:bybase[b][t]+=1
 conflicts={b:q for b,q in bybase.items() if len(q)>1}
 out['OCS']={'train':trainN,'test':testN,'train_distinct':len(dictionary),
   'source_train':trainO,'source_test':testO,'kositsa_train':trainK,'kositsa_test':testK,
   'test_all':test_rate(test),'test_with_yers':test_rate([(x,y) for x,y in test if x!=y]),
   'test_distinct_forms':test_rate(sorted(set(test))),
   'distinct_bases':len(bybase),'ambiguous_bases':len(conflicts),
   'unavoidable_errors_for_one_output_per_base':sum(sum(q.values())-max(q.values()) for q in conflicts.values()),
   'examples':{x:{y:[n,refs[(x,y)],restore(x)] for y,n in q.most_common()} for x,q in sorted(conflicts.items(),key=lambda a:-sum(a[1].values()))[:3]}}
 out['examples_in_train']=[(f,w) for f,ws in given.items() for w in ws if restore(code(w)).upper() in dictionary]
 permutations=[]
 rng=random.Random(510815)
 for _ in range(1999):
  rename={}
  for pool in (sorted(values & vowels),sorted(values-vowels)):
   perm=pool[:];rng.shuffle(perm)
   rename.update(zip(pool,perm))
  permutations.append(str.maketrans(rename))
 def score(words):
  fs=Counter(words)
  hits={w:c for w,c in fs.items() if restore(code(w)).upper() in dictionary}
  actual=sum(hits.values())
  abstract=Counter(code(w) for w in words)
  null=[sum(n for raw,n in abstract.items() if restore(raw.translate(p)).upper() in dictionary) for p in permutations]
  return dict(n=len(words),n_types=len(fs),hits=hits,total_hits=actual,n_type_hits=len(hits),
              null_hist=sorted(Counter(null).items()),p=(1+sum(s>=actual for s in null))/2000)
 for tr,f in [('ZL','m47fixzl.txt'),('IT','IT2a-n.txt'),('RF','RF1b-e.txt'),('VT','VT0e-n.txt')]:
  rows=list(ivtff(f))
  results={}
  for cut in ('joined','separate'):
   def units(s):return [w for w in s.replace(',','' if cut=='joined' else '.').split('.') if w]
   selected={}
   for fol,ws in given.items():
    relevant=[(loc,units(s),ln) for loc,k,s,ln in rows if loc.startswith(fol+'.') and k.startswith('P')]
    assert relevant[0][0]==fol+'.1'
    st=relevant[0][1]
    match=next((i for i,(a,b) in enumerate(zip(st,ws)) if a!=b),min(len(st),len(ws)))
    selected[fol]={'line':relevant[0][2],'opening':st,'prefix':match,
      'other_occurrences':[(loc,i+1) for loc,tok,_ in relevant for i in range(len(tok)) if tok[i:i+len(ws)]==ws]}
   results[cut]=selected
   if cut=='joined':
    other=[w for loc,k,s,_ in rows if loc.startswith('f2r.') and loc!='f2r.1' and k.startswith('P') for w in units(s)]
    good=[w for w in other if len(w)>=3 and re.fullmatch('[a-z]+',w) and set(w)<=set(legend)]
    results['f2r_nonopening']={'before_filter':len(other),'score':score(good)}
  out[tr]=results
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
