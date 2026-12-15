"""Assess masked visual classifications *without* filling in unknowns. References: PLAN.txt, LOCAL.txt."""
import json,hashlib,sys,collections
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def load():
 p=(D/'registered.json').read_bytes();assert sha(p)=='b41bbdd17269a93181e61007e4bbaa8732657230ce8de31f9fd11c8a56b8c59c'
 inp=json.loads(p)['test']
 assert len(inp)==len(set(a['site']for a in inp))==64
 assert set(collections.Counter((w['code'],w['group'])for w in inp).values())=={8}
 loc=(D/'localized.json').read_bytes()
 assert sha(loc)=='402fb771b7ed8931b305c1ae885283909edcfa41186faf92922ba047f6ce75fe'
 shared=json.loads(loc)['shared']
 reads=[(D/f'reader{i}.txt').read_text().split()for i in (1,2)]
 for r in reads:
  assert len(r)==64 and all(len(x)==2 and x[0]in'lo?'and x[1]in'kt?'for x in r)
 tags=collections.defaultdict(list)
 for i,(s,r1,r2)in enumerate(zip(inp,*reads,strict=True),1):
  correct=s['code'];x,y,u,v=s['crop']
  url=s['url'].replace('/full/full/',f'/{x},{y},{u-x},{v-y}/full/')
  exactALT=dict(shared[s['group']]['lt']).get(s['site'])
  row=dict(id=i,site=s['site'],reference=correct,group=s['group'],read1=r1,read2=r2,sharedLt=exactALT,url=url)
  for tag in ('all',s['group'],s['code'],s['group']+'_'+s['code']):tags[tag].append(row)
 return tags
def summarize(rows):
 x={'size':len(rows),'bothTargets':sum(r['read1']==r['read2']==r['reference']for r in rows),
    'bothReadSame':sum(r['read1']==r['read2']and'?'not in r['read1']for r in rows)}
 for key in ('read1','read2'):
  x[key]={'exact':sum(a[key]==a['reference']for a in rows),
     'letters':[sum(a[key][i]==a['reference'][i]for a in rows) for i in (0,1)],
     'diff':[a['id']for a in rows if a[key]!=a['reference']]}
 return x
def main():
 tags=load()
 r={'accuracy':{key:summarize(rows) for key,rows in tags.items()},
    'all':tags['all'],'counterexamples':[a['id']for a in tags['lt']if a['sharedLt'] and a['read1']==a['read2']=='lt']}
 print(r['accuracy']['all']);print(r['counterexamples'])
 blob=json.dumps(r,sort_keys=True,indent=1)+'\n'
 if '--check'in sys.argv:assert blob==(D/'visual.json').read_text()
 else:(D/'visual.json').write_text(blob)
 print('SHA:',sha(blob.encode()))
if __name__=='__main__':main()
