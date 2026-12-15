"""Download cited public data into a separate working directory. No foreign code is executed."""
import os
from pathlib import Path
import urllib.request as u
from concurrent.futures import ThreadPoolExecutor
b='https://raw.githubusercontent.com/d2kx/voynich-research/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/'
src={'m47fix.md':b+'notes/VISUAL_TWINS_MARGIN_KEYS_AND_STAR_PARITY_CODE.md',
    'm47fixintro.md':b+'README.md','m47fixzl.txt':b+'data/ZL3b-n.txt',
    'm43repo.zip':'https://codeload.github.com/mruckman1/voynich/zip/59472f00905ad923258bf529ea1420b35694ffa3',
    'text16e6.evt.gz':'https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz'}
for n,s in [(170,'key_like_sequences_and_f49v_cycle_proof'),(182,'f69r_star_numerals_and_spoke_ring_coupling')]:
    for k,t in [('tools','py'),('data','json')]:src[f'm47p{n}.{t}']=f'{b}{k}/attack{n}_{s}.{t}'
def obtain(k):
    f=Path(os.environ['VOY_MARG_DATA'])/k
    if f.exists():return
    r=u.urlopen(src[k],timeout=150).read()
    f.write_bytes(r)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as t:list(t.map(obtain,src))
