"""Run without -O and with -B; compare the actual regenerated data, not just hashes."""
import sys,json
from pathlib import Path
import predict,score,physics,interval,diagnostics
def check(name,found):
    data=json.loads(Path(name+'.json').read_text(encoding='utf-8'))
    # Numeric Python dictionary keys become strings when serialized.
    if data!=json.loads(json.dumps(found)):raise ValueError('Result differs: '+name)
    print(name,'OK',flush=True)
def main(src,vms=None):
    if not __debug__:raise RuntimeError('Assertions disabled')
    check('predictions',predict.predict(vms or src))
    check('matches',score.audit(src))
    check('physics',physics.run(src))
    interval.test()
    check('intervals',interval.run(src))
    check('diagnostics',diagnostics.run_diag(src))
if __name__=='__main__':main(*sys.argv[1:])
