"""A neutralized integer problem, no natural-language glosses, all 120 covered faces retained."""
from hard import freeze
from core import *
common,_=freeze()
symbols=sorted({w for choices in CHART.values()for w in choices if '.'not in w})
lines=['TYPE\tID\tITEMS']
def cell(what,label,items):
 lines.append(what+'\t'+label+'\t'+' '.join('W%02d'%(symbols.index(w)+1)for w in sorted(set(items)&set(symbols))))
for k in classes(16):cell('GROUP',k,(w for q,choices in CHART.items() if cls(q,16)==k for w in choices))
for f in sorted(common):cell('FACE',f,common[f])
out=Path('problem.tsv')
out.write_text('\n'.join(lines)+'\n');print(len(symbols),sha(out))
