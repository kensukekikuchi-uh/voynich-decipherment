from common import *
from math import factorial
def main():
 # Explicit published short examples: first cell blank after 25 entries; two line wraps after first word.
 h=[t for t in post(22).itertext()if re.search('[א-ת]',t)]
 assert len(h)==2
 diagnostics=[]
 for raw,r in zip(h,K['demo']):
  padded=r+[0]*(26-len(r))
  assert len(raw)==26 and raw.replace('\n',' ')==render(padded,'sheet')
  assert normalize(raw)==render(r,'sheet')
  diagnostics.append({'n':len(raw),'LF_1based':raw.index('\n')+1,'trailing_ASCII_space':raw.endswith(' '),'n_equal_after_LF_as_space':26})
 photo=json.loads(Path('crowns.json').read_text())['cells']
 first='kktt?kkkttkt'
 targets=[t['slot']for t in photo if t['target']]
 assert targets==[7,9]
 assert all(x==record['reference']or x=='?' for x,record in zip(first,photo))
 assert [first[k-1]for k in targets]==['k','t']
 assert [q for q in first if q=='?']==['?']
 # all primary lines have unique monotone identification; numerical sensitivity and absolute literal matches.
 loc=json.loads(Path('locations.json').read_text());native=json.loads(Path('native.json').read_text())
 covers={};sens={}
 for f in 'rv':
  holes=[9,10]if f=='r'else [23,24,25,26,27,28]
  tally=0
  for ed in editions:
   for split in ['split','join']:
    anchor=loc[f][ed+split]
    for _,_,b in anchor['sensitivity_16x2']:
     assert b['count']==1 and b['exemplar_omitted']==holes;tally+=1
    assert anchor['reverse']['ranked'][0]['exemplar_omitted']==holes
    branch=native[f+'-'+ed+'-'+('S'if split=='split'else 'J')+'-rev']['main']
    # Compare actual ID arrays, not just derived string similarity.
    assert branch['aligned']==[n for n,c in anchor['reverse']['rowcosts']if c==0]
    assert not native[f+'-'+ed+'-'+('S'if split=='split'else 'J')+'-raw']['main']['anywhere']
  sens[f]=tally
  covers[f]=sorted(set.intersection(*(set(native[f+'-'+ed+'-S-rev']['main']['aligned']) for ed in editions)))
 assert covers=={'r':[12,13,18,25],'v':[12,18]}
 # Original H lookup outputs, direction, positivity vs no lexical evidence under either chart
 opt=json.loads(Path('optima.json').read_text());upper=json.loads(Path('project.json').read_text());pos=json.loads(Path('bound.json').read_text())
 pts=json.loads(Path('parentheses.json').read_text())
 assert not pts['unbalanced']
 assert all(all(t[4]for t in z['positions'])for z in pts['all_pairs'])
 assert sum(len(z['positions'])for z in pts['all_pairs']if z['printed'])==24
 assert sum(len(z['positions'])for z in pts['all_pairs'])==29
 assert not any(t['observed']['2'][0]for k,t in pts['no_parens'].items()if k.startswith(('v-','r-')))
 assert all(not k['main']['anywhere'] for n,k in native.items()if n.startswith('pilot-'))
 for n,c in opt['cases'].items():
  mode='all'if n.startswith('all')else 'clean';d=n[-3:]
  assert c['sum']==factorial(22)
  assert c['best']<=upper[n]['both']['upper']<pos[mode]['positive']['min']
  assert upper[n]['matched']['upper']<pos[mode][d]['same_lengths']['positive_two']
  assert 566-len(c['dropped_1based_empty_rows'])==pos[mode][d]['same_lengths']['obtained']
 save('confirmation.json',{'HLOOKUP_short':diagnostics,'monotone_unique':sens,'exact_across_editions':covers,'blind':first,'CROWN_targets':targets,'exhaustive_small':opt['n_toy'],'sum_permutations':factorial(22)})
 print('OK',diagnostics,sens,covers)
if __name__=='__main__':main()
