"""Exploratory extension picked because the sole nonsingleton head was c.
Choose independently whether to consume a third glyph for ck,cf,cp,ct. No other extensions.
Compare strict literal ZL vs one separately labeled alternative. Never change held-out readings."""
from attack import *
from tree import alternate,decode
from functools import partial
import attack
def tri_book(dummy):
    # Same base mapping as shape 1, with all four c-followers extended by h.
    b=hidden_book(1)
    return {c:(u+'h' if u in {'ck','ct','cf','cp'}else u)for c,u in b.items()}
def encrypt3(rows,lang):
    # Generate text using exactly the raw width; search the next exact-width starting position.
    book=tri_book(3);txt=control_text(lang);out=[];pos=0;skips=0
    for row in rows:
        while True:
            j=pos;width=0;pair=[]
            while width<len(row.raw):
                x=txt[j];u=book[x];pair.append((u,x));width+=len(u);j+=1
            if width==len(row.raw):break
            pos+=1;skips+=1
        pos=j;new=''.join(u for u,x in pair)
        assert decode(new,{'c','ck','cf','ct','cp'})==tuple(u for u,x in pair)
        out.append(replace(row,raw=new,gold=tuple(pair)))
    assert metadata(rows)==metadata(out)
    return out,dict(skipped_source_chars=skips,table=book,used_chars=sum(len(r.gold)for r in out))
def pattern(parts):
    return partial(decode,internal=set(parts))
def run3(rows,m,e):
    tr=select(rows,'train');va=select(rows,'validation');te=select(rows,'test')
    fits=[];considered={};excluded=[]
    for n in range(16):
        choice=['c']+[k for j,k in enumerate(['ck','ct','cp','cf'])if n>>j&1]
        fn=pattern(choice);seq=[fn(r.raw)for r in tr]
        if not all(seq):excluded.append((choice,'truncated'));continue
        vocab=frozenset(itertools.chain.from_iterable(seq))
        if len(vocab)>23:excluded.append((choice,len(vocab)));continue
        if vocab in considered:continue
        considered[vocab]=choice;fits.append(fit_candidate(tr,va,fn,m,choice))
    best=min(fits,key=rank)
    return dict(candidates=fits,excluded=excluded,selected=best['active'],test=assess(te,best,e,pattern(best['active'])))
if __name__=='__main__':
    l=sys.argv[1];m=lm(l);e=independent(l);rows=take();out={}
    pos,meta=encrypt3(rows,l)
    for tag,data in [('literal',rows),('variant',alternate(rows)),('positive',pos),('negative',negative(pos,3))]:
        z=run3(data,m,e)
        if tag in ('positive','negative'):z['planted']=meta
        v=z['test']
        print(l,tag,z['selected'],len(z['candidates']),v.get('true_recovery'),v['bits_per_decoded'],v['order']['gain'],v['boundary'],flush=True)
        out[tag]=z;write(HOME/('tri_'+l+'.json'),out)

