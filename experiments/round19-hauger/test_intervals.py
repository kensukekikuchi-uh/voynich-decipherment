"""No estimated characters per word or per line. Bounds count protected visible features only."""
import re,json,sys,math
from pathlib import Path
from collections import Counter,defaultdict
from calibrate import project,count,check
CODES=['IT2a','VT0e','ZL3b']
def book(face):
    n=int(face[1:-1])
    if face in ['f108v','f77r','f116v']:return None
    return 'Q20' if 103<=n<=116 else ('Q13' if 75<=n<=84 else None)
def load(root,key):
    d={}
    for line in (root/(key+'-n.txt')).read_text('latin1').splitlines():
        m=re.fullmatch(r'<(f[0-9]+[rv])\.([0-9]+),.P0>\s*(.+)',line)
        if not m:continue
        face,n,s=m.groups()
        if not book(face):continue
        loc=(face,int(n))
        assert loc not in d
        # Leading/trailing markup removed before checking for the letter f.
        # Comments indicating a substantive problem exclude the whole row.
        note=tuple(re.findall(r'<!([^>]*)>',s))
        a,b=('<%>' in s),('<$>' in s)
        cut=any(re.search(r'gap|hole|unclear|lost|mask|miss|intrud|scrat',v,re.I) for v in note)
        s=re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>|<[-~]>','',s)
        s=s.replace('{','').replace('}','')
        bad=cut or not re.fullmatch(r'[a-z\[\]:.,\s]+',s)
        flag=bool(re.search('[fp]',s))
        st=re.sub(r'\[[^\]]*]','',s)
        bad=bad or not re.fullmatch(r'[a-z.,\s]+',st)
        d[loc]=(a,b,bool(bad),flag,st)
    return d
def statistics(loclist,dat):
    out=[]
    for c in CODES:
        x=''.join(dat[c][q][4] for q in loclist)
        pr=project(x)
        z=(x.count('d'),pr.count('A'),count(x))
        assert z[0]<=z[1]<=z[2]
        out.append(z)
    lo=tuple(min(t) for t in zip(*out))
    return dict(face=loclist[0][0],first=loclist[0][1],last=loclist[-1][1],n=len(loclist),
        by_edition=out,minima=lo,
        min_additional_resets=[max(0,math.ceil((k-2)/84)-1) for k in lo])
def intervals(dat,paragraph):
    all_loc=sorted(set.union(*(set(dd) for dd in dat.values())),key=lambda t:(int(t[0][1:-1]),t[0][-1],t[1]))
    totals={'Q13':Counter(),'Q20':Counter()}
    seen=[];cases=[];blocked=[]
    def flush():
        if seen:
            cases.append(statistics(seen,dat))
            seen.clear()
    for loc in all_loc:
        face,i=loc
        b=book(face)
        counter=totals[b]
        counter['any_positions']+=1
        vals=[dd[loc] for dd in dat.values() if loc in dd]
        reason='version' if len(vals)<3 else 'unclear' if any(v[2] for v in vals) else 'marker' if any(v[3] for v in vals) else None
        if reason:
            flush()
            counter[reason]+=1;blocked.append([face,i,reason])
            continue
        counter['used']+=1
        if seen and seen[-1]!=(face,i-1):flush()
        if paragraph and any(v[0] for v in vals):flush()
        seen.append(loc)
        if paragraph and any(v[1] for v in vals):flush()
    flush()
    return totals,cases,blocked
def main(root):
    check(root)
    dat={code:load(root,code) for code in CODES}
    result={'order':CODES,'projections':['d_only','dkt','AB'],'views':{}}
    for name,paragraph in [('across',False),('within',True)]:
        totals,cases,blocked=intervals(dat,paragraph)
        if name=='across':result['excluded_rows']=blocked
        else:assert result['excluded_rows']==blocked
        views=result['views'][name]={}
        for b in ('Q20','Q13'):
            rows=[r for r in cases if book(r['face'])==b]
            n=sum(r['n'] for r in rows)
            assert n==totals[b]['used']
            def order(which):
                return sorted(rows,key=lambda t:(-t['minima'][which],-t['minima'][2],int(t['face'][1:-1]),t['face'][-1],t['first']))
            win={a:order(i)[0] for i,a in enumerate(result['projections'])}
            counts=[sum(k['minima'][i]>86 for k in rows) for i in range(3)]
            views[b]=dict(coverage=totals[b],intervals=rows,sites=len(rows),exceptions=counts,highest=win)
            print(name,b,dict(totals[b]),len(rows),counts,[(r['face'],r['first'],r['last'],r['minima']) for r in win.values()])
    chosen={}
    for b in ('Q20','Q13'):
        W=result['views']['within'][b]['highest']
        A=result['views']['across'][b]['highest']
        r=W['dkt'] if W['dkt']['minima'][1]>86 else A['dkt']
        chosen[b]=[r]
        if W['dkt']['minima'][1]<=86 and W['AB']['minima'][2]>86 and W['AB']!=r:
            chosen[b].append(W['AB'])
    result['chosen']=chosen
    Path('intervals.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
