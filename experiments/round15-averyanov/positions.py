"""Reconstruct each fixed comparison slot and the transparent seven-tail witnesses."""
from grid import *
from proof import em
from itertools import combinations
def main():
    arms,index,meta=grids()
    cribs=target_lists()[0]
    alt=loci('IT2a-n')
    terminal=json.loads(Path('terminals.json').read_text())['Astrolabium/both/test']['u']
    positions=[];tails=[];stats={}
    for sign in SIGNS:
        for j,q in enumerate(index[sign]):
            w=q['word'];p=q['page'];z=q['locus']
            a=alt[p][q['page_slot']-1];assert a['locus']==q['it_locus']
            rt={k:v[sign][j]for k,v in cribs.items()}
            unit=dict(sign=sign,rank=j+1,comparison_rank=(j-23)%30+1,Vic_month=VIC[sign],ZL=f'{p}.{z}',IT=f"{p}.{a['locus']}",
                ZL_first=w,IT_first=a['word'],clean_ZL=q['clean'],jointly_clean_agree=q['it_agree'],n_parts=q['words'],
                literal_possible=sorted(em(w)),**rt)
            positions.append(unit)
            if [sign,j+1,rt['Astrolabium'],w]in terminal:tails.append([unit['ZL'],unit['IT'],w,rt['Astrolabium'],unit['comparison_rank'],w[-1]])
    assert len(tails)==len({x[-1]for x in tails})==7
    for k,g in cribs.items():
        eligible=0;true=0;pred=0;hit=0;pred_both=0
        for s,row in arms['first'].items():
            for i,j in combinations(range(30),2):
                a,b=g[s][i],g[s][j]
                if not a or not b:continue
                eligible+=1
                x,y=parts(row[i]),parts(row[j])
                t=(a[0]==b[0])!=(a[1]==b[1])
                p=bool(x and y and ((x[0]==y[0])!=(x[1]==y[1])))
                true+=int(t);pred+=int(p);hit+=int(t and p);pred_both+=int(a==b and p)
        stats[k]=dict(eligible=eligible,actual_one_letter=true,edge_proxy=pred,edge_proxy_actual_one_letter=hit,edge_proxy_actual_same_pair=pred_both)
    export(dict(slots=positions,u_witness=tails,one_to_one=stats),'positions.json')
    print(tails,stats)
if __name__=='__main__':main()
