from core import *
def same_source(rr,fields):
    return {f:(' '.join(d[-1]for d in rr[f])==fields[f]) for f in fields}
def details():
    verify()
    doc=fitz.open(path('output/Voynich_Decipherment.pdf'))
    fields={f:clean_field(x['text'])for f,x in data('input/voynich_full_transcription.csv').items()}
    outputs=data('output/decoded_folios.csv')
    raw_orig=build('input/LSI_ivtff_0d_original.txt')
    raw_cut=build()
    assert set(raw_orig)-set(fields)=={'1r'}
    assert all(same_source(raw_orig,fields).values())
    assert {f for f,g in same_source(raw_cut,fields).items()if not g}=={'1v'}
    original=raw_orig['1v']
    assert [x[1:]for x in original[1:]]==[x[1:]for x in raw_cut['1v']]
    pnotes={'1v':10,'3r':12}
    per={};counts=Counter();hist=Counter();lv=Counter();readers=Counter();variants=Counter()
    for f in fields:
        rs=raw_orig[f]
        groups=defaultdict(list)
        for n,tag,r,t in rs:
            assert not tag.startswith('unknown')
            groups[tag].append((r,t));readers[r]+=1
        spec=Counter(tags=len(groups),rows=len(rs),multiple=sum(len(set(r for r,t in a))>1 for a in groups.values()),
             versions_differ=sum(len(set(t for r,t in a))>1 for a in groups.values()))
        cnt=Counter([len(a)for a in groups.values()]);hist.update(cnt)
        variants.update([''.join(r for r,t in a)for a in groups.values()])
        before=outputs[f]['latin'].split()
        single=decode(first_only(rs),ctx(f))
        after=latin(single).split()
        spec['pages_with_alternates']=int(spec['multiple']>0)
        spec['changed_pages']=int(after!=before)
        counts.update(spec)
        lv.update(dict(before=len(before),after=len(after)))
        per[f]=dict(summary=spec,multiplicity=dict(cnt),n0=len(before),single=score(single))
        if f in pnotes:
            n=pnotes[f]
            p=doc[n-1].get_text().split('EVA\n',1)[1].split('\nLatin\n',1)
            frompdf=' '.join(p[0].split())
            printlat=' '.join(p[1].split())
            printlat=printlat.split(' English')[0] # chapter may continue on the next page
            ncomp=min(len(before),len(printlat.split()))
            assert frompdf==fields[f] and before[:ncomp]==printlat.split()[:ncomp]
            i=next(i for i,(x,y) in enumerate(zip(before,after))if x!=y)
            def tag_info(t):return dict(locus=t[1],row=t[0],transcriber=t[2],normalized_length=len(t[3]))
            per[f]['case']=dict(pdf_page=n,included_opening=[tag_info(t)for t in rs[:4]],
                first_lat_diff_word=i+1,full_at_diff=before[i],single_at_diff=after[i],
                pdf_eva_equality=True,pdf_latin_prefix_matched=ncomp,
                alternative_opener=score(decode(' '.join(t[3]for t in rs[:3]),ctx(f))),
                single_opener=score(decode(rs[0][-1],ctx(f))))
    # Legacy guide is an independent stratum; do not make assumptions about CSV generation.
    english='a straight short thick descending stroke with a'
    witness=[n for n,st in enumerate(raw('input/LSI_ivtff_0d_original.txt').split('\n'),1)
                if english in clean(st)]
    guide=[n for n,st in enumerate(raw('translation_guide.md').splitlines(),1)if english in clean(st)]
    assert witness==[38896]
    return dict(original_matches=len(fields),extra_source_folio='1r',cut_input_matches=len(fields)-1,
           cut_missing_at='1v.1;H',counts=counts,hist=hist,readers=readers,latin_totals=lv,
           mean_single=round(S.mean(x['single']['LexAl']for x in per.values()),8),
           first_aliases=variants.most_common(10),
           guide_legacy_comment=dict(source_lines=witness,guide_lines=guide,csv_rows=sum(english in x for x in fields.values())),
           per=per)
if __name__=='__main__':print(json.dumps(details(),indent=2))

