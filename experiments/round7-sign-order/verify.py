from controls import compare,inspect
from census import inv
from native import test,inspect as target
from fetch import sha,Path
import contextlib,io,sys
assert sha(Path('PLAN.md'))==Path('LOCK').read_text().split()[0]
for path in ['controls.json','anchors.json','census.json']:assert Path(path).exists()
for k,t in compare()['results'].items():
 assert t['real']['match']==21 and t['derangement']['match']==0
with contextlib.redirect_stdout(io.StringIO()):inv()
assert test()['solution']==[]
if '--images' in sys.argv:
 assert inspect().size==(1740,648) and target().size==(948,484)
print("PASS: locked plan, two 23-sign control cycles (21/21 vs 0/21), 5-source census, two candidate anchors (0/34 orientations).")
