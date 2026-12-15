"""M2 as putative code-group boundary; same hidden-dictionary attack as on whole words.
This does not test all M2 interpretations or represent a claim by Zandbergen."""
from external import *
from m2 import block_rows,manuscript
import sys
lang=sys.argv[1];rows=block_rows(manuscript())
r={};keys={}
gold=None
# Same-sized standalone control, segmented to block slots, NOT passed through EVA M2 regularization.
# Fill up to the available independent source text; same truth logic as original.
enc,truth,_=encrypted(rows,lang,45619 if lang=='la' else 63292)
for case,rr in (('M2',rows),('positive',enc),('shuffled_M2',shuffle(rows,669)),('shuffled_positive',shuffle(enc,669))):
    if 'positive' in case:gold=truth
    else:gold=None
    v,k=attack_many(rr,lang,'learned',truth=gold,runs=8,steps=75000,seed=40035,reg=1.04,shuffled=False,reps=99)
    k0=k['state_keys'];slots,(g,names)=infer(phase(rr,'train'))
    key=''.join(k0[ST[j]][n] for j,n in zip(g,names))
    lexicon={w:''.join(key[i] for i in ids) for w,ids in slots.items()}
    cond=shuffle_eval(phase(rr,'test'),lexicon,lm(lang),199)
    v['conditional_order']=cond['both'];v['within_page_equal_width']=cond['all']
    v['external']=evaluate(phase(rr,'test'),lexicon,{lang:independent(lang)},199)
    print(lang,case,v,flush=True)
    r[case]=v;keys[case]=k
    write('m2_hom_'+lang+'.json',r);write('m2_hom_keys_'+lang+'.json',keys)

