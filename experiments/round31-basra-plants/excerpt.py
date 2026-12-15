"""Provenance only; manuscript aliases are not automatically merged."""
from common import *
B=Path(os.environ['VM_BS'])
materialize({'core':M,'paper':B})
d=json.loads(Path('p41.json').read_text())
z2=zipfile.ZipFile(M/'m30kb2.zip');z4=zipfile.ZipFile(M/'m30kb4.zip')
def v(a):return digest(a.encode('ascii'))[:16]
s=z2.read('scripts/bowern_suite_metrics.py').decode('utf-8')
e=re.search(r'\bbodleian_text *= *"""([^"]+)"""',s)[1]
a=re.findall(r'[a-z]+',e.lower())
assert len(a)==49 and 'Bodleian' in z4.read('paper_v3.md').decode().splitlines()[627]
q=list(map(v,a))
def cnt(t):
 return {a:t.count(v(a))for a in ('ulu','bulu','ulula')}
def longest(s,t):
 m=len(s);n=len(t)
 dp=[[0]*(n+1)for _ in range(m+1)]
 best=(0,0,0)
 for i,x in enumerate(s,1):
  for j,y in enumerate(t,1):
   if x==y:
    z=1+dp[i-1][j-1];dp[i][j]=z
    if z>best[0]:best=(z,i-z+1,j-z+1)
 return best
def lcs(s,t):
 dp=[[0]*(len(t)+1)for _ in range(len(s)+1)]
 for i,x in enumerate(s,1):
  for j,y in enumerate(t,1):
   dp[i][j]=1+dp[i-1][j-1]if x==y else max(dp[i-1][j],dp[i][j-1])
 return dp[-1][-1]
res={'script_tokens':len(q),'script_types':len(set(q)),'script_targets':cnt(q),'script_digest':digest(s.encode('utf-8')),'excerpt_tokens':{}, 'readings':{}}
for suffix in ('','_emended'):
 c,e=d['opening'+suffix],d['end'+suffix]
 for t,key in [(c,'opening'),(e,'end')]:
  res['excerpt_tokens'][key+suffix]={'n':len(t),'targets':cnt(t),'longest_length_then_script_index_then_edition_index_1based':longest(q,t),'subsequence':lcs(q,t)}
 z=c+e
 res['readings'][suffix or 'literal']={'both_excerpts_lcs':lcs(q,z),
    'token_multiset_overlap':sum((Counter(q)&Counter(z)).values()),
    'full_string_in_either':any(longest(q,t)[0]==len(q)for t in [c,e]),
    'script_initial_subsequence':max(k for k in range(len(q)+1)if lcs(q[:k],e)==k),
    'print_1v_length':len(e),'print_1r_length':len(c),
    'script_token_types_missing':len(set(q)-set(z))}
# No persistent use of externally sourced words needed; hash IDs are the verification data.
assert longest(list('xzabcfg'),list('dabcdy'))==(3,3,2)
assert lcs('ababad','abbcd')==4
dump(res)
