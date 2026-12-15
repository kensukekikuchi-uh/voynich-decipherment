"""Exploratory fifth 12-ray set and medieval 12-wind templates. See WIND.md."""
from stringkeys import *
WIND={
 'Latin_Isidore':'subsolanus eurus euroauster auster austroafricus africus favonius corus circius septentrio aquilo vulturnus',
 'German_Einhard':'ostroniwint ostsundroni sundostroni sundroni sundwestroni westsundroni westroni westnordroni nordwestroni nordroni nordostroni ostnordroni'
}
def pairs(seq,phase):
 # For A,AB,BA,B,BC,CB,..., a fixed encoding of the roots and
 # suffix forces the same symbol multiplicities in each reversed pair.
 # With two different slot markers the differences should all be the same.
 def delta(j):
  a=collections.Counter(seq[(phase+3*j+1)%12]);a.subtract(seq[(phase+3*j+2)%12])
  return tuple(sorted((k,c) for k,c in a.items() if c))
 ds=[delta(j) for j in range(4)]
 return ds.count(()),max(collections.Counter(ds).values())
def main():
 groups,prior=families()
 groups['f68v2_alternating']=('f68v2',7,19)
 rows=[]
 results={'additional_lists':0,'wind_lists':0,'passing':[],'diagnostics':{}}
 for v in PATH:
  L=read(v)
  for form,u,(g,(f,a,b)) in itertools.product(['join','first','last'],['eva','compact'],groups.items()):
   ws=strings(L,f,a,b,form,u)
   assert len(ws)==12
   best=[pairs(ws,t) for t in range(3)]
   for j,(eq,affix) in enumerate(best):
    rows.append([v,g,form,u,j,eq,affix])
   templates={**WIND,**(prior if f=='f68v2' else {})}
   for tag,t in templates.items():
    for d,h,ordered in dihedral(t.split()):
     for way in ('to_EVA','to_plain'):
      results['wind_lists' if tag in WIND else 'additional_lists']+=1
      src,dst=(ordered,ws) if way=='to_EVA' else (ws,ordered)
      if failure(src,dst) is None:results['passing'].append([v,g,form,u,tag,d,h,way])
 assert pairs(WIND['German_Einhard'].split(),0)==(4,4)
 z=results['diagnostics'];z['columns']=['transcription','group','form','unit','phase','equal_pairs','same_delta_pairs'];z['trials']=rows
 z['max_equal_pairs']=max(r[-2] for r in rows)
 z['max_same_delta_pairs']=max(r[-1] for r in rows)
 z['synthetic_affix_test']=pairs([w+('q' if i%3==1 else 'sh') for i,w in enumerate(WIND['German_Einhard'].split())],0)
 assert z['synthetic_affix_test']==(0,4)
 (BASE/'windrose.json').write_text(json.dumps(results,indent=2))
 print(results['additional_lists'],results['wind_lists'],len(results['passing']),z['max_equal_pairs'],z['max_same_delta_pairs'])
 print([x for x in rows if x[0]=='ZL' and x[1].startswith('f68v2') and x[2]=='join' and x[3]=='eva'])
if __name__=='__main__':main()
