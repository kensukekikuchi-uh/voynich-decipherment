"""Check same public article body if server counters or site chrome have changed.
No fallback for a changed body. Does not modify the frozen files."""
from aggregate import *
import validate,edges,locations,io,contextlib,sys
for fn in ('42japi.json','42j.htm'):
    actual=sha256((C/fn).read_bytes()).hexdigest()
    print(fn,actual,'archive' if actual==SOURCES[fn]['sha256'] else 'container changed')
    SOURCES[fn]['sha256']=actual
# obtain() verifies pinned article path and byte-identical API body, then a fresh
# parse of the website's own HTML against the API. No loss of positional tests.
assert freeze()==json.loads((P/'INPUT.json').read_text())
for module,expected in [(validate,'result.json'),(edges,'edges.json'),(locations,'LOCATIONS.json')]:
    fp=io.StringIO()
    with contextlib.redirect_stdout(fp):module.main()
    assert fp.getvalue()==(P/expected).read_text()
    print('identical',expected)
print('Primary only. Does not replace the independent exact-envelope replication.')
