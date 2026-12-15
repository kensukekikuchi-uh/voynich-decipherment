"""Robustness pass after quantitative inspection; see AUDIT-DESIGN.md."""
from entropy import stats,fly,matched,words,boot,ci
from frames import *
from fetch import IVTFF
from difflib import SequenceMatcher
OUT=HERE/'audit.json'
def nospecial(a):
    if a.get('utf').lower() in ('o','c\u0301'):return ''
    return deword(a.get('ascii'))
def marked(a):
    if not nospecial(a):return ''
    w=germ_word(a)
    return w[1] if w else ''
def keep_de(D,render,split):
    data,_=de_sections(D,'F120',render);root=ET.parse(D/'F120.xml');context=pages(root)
    bad={x[0][-1] for x in context.values()if x[0][0] in ('055','056')}
    fit=[];test=[]
    for r in data:
        if bad.intersection(r.lines):continue
        labels=set(split[g]for g in r.groups)
        if len(labels)!=1:continue
        (fit if labels=={'fit'} else test).append(r)
    return fit,test
def clean(D,V,s1,s2):
    rows,meta=german(D/'F120.xml',True)
    test=[r for r in rows if s1[r.group]=='test']
    out=dict(meta=meta,changed=sum(w[0]!=w[1]for r in test for w in r.words))
    draws=boot(test)
    for i,label in enumerate(['expanded','mark','omit']):
        d,z=stats(fly(test,i),draws);d.update(words(test,i))
        if i==0:base=z
        else:d['pairedH2diff95']=ci(z-base)
        out[label]=d
    out['matched']=matched(test,fly(vw(V,True),0))
    for label,render in [('deword',nospecial),('mark',marked)]:
        fit,test=keep_de(D,render,s2)
        out['sections_'+label]=compare(fit,test)
        if label=='deword':out['readable']=explicit([r for r in test if len(r.words)>=15])
    return out
def alternate(D,data,f):
    p=check(D/f,IVTFF[f]);byid={}
    for row in p.read_text('latin1').splitlines():
        m=re.fullmatch(r'<([^>,.]+)\.([^>]+),.(P.)>\s*(.*)',row)
        if not m:continue
        pg,n,mode,s=m.groups()
        if mode=='P0':byid[pg+'.'+n]=eva(s)
    out=[];dropped=[];dist=[]
    for r in data:
        ids=tuple(dict.fromkeys(r.lines))
        if not all(z in byid for z in ids):dropped.append((r.key,'missing_id'));continue
        w=tuple(k for z in ids for k in byid[z])
        ls=tuple(z for z in ids for k in byid[z])
        ratio=SequenceMatcher(None,''.join(r.words),''.join(w),autojunk=False).ratio()
        if ratio<.50:dropped.append((r.key,'uncertain_alignment',ratio));continue
        out.append(replace(r,words=w,lines=ls));dist.append(ratio)
    return out,dict(retained=len(out),failed=dropped,median_identity_heuristic=median(dist))
def cross(D,data):
    kinds={'ZL3b-n.txt':data};meta={}
    for f in ['IT2a-n.txt','RF1b-er.txt']:kinds[f],meta[f]=alternate(D,data,f)
    common=set.intersection(*({r.key for r in cases if len(r.words)>=15}for cases in kinds.values()))
    out={'alignment':meta,'common':len(common),'sets':{}}
    for k,rows in kinds.items():
        fit,test,_=assign(rows,'Q20')
        grp={}
        for tag,flt in [('all',lambda r:True),('overlap',lambda r:r.key in common)]:
            grp[tag]=compare([r for r in fit if flt(r)],[r for r in test if flt(r)],withlines=False)
        out['sets'][k]=grp
    return out
def recseq(r,k,tail):
    s=''.join(w or '?' for w in r.words)
    n=len(s)
    if n<60 or len(r.words)<15:return
    def feat(i):return {s[x:x+k] for x in range(i,i+21-k)if '?'not in s[x:x+k]}
    offset=n-20 if tail else 0;edge=feat(offset)
    # Count the union of eligible interior-window indices for each distinct n-gram.
    # Specifically, window starts 20 ... n-40 include position j if j+k-20 <= i <= j.
    counter=Counter();prev={}
    for j in range(20,n-20-k+1):
        chunk=s[j:j+k]
        if '?' in chunk:continue
        hi=min(j,n-40);lo=max(20,j+k-20,prev.get(chunk,19)+1)
        counter[chunk]+=max(0,hi-lo+1);prev[chunk]=hi
    assert all(0<=v<=n-59 for v in counter.values())
    return edge,counter,n-59,r.key,r.groups[0],'?' not in s[offset:offset+20]
