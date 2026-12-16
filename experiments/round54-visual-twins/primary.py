"""Primary reimplementation; all Attack 169 test slots, and place-specific probes."""
from common import *
def diagnostic(h,p,t):
 a,b,c=all_words[h],all_words[p],gather(p,t)
 cut=sorted(set(c)&set(a))
 byloc={}
 for loc in ['Lf','Lc','P','L']:
  byloc[loc]=[dict(line=n,rank=j+1,word=x)for n,(role,words)in rows[p].items() if n in t and loc in role for j,x in enumerate(words)if x in cut]
 return {'form':cut,'hits_by_type':byloc,'rare':[w for w in cut if DF[w]<=45],'missing_loci':[i for i in t if i not in rows[p]],'target':p,'from':h,'image_types':meta[h]['I']+meta[p]['I'],'currier':meta[h]['L']+meta[p]['L'],'numbered_lines':t,'label_only':sorted(set(gather(p,t,'L'))&set(a)-set(gather(p,t,'P'))),'rare_score':round(weight(rare(cut)),8)}
def prefix(w,pr):return round(100*(sum(x.startswith(pr)for x in w)/len(w)),2)
def case(h,p,t):
 left,right,reg=all_words[h],all_words[p],gather(p,t)
 f,s=shared(h,right);g,r=shared(h,reg)
 samples=[]
 for token in r[:10]:
  c=lambda y:sorted(w for w in set(y)if stem(w)==token)[:4]
  samples.append({'stem':token,'herbal_words':c(left),'pharma_reg_words':c(reg)})
 rare_words=[dict(word=x,manuscript_folio_df=DF[x])for x in g if DF[x]<=45]
 return dict(herbal_word_count=len(left),pharma_folio_word_count=len(right),pharma_register_word_count=len(reg),pharma_register_labels=list(gather(p,t,'L')),exact_folio_shared_words=f,exact_register_shared_words=g,stem_folio_shared_count=len(s),stem_register_shared_count=len(r),stem_register_shared=r,concrete_stem_bridges=samples,herbal_qo_rate=prefix(left,'qo'),pharma_reg_qo_rate=prefix(reg,'qo'),herbal_o_rate=prefix(left,'o'),pharma_reg_o_rate=prefix(reg,'o'),rare_diagnostic_register_words=sorted(rare_words,key=lambda x:x['manuscript_folio_df']))
