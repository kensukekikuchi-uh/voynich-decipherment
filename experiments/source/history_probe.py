#!/usr/bin/env python3
"""Historical source comparisons, no remote code, stdlib only.
python3 probe.py --fetch; python3 history_probe.py --fetch
TITUS and Monumenta texts are read locally for counted features only.
"""
import os,sys,math,re,hashlib,itertools,html,random,json,urllib.request,unicodedata,statistics
from collections import Counter,defaultdict
from pathlib import Path
import probe as q
D=q.D
URLS={'physica.html':'https://monumenta.ch/latein/text.php?inframe=1&links=1&rumpfid=Hildegardis+Abbatissa%2C+Physica&tabelle=Hildegardis_Abbatissa'}
TITUS={1:'titus.html',2:'tit02.html',4:'tit09.html',5:'tit10.html',6:'tit11.html',8:'tit13.html'}
for num,f in TITUS.items():
    part=1 if num==1 else int(f[3:5])
    URLS[f]='https://titus.uni-frankfurt.de/texte/etcs/germ/mhd/konrmeg/konrm%03d.htm'%part
def fetch():
    D.mkdir(exist_ok=True,parents=True)
    for name,u in URLS.items():
        if not (D/name).exists():(D/name).write_bytes(urllib.request.urlopen(u,timeout=90).read())
def norm(x):
    x=html.unescape(x).lower().replace('œ','oe').replace('æ','ae').replace('ß','ss').replace('ſ','s').replace('ʒ','z')
    x=unicodedata.normalize('NFKD',x)
    return re.sub('[^a-z]','',x).replace('j','i').replace('v','u')
def physica():
    s=(D/'physica.html').read_text(encoding='utf8')
    rows=re.findall(r'<a name="\d+" class="satznummer"[^>]*?&id=Hildegardis Abbatissa, Physica,\s*(\d+),\s*(\d+),\s*(\d+).*?</td><td>(.*?)</td></tr>',s,re.S)
    by=defaultdict(lambda:defaultdict(list))
    for book,ch,no,txt in rows:
        if int(ch)==0:continue
        stripped=html.unescape(re.sub('<[^>]*>',' ',txt))
        stripped=re.sub(r'\[.*?\]',' ',stripped)
        by[int(book)][int(ch)].extend(t for v in re.findall(r'[^\W\d_]+',stripped) if (t:=norm(v)))
    return {i:[v for v in data.values() if v] for i,data in by.items()}
def konrad(book):
    doc=(D/TITUS[book]).read_text(encoding='utf8')
    parts=re.split('Chapter / Strophe:',doc)
    out=[]
    for ch in (parts[1:] if len(parts)>1 else parts):
        row=[]
        for tag,size,key,disp in re.findall(r'''<a id=(we[a-z]+)(\d+) href="javascript:ci\(\d+,'([^']*)'\)">(.*?)</a>''',ch,re.S):
            w=norm(re.sub('<[^>]+>','',disp))
            if w:row.append((tag,size,w))
        if row:out.append(row)
    return out
def grab(book,body=True):
    return [[w for tag,n,w in row if n=='16' or not body] for row in konrad(book)]
def vms(file,selected='H',join=False,flag_all=False):
    # Keep token positions; unknowns are distinct markers, not removed.
    d=defaultdict(list)
    img={};lng={}
    for ln in (D/'ZL3b-n.txt').read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)>\s+<!.*?\$I=(\S+)',ln)
        if m:img[m[1]]=m[2];lng[m[1]]=re.search(r'\$L=(\S+)',ln)[1] if '$L=' in ln else '?'
    for ln in (D/file).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)\.\d+,[^>]?P[^>]*>\s*(.+)$',ln)
        if not m:continue
        fol,x=m.groups()
        if selected and img.get(fol,'?') not in selected:continue
        x=re.sub(r'<[^>]*>','',x.replace('<->','.'))
        x=re.sub(r'\[([^:\]]+):[^\]]+\]',r'?\1' if flag_all else r'\1',x)
        if flag_all:x=x.replace(',','?,')
        x=re.sub(r'@\d+;','?',x)
        x=x.replace('{','').replace('}','').replace("'",'').replace(',','' if join else '.')
        for w in x.split('.'):
            if not w:continue
            d[fol].append(w if re.match(r'^[a-zA-Z0-9]+$',w) else '?'+fol+'.'+str(len(d[fol])))
    return dict(d),img,lng

