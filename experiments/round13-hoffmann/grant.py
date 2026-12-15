"""POST-HOC capacity check only: grant any reported herb-code directly to I."""
from ordinal import *
def grants(pages,root):
 g=Grammar(pages)
 gs=claims(pages)
 extra=set(j['code']for j in gs)-g.I
 assert sorted(eva(x)for x in extra)==['oar','orar','saiin']
 g.I=g.I.union(extra)
 out={'added':sorted(eva(x)for x in extra)}
 for fn in FILES:
  c={l:(w,m)for l,r,w,m in native(root/fn)if r[1]=='L' and l.split('.')[0] in R}
  out[fn]={face:evalord([a for a in gs if a['face']==face],'fixed',g,c) for face in M}
 return out
if __name__=='__main__': print(json.dumps(grants(doc(sys.argv[1]),Path(sys.argv[2])),indent=1))
