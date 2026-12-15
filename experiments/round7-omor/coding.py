"""Re-encode manual observations from the five references; no article files included."""
from audit import sides
from pathlib import Path
special={
 'f3r.5':('control','qokol','dolor'),
 'f3r.16':('control','qokol (RF qokal)','dolar'),
 'f3r.18':('internal_morph','otolom','o’morosa'),
 'f3r.20':('control','okol,or','olor and subsequent letters'),
 'f6r.2':('internal_morph','chotols','é’om / ors')}
rows=['paper\tlocus\texact_omor\texpanded_context\teva_local\tmanual_local']
for s,(k,n) in sides.items():
    for i in range(1,n+1):
        l=f'{s}.{i}'
        rows.append('\t'.join((str(k),l,'0',*special.get(l,('unflagged','','')))))
Path('author.tsv').write_text('\n'.join(rows)+'\n')
