"""Postselection checks. Independent parser on chosen rows. No lateral movement of page boundaries."""
import re,sys,json,itertools
from pathlib import Path
from fetch import fetch
# Blind manual lower/upper counts from a second AI reader who saw the f75r photograph only.
# tuple: min-k+t,max-k+t,min-d,max-d,q.  See readers.md; uncertain features aren't silently recovered.
PHOTO=[(4,4,5,5,3),(7,7,2,2,0),(4,4,4,4,3),(5,5,4,5,2),(5,5,4,5,4),(5,5,6,6,5),
 (4,5,5,5,2),(2,2,6,6,1),(5,5,5,5,2),(4,4,6,6,4),(4,4,2,2,1),(6,7,7,7,1),(7,8,5,5,2),(4,4,5,5,3)]
def colsum(v):return tuple(map(sum,zip(*v)))
def raw(s):
    s=re.sub(r'<[^>]*>','',s).strip().replace('{','').replace('}','')
    bits=re.split(r'(\[[^]]+\])',s)
    choices=[z[1:-1].split(':') if z.startswith('[') else [z] for z in bits]
    for arm in itertools.product(*choices):
        st=''.join(arm)
        assert re.fullmatch(r'[a-z.,]+',st),st
        assert not ('p' in st or 'f' in st)
        yield tuple(st.count(g) for g in 'dktq')
def main(root):
    fetch(root)
    test=json.loads(Path('intervals.json').read_text())
    out={'columns':['d','k','t','q'],'post_selection':True}
    for q,(face,l,h) in [('Q13',('f75r',33,46)),('Q20',('f111r',6,13))]:
        chosen,=test['chosen'][q]
        assert (chosen['face'],chosen['first'],chosen['last'])==(face,l,h)
        counts={}
        r=out[face]={'rows':counts,'by_edition':{}}
        for code,check in zip(test['order'],chosen['by_edition']):
            data=(root/(code+'-n.txt')).read_text('latin1').splitlines()
            vals=[]
            for i in range(l,h+1):
                line,=[s for s in data if s.startswith('<%s.%d,'%(face,i)) and 'P0>' in s.split('>',1)[0]+'>']
                forms=list(raw(line.split('>',1)[1]))
                assert len(set(forms))==1 # bracket ambiguity did not affect retained counts
                counts.setdefault(i,{})[code]=forms[0]
                vals.append(forms[0])
            d,k,t,a=colsum(vals)
            assert [d,d+k+t]==check[:2]
            r['by_edition'][code]={'dkt':d+k+t,'q':a,'minus_q_and_six':d+k+t-a-6}
        def low(i):return min(sum(v[:3]) for v in counts[i].values())
        def highq(i):return max(v[-1] for v in counts[i].values())
        net={i:low(i)-highq(i) for i in counts}
        r['conservative_line_DKT']=dict((i,low(i)) for i in counts)
        r['conservative_line_q']=dict((i,highq(i)) for i in counts)
        r['minus_q_and_six']=sum(net.values())-6
        if face=='f75r':
            r['minus_q_and_six_omit_38_39']=sum(net.values())-6-net[38]-net[39]
            # Word ch<->dar where the foot physically interrupts .44; not a marked p/f reset.
            assert any('ch<->dar.dy' in s and s.startswith('<f75r.44,') for s in data)
            assert code=='ZL3b'
            r['if_boundary_at_drawn_foot']=[sum(net[i] for i in range(33,45))-2-6,2+net[45]+net[46]-6]
            a,b,c,d,e=colsum(PHOTO)
            r['manual']={'kt_min_max':[a,b],'d_min_max':[c,d],'q':e,'lower_minus_q_and_six':a+c-e-6,
                         'q_equal_to_any_edition':sum(any(v[3]==PHOTO[i-l][-1] for v in counts[i].values()) for i in counts),
                         'd_in_range_any_edition':sum(any(PHOTO[i-l][2]<=v[0]<=PHOTO[i-l][3] for v in counts[i].values()) for i in counts),
                         'kt_in_range_any_edition':sum(any(PHOTO[i-l][0]<=sum(v[1:3])<=PHOTO[i-l][1] for v in counts[i].values()) for i in counts)}
            r['manual_plus_text_min_per_line']=sum(min(min(w[1]+w[2] for w in counts[i].values()),PHOTO[i-l][0])
                +min(min(w[0] for w in counts[i].values()),PHOTO[i-l][2])-max(highq(i),PHOTO[i-l][-1]) for i in counts)-6
        else:
            r['star_cut_DKT']=[sum(low(i) for i in range(b,e)) for b,e in [(6,8),(8,10),(10,13),(13,14)]]
            r['less_last_line_and_six_but_including_numbers']=sum(low(i) for i in range(6,13))-6
        print(face,{k:v for k,v in r.items() if k not in ['rows','conservative_line_DKT','conservative_line_q']})
    Path('selected.json').write_text(json.dumps(out,sort_keys=True,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
