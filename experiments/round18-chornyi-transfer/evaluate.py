"""Report fixed-key transfer to whole EVA strings never seen in the preselected leaves."""
from anchor import *
from fractions import Fraction
def proof():
 lock()
 for n in ('ANCHOR','READER-START'):
  for line in (D/n).read_text().splitlines():
   h,f=line.split('  ',1); assert c.sha((D/f).read_bytes())==h
def summarize(test,background,key,tr):
 # The comparisons are with nonidentical positions. Matching length never repositions a target.
 hits=Counter();expected=defaultdict(Fraction)
 types={a['w']for a in test}
 cf=defaultdict(Counter)
 for w,v in tr.items():cf[len(w)].update(v)
 mode={n:m[0][0] for n,t in cf.items()if (m:=t.most_common())and(len(m)==1 or m[0][1]>m[1][1])}
 for a in test:
  x=a['w'];actual=a['c'];p=apply(x,key)
  assert p is not None
  hits['n']+=1;hits['correct']+=int(p==actual);hits['same_length_as_target']+=int(len(p)==len(actual));hits['baseline']+=int(mode.get(len(x))==actual)
  methods={
   'span':lambda b:b['span']==a['span'],
   'eva_length':lambda b:b['face']==a['face']and len(x)==len(b['w']),
   'answer_length':lambda b:b['face']==a['face']and len(p)==len(b['c'])==len(actual)}
  for name,accept in methods.items():
   peers=[b['c'] for b in background if unit(b)!=unit(a) and accept(b)]
   if not peers:continue
   hits['n_'+name]+=1
   hits['correct_'+name]+=int(p==actual)
   expected[name]+=Fraction(peers.count(p),len(peers))
 return dict(types=len(types),n=hits['n'],correct=hits['correct'],right_length=hits['same_length_as_target'],modal_by_eva_length=hits['baseline'],controls={name:dict(n=hits['n_'+name],correct=hits['correct_'+name],expected=round(float(expected[name]),5))for name in ('span','eva_length','answer_length')})
def evaluate(slots,ed,split,key,skip,tr):
 diag,eligible,full=c.align(slots,ed,split)
 val=sorted((a for a in eligible if a['leaf']in c.TEST),key=rank)
 allv=[w for f,w in full if int(f[:-1])in c.TEST]
 fresh=[w for w in allv if w not in skip]
 selected=[a for a in val if a['w']not in skip]
 mapped=[a for a in selected if apply(a['w'],key) is not None]
 novel_outputs={t for tab in tr.values() for t in tab}
 first=list({a['w']:a for a in reversed(mapped)}.values())
 first=sorted(first,key=rank)
 nooutput=[a for a in mapped if apply(a['w'],key) not in novel_outputs]
 used={(x['loc'],x['j'])for x in first}
 groups={'all':mapped,'one_position_per_type':first,'novel_prediction':nooutput,
  'Q1_45':[a for a in mapped if a['leaf']in (4,5)],'Q1_8':[a for a in mapped if a['leaf']==8],'Q2_9':[a for a in mapped if a['leaf']==9]}
 coverage=dict(full_readable=len(allv),excluded_by_earlier_occurrence=len(allv)-len(fresh),unseen_total=len(fresh),unseen_types=len(set(fresh)),eligible_positions=len(val),unknown_valid=[(k,v['invalid_positions']) for k,v in diag['rows'].items()if int(k[0])in c.TEST and v.get('invalid_positions')],eligible_unseen=len(selected),ineligible_unseen=len(fresh)-len(selected),rule_lacks=len(selected)-len(mapped),missing_atoms=Counter(t for v in selected for t in pieces(v['w'])if t not in key))
 records=[dict(span=a['span'],loc=a['loc'],j=a['j'],eva=a['w'],hit=apply(a['w'],key)==a['c'],pred_len=len(apply(a['w'],key)),target_len=len(a['c']),fresh_output=apply(a['w'],key) not in novel_outputs)for a in mapped]
 return dict(coverage=coverage,groups={name:summarize(q,val,key,tr)for name,q in groups.items()},rows=records,paired_sha=c.digest(mapped))
def main():
 proof();d=c.load();s,_=c.parse(d);key,skip,tr=verify(s)
 p=json.loads((D/'anchor.json').read_text());assert choose(s,key,skip)==p
 t={}
 for ed in ('ZL','IT'):
  for split in (False,True):
   nm=ed+('-split'if split else '-join');q=t[nm]=evaluate(s,ed,split,key,skip,tr)
   print(nm,q['coverage']['unseen_total'],q['coverage']['eligible_unseen'],q['coverage']['rule_lacks'])
   for label in (['all','one_position_per_type','novel_prediction','Q1_45','Q1_8','Q2_9']if nm=='ZL-join'else['all']):
    g=q['groups'][label]
    print(label,g['types'],g['n'],g['correct'],g['right_length'],g['modal_by_eva_length'])
    if label=='all'and nm=='ZL-join':print(g['controls'])
 text=json.dumps(t,indent=1,ensure_ascii=False)+'\n'
 f=D/'result.json'
 if '--record'in sys.argv:
  with f.open('x')as fh:fh.write(text)
 else:assert f.read_text()==text
 print(c.sha(text.encode()))
if __name__=='__main__':main()
