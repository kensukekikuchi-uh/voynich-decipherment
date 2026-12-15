"""Test if a caption's spelling is more often found in the neighboring text than in other panels.
Preserve the panel (all labels as a block); restrict exchange to section and quire.
Positive matches alone cannot supply translation or identify depicted objects.
"""
from plant_bridge import *
SECTIONS={'P':(['Lf','Lc'],'P'),'B':(['Ln','Lt'],'P'),'Z':(['Lz'],'C'),'A':(['Ls'],'CP')}
def load(t,strict):
    meta,loc,para,labels=corpus(t);body=defaultdict(list);caps=defaultdict(list);whole=[]
    for (pg,i),(r,ws,raw) in loc.items():
        b=re.sub(r'<[^>]*>','',raw);b=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',b)
        s=re.sub("[{},.'\\s]+",'',b)
        whole.append(s)
        sec=meta[pg].get('I','-')
        if sec not in SECTIONS:continue
        labs,txt=SECTIONS[sec]
        if r in labs:
            if not ws or '?' in b or '@' in b:continue
            if strict and (len(ws)!=1 or re.search(r'[,.?@\[\]]',re.sub(r'<[^>]+>','',raw))):continue
            caps[pg].append((i,r,''.join(ws)))
        elif r[:1] in txt:body[pg].append((i,r,ws,s))
    return meta,body,caps,whole
def run(t,strict):
    meta,body,caps,whole=load(t,strict)
    pages=sorted(set(body)&set(caps))
    grouped=[(meta[p].get('I','-'),meta[p].get('Q','-'),meta[p].get('H','-')) for p in pages]
    names=['exact_word','contiguous','rare_contiguous','end_in_body','long_contiguous','whole_rare','shape_ngram']
    n=len(pages)
    x=np.zeros((n,n,len(names)))
    match=[];freq={}
    docs={p:[w for _,_,ws,_ in body[p] for w in ws] for p in pages}
    idf=idfs(docs,'ng')
    for i,p in enumerate(pages):
        for k,r,w in caps[p]:
            if w not in freq:freq[w]=sum(s.count(w) for s in whole)
            rare=freq[w]==2
            for j,pp in enumerate(pages):
                if grouped[i]!=grouped[j]:continue
                exact=any(w in ws for _,_,ws,s in body[pp])
                seq=[ii for ii,_,_,s in body[pp] if w in s]
                end=any(s.endswith(w) for ii,_,_,s in body[pp])
                x[i,j,:6]+=[exact,bool(seq),rare and bool(seq),end,len(pack(w))>=6 and bool(seq),exact and rare]
                if seq:match.append([p,k,r,w,freq[w],pp,';'.join(map(str,seq)),int(p==pp),int(exact),int(end)])
        cap=[z[2] for z in caps[p]]
        for j,pp in enumerate(pages):
            if grouped[i]==grouped[j]:x[i,j,6]=cos(vector(cap,idf,'ng'),vector(docs[pp],idf,'ng'))
    if strict:
        with open(ROOT/(t+'-panel-matches.csv'),'w',encoding='utf-8-sig') as f:
            c=csv.writer(f);c.writerow(['caption_panel','locus','role','string','total_hits','body_panel','line_numbers','same_panel','whole_word','at_end']);c.writerows(match)
    results={}
    for sec in ('P','B','Z','A','all'):
        ix=[i for i in range(n) if sec=='all' or grouped[i][0]==sec]
        test=permute(x[ix][:,ix,:],[grouped[i] for i in ix],names,seed=408663,nsim=19999)
        results[sec]=dict(panels=len(ix),labels=sum(len(caps[pages[i]]) for i in ix),tests=test)
        print(t,strict,sec,len(ix),results[sec]['labels'],[(round(v['obs'],2),round(v['null'],2),v['p_maxT']) for v in test.values()])
    return results
def main():
    out={t:{str(strict):run(t,strict) for strict in (True,False)} for t in DIGEST}
    json.dump(out,open(ROOT/'panel_bridge.json','w'),indent=2)
if __name__=='__main__':main()
