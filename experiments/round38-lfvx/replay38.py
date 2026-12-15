"""Replay both blind image batches in an empty folder; positions-only by
default. --map reruns the zero-tuning control selection, requiring the exact
Allen map archive. Caller must provide absolute VM_* and LF_* paths."""
import io,contextlib,sys
import arc,tiles38
from norm2 import *
D=Path.cwd()
work=Path(sys.argv[1]).resolve()
assert not work.exists()
work.mkdir(parents=True)
for loc in ('LF_PHOTO','LF_80','LF_78R'):
    assert Path(os.environ[loc]).is_absolute()
if '--map'in sys.argv:
    assert Path(os.environ['LF_MAP']).is_absolute()
    for ed in editions:raw(ed)
for fn,source,func in [('locations.json',tiles38,'select'),('arc.json',arc,'select_tiles')]:
    truth=json.loads((D/fn).read_text())
    if '--map'not in sys.argv:setattr(source,func,lambda:truth['cells'])
    os.chdir(work)
    captures=io.StringIO()
    with contextlib.redirect_stdout(captures):source.main()
    out=json.loads(captures.getvalue())
    assert out['cells']==truth['cells']
    print(fn,'cells OK','same PNG' if out['sha']==truth['sha']else 'different PNG (check version)',out['sha'])
    os.chdir(D)

