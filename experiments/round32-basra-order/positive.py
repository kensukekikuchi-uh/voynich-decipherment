"""Copenhagen CVs. A cross-reference is a known positive, not an independent decipherment."""
from common import *
from itertools import combinations
def table(path,n):
 a={int(i):([] if s=='-'else list(map(int,s.split(','))))for i,s in (g.split()for g in Path(path).read_text().splitlines()if g.strip())}
 assert sorted(a)==list(range(1,n+1))
 return a
def result():
 v=table('vs.tsv',48);s=table('sv.tsv',40)
 forward={(j,i)for i,links in v.items()for j in links}
 actual={(j,i)for j,links in s.items()for i in links}
 inferred={j:sorted(i for n,i in forward if j==n)for j in s}
 def compare(selected):
  a=[inferred[j]for j in selected];b=[s[j]for j in selected]
  def score(k):
   ps=a[k:]+a[:k];overlap=sum(len(set(x)&set(y))for x,y in zip(ps,b)); identical=sum(x==y for x,y in zip(ps,b))
   both_empty=sum(not x and not y for x,y in zip(ps,b))
   return [overlap,identical,both_empty]
  tests=[score(k)for k in range(len(selected))]
  return dict(S_rows=selected,rows=len(selected),predicted_edges=sum(map(len,a)),published_edges=sum(map(len,b)),edge_sum=tests[0][0],same_rows=tests[0][1],same_empty=tests[0][2],differing_S_rows=[j for j in selected if inferred[j]!=s[j]],rotations=tests,
   rotations_at_least_true=[sum(t[i]>=tests[0][i]for t in tests)for i in (0,1)])
 w=[a[0]for a in v.values()if len(a)==1]
 up=sum(i<j for i,j in combinations(w,2));dn=sum(i>j for i,j in combinations(w,2));tie=sum(i==j for i,j in combinations(w,2))
 return dict(only_V=sorted(forward-actual),only_S=sorted(actual-forward),all=compare(list(s)),primary=compare([*range(2,19),*range(25,39)]),
             order=dict(n=len(w),sequence=w,asc=up,desc=dn,ties=tie,score=up-dn))
if __name__=='__main__':dump(result())
