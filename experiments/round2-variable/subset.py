"""No alterations: omit the single discrepant cke line and all 7 interiors with rare g,
including the only line ending in g (this terminal glyph differs in IT)."""
from tree import *
def robust(rows):
    return [r for r in rows if (r.page,r.loc)!=('f68v2','2') and 'g'not in r.raw]
if __name__=='__main__':
    rows=robust(take());x=walk(rows,node_budget=2500);show('robust',x);write(HOME/'tree_robust.json',x)

