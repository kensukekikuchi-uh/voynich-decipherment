"""Check the sampling frame against the four published transcriptions."""
from pathlib import Path
import re
from tiles import D,refs,order
def final_lf(f):
 series={}
 for line in (D/f).read_text(encoding='latin1').splitlines():
  m=re.fullmatch(r'<(f(?:100r|102v2)\.\d+),.Lf>.*([rl])',line)
  if m:series[m[1]]=m[2]
 return series
sets=[set(final_lf(x).items()) for x in ['m47fixzl.txt','IT2a-n.txt','RF1b-e.txt','VT0e-n.txt']]
targets=dict(set.intersection(*sets))
assert set(targets)==set(refs[:-1])
targets[refs[-1]]='r' # extra, two records only
rows=[line.split('|')[1:-1] for line in Path('READERS.md').read_text().splitlines() if re.match(r'^\|\d\d\|',line)]
assert len(rows)==len(order)==11
for i,(j,row) in enumerate(zip(order,rows),1):
 assert int(row[0])==i and row[1].replace(' 第1群','.first')==refs[j]
 assert row[3]==targets[refs[j]]
 assert row[4]==row[5] and row[4] in (row[3],'?')
assert sum(row[4]==row[3] and row[2]=='対照' for row in rows)==7
print('Verified image set and score')
