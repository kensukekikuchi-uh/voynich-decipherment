from pathlib import Path
import json,sys
from hashlib import sha256
p=Path(sys.argv[1]); dst=Path(sys.argv[2])
r=json.loads(p.read_text())
def lin(f,x): f.write('\t'.join('' if a is None else str(a) for a in x)+'\n')
with (dst/'COUNTS.tsv').open('w') as f:
    lin(f,('edition','policy','unit','scope','stratum','symbol','e','eligible_successors','terminal','total_symbol_count','next_symbol_counts'))
    for ed,d in r.items():
        for p0 in ('strict','first_reading','comma_split'):
            for z in d[p0]['successors']:
                lin(f,[ed,p0]+[z[x] for x in ('unit','scope','stratum','glyph','e','n_next','no_next','n')]+[
                    ';'.join(c+':'+str(n) for c,n in sorted(z['next'].items()))])
with (dst/'EXPANSIONS.tsv').open('w') as f:
    lin(f,('edition','held_quire','mask','mapping','targets','source_types','attested_tokens',
           'attested_source_types','bits_total','bits_per_target','example_tuples'))
    for ed,d in r.items():
        for q in d['expansion']:
            for mask,m in d['expansion'][q].items():
                for h,z in m.items():
                    lin(f,[ed,q,mask,h]+[z[x] for x in ('n_target','types','attested_tokens','attested_source_types',
                       'negative_log2_total','bits_per_target')]+[json.dumps(z['examples'],separators=(',',':'))])
summary={}
for ed,d in r.items():
    summary[ed]={key:d[key] for key in ('anchors','corollary_narrow_p0','possible_across_delimiter')}
    counts={x:len(y) for x,y in d['example_types_all_loci'].items()}
    first={x:y[:5] for x,y in d['example_types_all_loci'].items()}
    summary[ed]['whole_manuscript_literal_counts']=counts
    summary[ed]['first_five_literal_loci_each']=first
    summary[ed]['parse_counts']={m:d[m]['parse'] for m in ('strict','first_reading','comma_split')}
(dst/'LITERALS-and-ANCHORS.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
