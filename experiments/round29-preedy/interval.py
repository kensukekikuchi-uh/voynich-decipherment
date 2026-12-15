"""f21r: test the author's day/gate allocation, not the earlier single-instant tables."""
from pathlib import Path
from collections import Counter
import csv,hashlib,io,itertools,json,sys,re
from predict import checked,PLANETS,HOLD
from score import parse_words,ed
HS = {line.split()[1]:line.split()[0] for line in """a312f0d88bdac18d4ef988d51683b67a9852c085bd8d29fada9347df0dbb80ce  21r-E1399.csv
3ff52ce04a1ba8ac43a65b846739fa1deed1b4357db0bae7ec3fba5ca9177e2a  21r-E1400.csv
0bebb906152f6a2173fb97f4ce81ecdbbd8e7877d4941bb719e97533d78e68b3  21r-E1401.csv
df0c23b3df656e3106f9189361a88d770bbb0ab99123cdacfafd988f5bba9f61  21r-P1399.csv
c78cfa165dbd2003c4e5861422dddaca4d51bc84af6c8cfdc10cebba13b996d0  21r-P1400.csv
4d1786e79504ad8b28e04c7ba5293136f2604a23958e19960f1c0fe4069d7517  21r-P1401.csv
59325e4a2e21d903745103d8514c9b9e246eaf7156253319b01d85a434e6c334  21r-windows.csv
65a1b14149a9114fc82faafca1b6c22b13940df579637b59c9bc03f4b6c49c49  21r.csv""".splitlines()}
# f q k p t = Mercury Venus Mars Jupiter Saturn, each column holds rise/set, then longitude
COL = dict(zip(PLANETS,[8,11,14,17,20]))
YEARS=(1399,1400,1401)
ALL=[''.join(p) for p in itertools.permutations(PLANETS)]
def ordinal_table(y):
    return [f'{d} {mo} {y}' for mo,n in zip('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),[31,28+(y%4==0),31,30,31,30,31,31,30,31,30,31]) for d in range(1,n+1)]
def extract(rows):
    return [(a,p,b) for a,p,b in zip(*rows[3:6]) if p not in ['','N/A','Planet appearance between gates']]
def minint(v):
    h,m=map(int,v.split(':'));assert 0<=h<=23 and 0<=m<60
    return 60*h+m
def riset(v):
    a,b=map(minint,v.split('-'));assert a!=b
    return a,b
def angle(s,p):
    return abs((float(s)-float(p)+180)%360-180)
def gate(label,start,solar):
    tag,n=label.rsplit(' ',1)
    j=start+int(n)-1
    return j*1440+{'Midnight start day':0,'Midnight end day':1440,'Sunrise day':solar[j][0],'Sunset day':solar[j][1]}[tag]
def zones(a,b,sky):
    # minimum minutes before/after the time range to any visibility, or to a rise/set
    # all requested margins <=120; only the actual civil day(s) and one on either side needed
    assert a<=b
    hor=ordinary=1e9
    for d in range(max(0,a//1440-1),min(len(sky),b//1440+2)):
        t=d*1440
        r,s=sky[d]
        for x in [r+t,s+t]:hor=min(hor,max(0,x-b,a-x))
        ranges=[(0,s),(r,1440)] if r>s else [(r,s)]
        for u,v in ranges:ordinary=min(ordinary,max(0,t+u-b,a-(t+v)))
    return hor,ordinary
def year(data,y):
    table=data[f'21r-E{y}.csv'][4:]
    schedule=extract(data['21r.csv'])
    assert len(schedule)==72 and schedule==extract(data[f'21r-P{y}.csv'])
    days=ordinal_table(y)
    assert [r[0] for r in table]==days
    sol=[riset(r[1]) for r in table]
    ps={p:[riset(r[c]) for r in table] for p,c in COL.items()}
    nw=len(days)-109
    cat=YEARS.index(y)*2
    reported=[(days.index(r[cat]),days.index(r[cat+1])) for r in data['21r-windows.csv'][12:] if r[cat] in days]
    dates={i for i,j in reported}
    assert len(dates)==len(reported)
    # For each start, max required tolerance over all cells assigned the same original glyph.
    masks={(a,b):[] for a in PLANETS for b in PLANETS}
    for i in range(nw):
        worst={(a,b):[0,0]for a in PLANETS for b in PLANETS}
        for lo,name,hi in schedule:
            x,z=gate(lo,i,sol),gate(hi,i,sol)
            g=parse_words(name);assert len(g)==1
            typ=0 if 'Horizon' in name else 1
            for p in PLANETS:
                d=zones(x,z,ps[p])[typ]
                worst[g,p][typ]=max(worst[g,p][typ],d)
        for key,w in worst.items():masks[key].append(w)
    out={'rows':len(days),'candidate_starts':nw,'reported':len(dates),
         'reported_inclusive_lengths':dict(Counter(j-i+1 for i,j in reported)),
         'Mercury_last_set_minute':max(s for r,s in ps['f'])}
    raw={}
    for a,b in [(30,0),(30,70),(30,120),(0,0)]:
        label=f'sky{a}_venus_horizon{b}'
        lim={'f':120,'q':b,'k':70,'p':70,'t':70} if a else {p:0 for p in PLANETS}
        good={pair:{i for i,(hor,sky) in enumerate(ws) if sky<=a and hor<=lim[pair[1]]}for pair,ws in masks.items()}
        counts={}
        for order in ALL:
            choices=dict(zip(PLANETS,order))
            success=set.intersection(*(good[g,choices[g]] for g in PLANETS))
            arc=[(i,angle(table[i][2],table[i][COL[choices['p']]+1]))for i in sorted(success)]
            hits=[[i for i,j in arc if min(abs(j-t)for t in ts)<=.60000001]for ts in [[90,120,180],[60,90,120,180]]]
            counts[order]=[len(success),len(hits[0]),len(hits[1])]
            if order==PLANETS:
                out[label]={'starts':len(success),'reported_hit':len(dates&success),'extra':len(success-dates),
                    'miss':len(dates-success),'first_miss':days[min(dates-success)] if dates-success else None,
                    'first_extra':days[min(success-dates)] if success-dates else None,
                    'year_boundary_success':[i for i in [0,nw-1] if i in success],
                    'harmonic_starts90':[days[i] for i in hits[0]],'harmonic_starts60':[days[i]for i in hits[1]]}
        raw[label]=counts
    return out,raw
def run(path):
    data={k:list(csv.reader(io.StringIO(checked(Path(path)/k,v))))for k,v in HS.items()}
    schedule=extract(data['21r.csv'])
    g=''.join(parse_words(name) for lo,name,hi in schedule)
    fs=json.loads(checked('predictions.json','06bcf026da9321f6799de407834a0dc4e7f81c2bbac523a5485b7fef17fcaf89'))
    out={'events':len(g),'counts':dict(Counter(g)),'planet_order':{},'years':{},'permutations':{}}
    for e in ['ZL','IT']:
        raw=''.join(c for i in sorted((k for k in fs if k.startswith('f21r.')),key=lambda s:int(s.split('.')[1]))for c in fs[i][e]['events'] if c in PLANETS+'?')
        out['planet_order'][e]={'n':len(raw),'edit':ed(raw,g),'equal':raw==g}
    ys={}
    for y in YEARS:out['years'][y],ys[y]=year(data,y)
    for mode in ys[1399]:
        for scope in ['Venus_fixed','all']:
            subset=[p for p in ALL if scope=='all' or p[1]=='q']
            results={p:[ys[y][mode][p]for y in YEARS]for p in subset}
            totals={p:sum(s[0]for s in v)for p,v in results.items()}
            base=totals[PLANETS]
            report={'N':len(subset),'identity_total':base,'identity_rank':1+sum(v>base for v in totals.values()),
              'ties_including_identity':sum(v==base for v in totals.values()),
              'all_three_years_positive_including_identity':[sum(all(x[j]>0 for x in v) for v in results.values())for j in range(3)],
              'strongest_permutation':max(totals,key=totals.get),'strongest_total':max(totals.values()),
              'counts_by_year':results}
            out['permutations'][scope+'_'+mode]=report
    return out
def test():
    assert angle(350,9)==19 and angle(0,180)==180
    assert zones(0,125,[(65,310)])[1]==0
    assert zones(60,95,[(30,140)])==(30,0)
    assert zones(120,200,[(1315,69)])==(51,51)
    assert zones(1430,1439,[(600,700),(10,490)])==(11,11)
    assert zones(1440,1560,[(120,680),(1315,69)])==(0,0)
    assert len(ordinal_table(1400))==366
if __name__=='__main__':
    test()
    print(json.dumps(run(sys.argv[1]),sort_keys=True,separators=(',',':')))