def coverage(rows,n=5):
    # Strictly upper-bound a repeated slot whose position within the opening may vary.
    # Distinct rows containing a given form, not raw occurrences. Ignore uncertain words.
    sets=defaultdict(int)
    for j,row in enumerate(rows):
        for w in row[:n]:
            if '?' not in w:sets[w]|=1<<j
    rank=sorted(sets,key=lambda w:(-sets[w].bit_count(),w))
    f1=sets[rank[0]].bit_count()
    f2=max((sets[x]|sets[y]).bit_count() for x,y in itertools.combinations(rank,2))
    target=math.ceil(len(rows)*87/89) # optimistic minimum alphabet to attain Konrad's 2 forms
    cap=0
    for i,w in enumerate(rank,1):
        cap+=sets[w].bit_count()
        if cap>=target:break
    return dict(n=len(rows),width=n,one=f1,two=f2,uncertain=sum(any('?' in w for w in r[:n]) for r in rows),
           min_forms_for_Konrad_ratio_ignoring_overlaps=i,top=rank[:2],distinct_first=len(set(x[0] for x in rows)))
def opening(rows):
    x=coverage(rows)
    return dict(first_5=x,first_8=coverage(rows,8),second_word_max=max(Counter(w[1] for w in rows if len(w)>1).values()),
        counts_w5={item:sum(item in w[:5] for w in rows) for item in ('haizt','haizet','est','et')},
        haiz_union=sum(any(v in w[:5] for v in ('haizt','haizet')) for w in rows),
        est_et_union=sum(any(v in w[:5] for v in ('est','et')) for w in rows))
def vms_openings():
    metrics={}
    for name in ('ZL3b-n.txt','IT2a-n.txt','CD2a-n.txt'):
        d,img,lang=vms(name)
        rows=list(d.values())
        z=coverage(rows)
        out={'primary':z,'first_8':coverage(rows,8),'first_12':coverage(rows,12),
             'no_prose':sorted(k for k,j in img.items() if j=='H' and k not in d)}
        for label,x in [('A',[row for k,row in d.items() if lang[k]=='A']),
                        ('B',[row for k,row in d.items() if lang[k]=='B']),
                        ('join_soft',list(vms(name,join=True)[0].values())),
                        ('max_uncertainty',list(vms(name,flag_all=True)[0].values())),
                        ('anagram',[[q.bag(w) for w in row] for row in rows]),
                        ('drop_first_char',[[w[1:] if len(w)>1 and '?' not in w else w for w in row] for row in rows])]:
            out[label]=coverage(x)
        metrics[name]=out
    return metrics

def sign(words):
    # Exact relation under one injective monoalphabetic key shared by all words
    # in this window, even after allowing arbitrary within-word anagrams.
    # Per symbol, pack the vector of its occurrences into 6-bit fields (all words <64).
    d={}
    for i,w in enumerate(words):
        u=1<<(6*i)
        for c in w:d[c]=d.get(c,0)+u
    return tuple(sorted(d.values()))
def positions(rows,k):
    # Fast necessary small filter: each word individually must match a repetition profile.
    cache={}
    for key,row in rows.items():
        ids=[]
        for w in row:
            if '?' in w:ids.append(None);continue
            if w not in cache:
                assert len(w)<64
                cache[w]=q.pattern(w)
            ids.append(cache[w])
        for j in range(len(row)-k+1):
            shape=tuple(ids[j:j+k])
            if None not in shape:yield key,j,row,shape
def make_index(rows,k=4):
    index=defaultdict(lambda:defaultdict(list))
    for key,j,row,shape in positions(rows,k):index[shape][sign(row[j:j+k])].append((key,j,row))
    return index
def search(index,target,k=4):
    data=Counter();witness=None;longest=k-1
    for key,j,row,shape in positions(target,k):
        if shape not in index:continue
        for name,t,r in index[shape].get(sign(row[j:j+k]),[]):
            m=k;data[k]+=1
            while j+m<len(row) and t+m<len(r) and '?' not in row[j+m] and '?' not in r[t+m] and sign(row[j:j+m+1])==sign(r[t:t+m+1]):
                m+=1;data[m]+=1
            if m>longest:
                longest=m;witness=dict(reference=name,offset_1=t+1,query=key,query_offset_1=j+1)
    return dict(exact_pairs_ge_4={str(i):data[i] for i in range(k,max(8,longest)+1)},max_if_ge_4=longest if longest>=4 else None,example=witness)