def char_edges(fit,test):
    out={}
    for k in [4,8]:
        for tail in [False,True]:
            key=('end.' if tail else 'start.')+str(k)
            tr=[e for r in fit if (e:=recseq(r,k,tail))];ts=[e for r in test if (e:=recseq(r,k,tail))]
            sel=pick(tr)
            out[key]={'train':sel,'test':score(ts,sel['key'])if sel else None,'max_observed':peak(ts)}
    return out
def individual(fit,test):
    # Compare first characters of first and subsequent lines, unconditional on lengths of the lines themselves.
    def extract(r):
        first=[s for j,s in enumerate(r.words) if j==0 or r.lines[j-1]!=r.lines[j]]
        if not first or not first[0]or len(first)<2:return
        later=[k[0] for k in first[1:]if k]
        if not later:return
        return {first[0][0]},Counter(later),len(later),r.key,r.groups[0],True
    rows=[q for r in fit if len(r.words)>=15 and (q:=extract(r))]
    assess=[q for r in test if len(r.words)>=15 and (q:=extract(r))]
    sel=pick(rows);t=score(assess,sel['key'])
    top=sorted({s for a,*_ in rows for s in a})
    return dict(train=sel,test=t,all_onsets={k:list(score(assess,k)[j]for j in ['hits','expected'])for k in top})
def ceiling(m):
    x=m['count'];n=m['complete'];res={}
    for p in [.10,.20]:
        res[str(p)]=sum(math.comb(n,j)*p**j*(1-p)**(n-j)for j in range(x+1))
    return dict(maximum=x,N=n,illustrative_binomial_cdf=res)
def main(D,V,Alt):
    verify(D);s1=json.loads((HERE/'entropy.json').read_text())['controls']['F120']['groups']
    f=json.loads((HERE/'frames.json').read_text());s2=f['splits']['F120']['groups']
    data,_,_=vms(V);z=clean(D,V,s1,s2)
    output={'clean_F120':z,'alternative_readings':cross(Alt,data['Q20']),'no_spaces':{},'line_first':{},'illustrative_power':{}}
    for name,parts in [('Q20',assign(data['Q20'],'Q20')[:2]),('otherB',assign(data['otherB'],'otherB')[:2]),
                       ('F120_clean',keep_de(D,nospecial,s2)),('F120_mark',keep_de(D,marked,s2)),
                       ('Add9308',assign(cambridge(D)[0],'Add9308')[:2])]:
        output['no_spaces'][name]=char_edges(*parts);output['line_first'][name]=individual(*parts)
    for k,m in f['primary']['Q20']['models'].items():
        output['illustrative_power'][k]=ceiling(m['max_observed'])
    write(OUT,output)
    print('F120 conservative',[(k,z[k]['H2'],z[k]['words'],z[k]['word_equal'],z[k]['word_pairs'])for k in ['expanded','mark','omit']])
    print('F120 matched',[z['matched'][x]['H2']for x in ['VM','expanded','mark','omit']])
    for n,a in output['alternative_readings']['sets'].items():
        print(n,a['overlap']['test']['sections'],[(t,a['all']['models'][t]['max_observed'])for t in ['start.word','start.pair','end.pair']])
    for n,ns in output['no_spaces'].items():
        print(n,[(k,x['train'] and x['train']['key'],x['test']and x['test']['hits'],round(x['test']['expected'],2)if x['test']else None,x['max_observed']['count'],x['max_observed']['complete'])for k,x in ns.items()])
        x=output['line_first'][n];print('line initials',x['train']['key'],x['test']['hits'],x['test']['test_n'],round(x['test']['expected'],2))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent/'ZL3b-n.txt',Path(sys.argv[3])if len(sys.argv)>3 else HERE.parent/'calendar')