def score169():
 cases=[];report={};n=0
 for base,expected,args in zip(sources,A['twin_pairs'],twins):
  got=case(*args)
  assert (base|got)==expected,[(k,expected[k],v)for k,v in got.items()if expected[k]!=v]
  n+=len(got);cases.append(got)
  report[base['pair_id']]=diagnostic(*args)
 ids=[f for f in all_words if re.fullmatch(r'f([1-9]|[1-5][0-9]|6[0-6])[rv]',f)]
 assert len(ids)==118
 def wgt(h,j):return weight(rare(set(all_words[h])&set(gather(*fixed[j]))))
 probs=[[wgt(h,j)for h in ids]for j in range(12)]
 rr=random.Random(169)
 trials=[math.fsum(rr.choice(v)for v in probs)for _ in range(1000)]
 avg=math.fsum(trials)/len(trials);sd=math.sqrt(math.fsum((x-avg)**2 for x in trials)/len(trials))
 exact_mean=math.fsum(math.fsum(v)/len(v)for v in probs)
 exact_sd=math.sqrt(math.fsum(math.fsum(x**2 for x in v)/len(v)-(math.fsum(v)/len(v))**2 for v in probs))
 ob=math.fsum(wgt(h,i)for i,h in enumerate(herbs))
 sum_k=lambda k:sum(z[k]for z in cases)
 mh=sum_k('herbal_qo_rate')/12;mp=sum_k('pharma_reg_qo_rate')/12
 summary=dict(total_visual_twin_pairs=12,folio_level_exact_word_pair_hit_rate_pct=100*sum(bool(z['exact_folio_shared_words'])for z in cases)/12,register_level_exact_word_pair_hit_rate_pct=100*sum(bool(z['exact_register_shared_words'])for z in cases)/12,register_level_stem_pair_hit_rate_pct=100*sum(bool(z['stem_register_shared'])for z in cases)/12,total_exact_folio_shared_word_instances=sum(len(z['exact_folio_shared_words'])for z in cases),total_stem_folio_shared_instances=sum_k('stem_folio_shared_count'),observed_register_shared_stems=sum_k('stem_register_shared_count'),observed_rare_word_idf_score=round(ob,2),null_rare_word_idf_mean=round(avg,2),null_rare_word_idf_sd=round(sd,2),rare_word_specificity_z_score=round((ob-avg)/sd,2),mean_herbal_qo_active_verb_rate_pct=round(mh,2),mean_pharma_register_qo_active_verb_rate_pct=round(mp,2),pharma_vs_herbal_qo_verb_surge_ratio=round(mp/mh,2))
 assert summary==A['summary'],(summary,A['summary'])
 # Alternative maps have the same two marginal mean rates.
 pooled=[]
 for bags in [[all_words[h]for h in herbs],[gather(*z)for z in fixed],[gather(*z)for z in dict.fromkeys(fixed)]]:
  pooled.append(dict(n=sum(map(len,bags)),qo=sum(w.startswith('qo')for v in bags for w in v),avg_qo_pct=round(sum(prefix(v,'qo')for v in bags)/len(bags),6)))
 print(n,'data fields',len(summary),'totals',summary)
 debug=dict(sampling='12 independent draws with replacement within each of 1000 trials, Python Random(169)',n_herbal=len(ids),not_in_background=sorted(set(herbs)-set(ids)),section_hist=Counter(meta[h]['I']for h in ids),exact_distribution_mean=round(exact_mean,8),exact_distribution_sd=round(exact_sd,8),sample_at_least=sum(x+1e-9>=ob for x in trials),sample_mean=round(avg,8),sample_sd=round(sd,8),observed=round(ob,8))
 tally=lambda x:sum(len(set(s['word']for s in t['hits_by_type'][x]))for t in report.values())
 overview=dict(n_panels=N,n_published_fields=n,n_aggregates=len(summary),register_form_types=sum(len(u['form'])for u in report.values()),where={k:tally(k)for k in ('Lf','Lc','P','L')},distinct_registers=len(set(fixed)),panel_types=Counter(d['image_types']for d in report.values()),rare_types=sum(len(d['rare'])for d in report.values()),rare_pairs=sum(bool(d['rare'])for d in report.values()),distinct_shared_forms=len({w for d in report.values()for w in d['form']}))
 print(overview,debug,pooled)
 save('primary.json',dict(summary=summary,checks=overview,baseline=debug,by_pair=report,mean_rates_herb_reg_unique_reg=pooled,source_annotations=notes))
def special():
 aims=['f32v','f102r2','f47v']
 def listing(f,word):
  return [[n,j+1,role] for n,(role,ws)in rows[f].items() for j,s in enumerate(ws)if s==word]
 w='chckhy';counts={f:len(listing(f,w))for f in rows if w in all_words[f]}
 ranks={}
 for ed,p in [('ZL',Z),('IT',R/'calendar/IT2a-n.txt'),('RF',R/'calendar/RF1b-er.txt')]:
  lines=p.read_text('latin1').splitlines();bag=[]
  for i,f in enumerate(aims):
   for n,s in enumerate(lines,1):
    if not s.startswith('<'+f+'.'):continue
    loc,rest=s[1:].split('>',1)
    tokens=re.sub(r'<[^>]+>',lambda m:'.'if m[0]in ('<->','<~>')else '',rest)
    v=re.findall(r'[^.,\s]+',tokens)
    for j,x in enumerate(v):
     if x==w:bag.append(dict(locus=loc,rank_after_split=j+1,raw_line_index=n))
  ranks[ed]=dict(sha256=sha(p.read_bytes()),hits=bag)
 info=dict(word=w,strict_transcription=ranks,df=DF[w],panels=N,occurrences=sum(counts.values()),panels_count=counts,locations={f:listing(f,w)for f in aims},eligible=DF[w]<=45,other_forms_on_register={x:DF[x]for x in shared(aims[0],gather(*fixed[4]))[0]})
 assert info['df']==len(counts)
 print(info['df'],info['occurrences'],info['other_forms_on_register'])
 save('special.json',info)
if __name__=='__main__':score169();special()
