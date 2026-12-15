"""Post-lock diagnosis using the revised 2026 chart. This is not an independent target."""
from test_order import *
from predict import images
import difflib
# Figure 4, p9. Unconditional version ("apply all"), not contextual exceptions.
SHIFT={7:2,8:13,9:14,16:11,18:13,19:14,23:13,25:20,26:21,27:22,28:13}
# First choices on Table 2 of 2026 (p22). Cells 29–56 unused by the introductory paragraph.
COMPOUND=['1.7.1','1.2','2.1','2.5','2.25','3.2','3.5','3.6','3.17','6.1','7.1','7.5','7.6','7.5.1','7.1.8','7.9','10.2','10.2','10.6','1.7.11','12.2','15.5','15.6','15.2.5','16.2','17.2','22.1','4.28']
CHART=['-']+[str(i) for i in range(1,29)]+COMPOUND
def shift(s):return bytes(SHIFT.get(a,a) for a in s)
def nums(s):return '.'.join('?' if x==255 else str(x) for x in s)
def vkey(doc):
 ys=[119,160,199,235,271,307,346,397,432,468,504,540,576,614]
 k={n:ys.index(min(ys,key=lambda y0:abs(y0-y)))*4+bisect.bisect([131.9,209.4,305.5],x)+1 for n,x,y in images(doc[21],55,385)}
 assert set(k.values())==set(range(1,57)) and len(k)==108
 return k
def refs(doc,pn,baseline):
 return [r for r,x,y in sorted(images(doc[pn-1],60,555),key=lambda v:v[1]) if abs(y-baseline)<6]
def persian(doc,pn,y0,xmin=180,xmax=434):
 # Word extraction reverses some runs. Character coordinates avoid that ambiguity.
 chars=[(round(a['origin'][0],1),a['c']) for b in doc[pn-1].get_text('rawdict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans'] for a in s['chars'] if abs(a['bbox'][1]-y0)<1.5 and xmin<a['origin'][0]<xmax]
 return normalize(''.join(c for x,c in sorted(chars,reverse=True)))
def line_format(doc):
 e=json.loads((HERE/'targets.json').read_text())['rechecked']
 raw=[persian(doc,p,n) for p,n in PLACES]
 merged=e[:4]+[e[4]+e[5],e[5]]
 assert rowseq(raw)==rowseq(merged)
 return {'ranks_equal':[a==b for a,b in zip(rowseq(raw),rowseq(merged))],
         'word_spaces_equal':[a==b for a,b in zip(raw,merged)]}
def score_rows(seq,t):
 # model-free supplementary diagnostics only, unit-cost distance is not a score for meaning.
 def dist(a,b):
    z=list(range(len(b)+1))
    for k,x in enumerate(a):
        y=[k+1]
        for n,c in enumerate(b):y.append(min(y[-1]+1,z[n+1]+1,z[n]+int(c!=x or x==255)))
        z=y
    return z[-1]
 return {'whole_rank_equal':[a==b and 255 not in a for a,b in zip(seq,t)],'length':[len(x) for x in seq],
         'dist':[dist(a,b) for a,b in zip(seq,t)],'source_6':sum(len(windows(a)) for a in seq),
         'within_6':sum(sum(w in validset(b) for w in windows(a)) for a,b in zip(seq,t)),
         'rank_rows':[nums(a) for a in seq]}
def run_revised(doc):
 V=vkey(doc);rawrefs=[refs(doc,15,y) for y in [99,231,357,478,599]];title=refs(doc,11,110)
 assert len(title)==8 and rawrefs[-1][-8:]==title
 rawrefs=[*rawrefs[:-1],rawrefs[-1][:-8],title]
 assert all(V[n]<=28 for z in rawrefs for n in z)
 reported=[bytes(V[n] for n in z) for z in rawrefs]
 T=actual(json.loads((HERE/'targets.json').read_text())['rechecked'])
 locked=json.loads((HERE/'locked.json').read_text())
 src={k:rowseq([row['fields'] for row in v]) for k,v in locked.items()}
 src['2026_redrawing']=reported
 controls={k:{'to_printed':score_rows(seq,T),'shift_to_printed':score_rows([shift(s) for s in seq],T),'to_redrawing':score_rows(seq,reported)} for k,seq in src.items()}
 s65=refs(doc,14,85);in65=bytes(V[n] for n in s65);out65=enc('.'.join(persian(doc,14,125)))
 older=json.loads((HERE.parent/'round11-abjad-transfer'/'native.json').read_text())['v1']['5']
 assert nums(in65)==older['first']
 return {'point_check':line_format(doc),'refs':rawrefs,'models':controls,'target_rows':[nums(z) for z in T],
         'f65r':{'refs':s65,'redrawn_both':nums(in65),'printed_2024':older['printed'],'shifted_2026':nums(shift(in65)),'printed_2026':nums(out65)}}
if __name__=='__main__':print(json.dumps(run_revised(document(Path(sys.argv[1]),'--fetch' in sys.argv)),indent=1))