def code_control(rows):
    # 100 independently sampled 12-word fragments; one fixed key, within-word anagrams.
    rng=random.Random(792341)
    chars=sorted(set(c for row in rows.values() for w in row for c in w))
    key=dict(zip(chars,rng.sample(chars,len(chars))))
    samples={}
    for i in range(100):
        orig=rng.choice([v for v in rows.values() if len(v)>=12]);s=rng.randrange(len(orig)-11)
        t=[''.join(key[c] for c in rng.sample(w,len(w))) for w in orig[s:s+12]]
        samples[i]=t
    return samples
def chunks(docs,tag):
    return {tag+str(j+1):row for j,row in enumerate(docs)}
def compare():
    h=physica()
    docs={'Konrad_V':grab(5),'Konrad_IV':grab(4),'Konrad_I':grab(1),'Konrad_II':grab(2),
          'Konrad_VI':grab(6),'Konrad_VIII':grab(8),'Physica_I':h[1],'Physica_III':h[3],
          'Physica_other':[w for b,rows in h.items() if b not in (1,3) for w in rows]}
    def merge(names):return {i:w for name in names for i,w in chunks(docs[name],name+'_').items()}
    targets={}
    for src in ('IT2a-n.txt','ZL3b-n.txt','CD2a-n.txt'):
        r,im,lg=vms(src,None)
        targets[src]=r
        if src!='CD2a-n.txt':targets[src+'_bench']={k:[q.bench(w) for w in row] for k,row in r.items()}
    targets['ZL_join_bench']={k:[q.bench(w) for w in row] for k,row in vms('ZL3b-n.txt',None,join=True)[0].items()}
    out={'reference_sizes':{k:dict(chunks=len(v),tokens=len(q.flatten(v))) for k,v in docs.items()},
         'target_sizes':{k:dict(pages=len(v),tokens=len(q.flatten(v.values()))) for k,v in targets.items()}}
    for family in ('Konrad','Physica'):
        refs=merge(n for n in docs if n.startswith(family))
        local=make_index(refs)
        positives=code_control(refs)
        controls=[search(local,{k:row})['max_if_ge_4'] for k,row in positives.items()]
        out[family]=dict(known_recoveries_12_of_100=sum(n==12 for n in controls),tests={})
        assert out[family]['known_recoveries_12_of_100']==100
        for key,target in targets.items():
            out[family]['tests'][key]=search(local,target)
        del local
        pair=['Konrad_V','Konrad_IV'] if family=='Konrad' else ['Physica_I','Physica_III']
        out[family]['same_domain_other_book']=search(make_index(merge(pair[:1])),merge(pair[1:]))
    return out
def audit_dates():
    # Hodgins 2009 Table 2. f68 has two preparations; four samples enter the combination.
    def avg(x):
        a=[(x,35),(506,35),(514,35),(490,37)]
        z=sum(1/s**2 for v,s in a)
        return dict(age_BP=sum(v/s**2 for v,s in a)/z,sd_BP=1/math.sqrt(z))
    return {'using_treated_f68':avg(550),'using_untreated_f68':avg(488),'dating_source':'https://voynich.nu/papers/Carbon_GH_2009.pdf'}
def run():
    if '--fetch' in sys.argv:fetch()
    record={'inputs':{n:dict(url=url,sha256=hashlib.sha256((D/n).read_bytes()).hexdigest()) for n,url in URLS.items()}}
    h=physica()
    record['dates']=audit_dates()
    record['openings']={'Konrad_V':opening(grab(5)),'Konrad_IV':opening(grab(4)),
        'Physica_I':opening(h[1]),'Physica_III':opening(h[3]),'VMS':vms_openings()}
    record['openings']['Konrad_V']['Latin_first']=sum([z for z in row if z[1]=='16'][0][0]=='wela' for row in konrad(5))
    print('openings',[(k,x['primary'],x['max_uncertainty']['uncertain']) for k,x in record['openings']['VMS'].items()])
    record['passages']=compare()
    for k in ('Konrad','Physica'):
        print(k,[(n,t['max_if_ge_4']) for n,t in record['passages'][k]['tests'].items()],record['passages'][k]['same_domain_other_book'])
    (q.HERE/'history_results.json').write_text(json.dumps(record,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
