"""Explain failed f21r windows. Post-hoc diagnosis, not a fresh holdout."""
from interval import *
from physics import get_table
DATES={1399:['14 Feb'],1400:['15 Mar','16 Mar','11 May'],1401:['19 Jan','18 Feb','19 Feb']}
def run_diag(path):
    data={k:list(csv.reader(io.StringIO(checked(Path(path)/k,v))))for k,v in HS.items()}
    report=get_table(path,'21r-doc2')
    out={}
    for y in YEARS:
        ephem=data[f'21r-E{y}.csv'][4:]
        matrix=data[f'21r-P{y}.csv']
        seq=extract(data['21r.csv']);days=ordinal_table(y)
        assert len(seq)==72 and extract(matrix)==seq and [x[0] for x in ephem]==days
        assert [x[1:3]for x in matrix[7:7+len(days)]]==[x[:2]for x in ephem]
        sun=[riset(r[1]) for r in ephem]
        sky={p:[riset(r[c])for r in ephem]for p,c in COL.items()}
        cat=YEARS.index(y)*2
        windows=[(days.index(r[cat]),days.index(r[cat+1])) for r in data['21r-windows.csv'][12:] if r[cat] in days]
        left,right=min(i for i,j in windows),max(j for i,j in windows)
        discrepancy=[]
        columns=[j for j,p in enumerate(matrix[4])if p not in ('','N/A','Planet appearance between gates')]
        for k,j in enumerate(columns,1):
            g=parse_words(matrix[4][j]);assert len(g)==1
            mismatch=sum(r[j]!=t[COL[g]]for r,t in zip(matrix[7:],ephem))
            if mismatch:
                ident=[p for p in COL if all(r[j]==t[COL[p]]for r,t in zip(matrix[7:],ephem))]
                discrepancy.append(dict(event=k,column=j+1,label=g,days_mismatched=mismatch,exact_series=ident))
        def diagnostics(i):
            errs={}
            for m,(lo,name,hi) in enumerate(seq,1):
                a,b=gate(lo,i,sun),gate(hi,i,sun)
                g=parse_words(name)
                typ=0 if 'Horizon' in name else 1
                d=zones(a,b,sky[g])[typ]
                tol=30 if typ else 120 if g=='f' else 70
                if d>tol:errs[m]=[d,tol]
            return errs
        freq=Counter(k for i,j in windows for k in diagnostics(i))
        rec={'event_failures_across_listed':dict(freq),'mislabeled_or_data_discrepancies':discrepancy,
             'listed_total':len(windows),'examples':{}}
        named=json.dumps(report[y-1399])
        for day in DATES[y]:
            d=day+' '+str(y);i=days.index(d)
            assert any(s==i for s,e in windows)
            dg=angle(ephem[i][2],ephem[i][COL['p']+1])
            target=min([90,120,180],key=lambda u:abs(dg-u))
            assert abs(dg-target)<=.6000001
            assert ('%.2f'%dg) in named
            rec['examples'][d]=dict(jupiter_solar_longitude_separation_deg=round(dg,2),target_deg=target,failures_gap_tolerance_min=diagnostics(i))
        # The candidate endpoints can vary. Instead of imposing any offset, grant
        # the whole union envelope as a possible date for every Venus dawn event.
        events=[n for n,(a,g,b)in enumerate(seq,1)if parse_words(g)=='q' and 'Horizon'not in g and a.startswith('Midnight start')and b.startswith('Sunrise')and a.split()[-1]==b.split()[-1]]
        assert events==[5,16,23,27,59]
        gaps=[zones(i*1440,i*1440+sun[i][0],sky['q'])[1]for i in range(len(days))]
        rec['envelope']={'first':days[left],'last':days[right],'all_days':right-left+1,
                'number_of_permitted_dawn_days':sum(g<=30 for g in gaps[left:right+1]),
                'minimum_gap_min':min(gaps[left:right+1]),'venus_dawn_events':events}
        if y==1401:
            assert not discrepancy and left>0
            assert all(a<b for a,b in sky['q'][left-1:right+1])
            # Independent arithmetic: no wrap, no late setting spilling into next dawn.
            prev=min(1440-sky['q'][i-1][1] for i in range(left,right+1))
            dawn=min(sky['q'][i][0]-sun[i][0] for i in range(left,right+1))
            assert min(prev,dawn)==min(gaps[left:right+1])==48
            rec['envelope'].update({'shortest_prev_set_lead_min':prev,'shortest_late_rise_min':dawn,
                 'first_dawn_pass_in_supplied_year':next(days[i] for i,v in enumerate(gaps) if v<=30)})
            assert all(freq[n]==len(windows)==56 for n in events)
            i=days.index('26 Jan 1401')
            assert (sun[i][0],sky['q'][i][0])==(435,485)
            rec['example_1401_01_26']={'sunrise_min_after_midnight':sun[i][0],'venus_rise_min_after_midnight':sky['q'][i][0]}
        out[y]=rec
    return out
if __name__=='__main__':print(json.dumps(run_diag(sys.argv[1]),sort_keys=True,indent=1))
