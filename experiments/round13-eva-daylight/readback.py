"""Compare locked crop read against ZL/IT/RF and the preselected interval pair."""
from extract import *
def adjudicate():
 reads=json.loads(Path('reading.json').read_text())
 key=json.loads(Path('image_key.json').read_text())
 assert key['plate_hash']==reads['hash']
 selected=json.loads(Path('extension.json').read_text())['identical']['highest']
 locs=[selected[k]['locus']for k in ['a','b']]
 assert len(key['keys'])==len(reads['rows'])==13
 outcomes={};strict_control=[];strict_target=[];matched_control=[];matched_target=[]
 for j,(w,amb,note)in enumerate(reads['rows']):
  idx=f'{j+1:02d}'
  ref=key['keys'][idx];expected=ref['spelling'];is_target=ref['locus']in locs
  if is_target:assert expected==selected['word']
  exact=w==expected
  strict=exact and not amb and '?'not in w
  if exact:(matched_target if is_target else matched_control).append(idx)
  if strict:(strict_target if is_target else strict_control).append(idx)
  outcomes[idx]={'locus':ref['locus'],'expected':expected,'actual':w,'target':is_target,'explicit_doubt':amb,'exact_primary':exact,'exact_strict':strict}
 assert sum(i['target']for i in outcomes.values())==2
 covered={outcomes[i]['expected'][1]for i in strict_control}
 gate=len(strict_target)==2 and len(strict_control)>=8 and {'k','t'}<=covered and not reads['recognized']
 return dict(targets=locs,gate_pass=gate,primary_controls=matched_control,strict_controls=strict_control,
             primary_targets=matched_target,strict_targets=strict_target,outcomes=outcomes,
             conditional_min_hours_one_error=selected['separation']/2)
if __name__=='__main__':
 d=adjudicate()
 print({k:v for k,v in d.items()if k!='outcomes'})
 write('adjudication.json',d)
