"""Post-main diagnostics, not new proposed meanings. Keep the published ZL rarity filter fixed."""
from registers import *
from assignment import perm_count,study
def parse_sheet(path):
 data=defaultdict(dict)
 for s in path.read_text('utf8').splitlines():
  m=re.match(r'<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s+(.+)',s)
  if not m:continue
  f,num,role,raw=m.groups()
  raw=re.sub(r'<!.*?>','',raw).replace('<%>','').replace('<$>','').replace('<->','.')
  data[f][int(num)]=(role,raw)
 return data
def tokens(raw,split):
 if not split:raw=raw.replace(',','')
 return tuple(filter(bool,map(clean,re.split(r'[.,\s]+',raw))))
def probes():
 results={}
 for file in (Z,R/'calendar/IT2a-n.txt',R/'calendar/RF1b-er.txt'):
  z=parse_sheet(file)
  ans={}
  for f,i in [('f96v',2),('f99r',48),('f100v',1),('f100r',3),('f102r2',1)]:
   a=z[f].get(i)
   if a:
    if (f,i)==('f99r',48):ans[f+'.'+str(i)]={'role':a[0],'central':'.'.join(a[1].split('.')[1:5])}
    elif (f,i)==('f96v',2):ans[f+'.'+str(i)]={'role':a[0],'tail':a[1].split('<->')[-1]}
    else:ans[f+'.'+str(i)]={'role':a[0],'form':a[1]}
   else:ans[f+'.'+str(i)]=None
  for sp in [True,False]:
   label='comma_split' if sp else 'comma_join'
   def corpus(f,ns=None):
    return [w for i,(role,b)in z[f].items()if ns is None or i in ns for w in tokens(b,sp)]
   q=set(corpus('f96v')); sub={}
   assert set(range(41,53))<=set(z['f99r'])
   for tag,sel in [('169',range(41,51)),('prior',range(41,45)),('fourth',range(45,53))]:
    words=sorted(q&set(corpus('f99r',sel)))
    sub[tag]={'shared':words,'rare_in_169_ZL':[x for x in words if 0<DF[x]<=45],'unknown_in_ZL':[x for x in words if x not in DF]}
   ans[label]=sub
   if file==Z and sp:
    assert q==set(all_words['f96v'])
    assert sub['169']['shared']==diagnostic(*twins[-1])['form']
    assert sub['fourth']['shared']==diagnostic('f96v',*groups['f99r.Reg4'])['form']
  results[file.name]=ans
 return results
def controls():
 w='chckhy'
 obs=Counter()
 for f in rows:
  for k,v in rows[f].values():obs[k]+=v.count(w)
 obs=+obs
 allhits=[(f,n,i)for f in rows for n,(k,v)in rows[f].items() for i,u in enumerate(v,1) if u==w]
 other=[(x,p,n,i)for x,(p,t)in groups.items()for f,n,i in allhits if p==f and n in t]
 counts={h:sum(x==w for x in all_words[h])for h in herbs}
 z=parse_sheet(Z);split=[(f,n)for f in z for n,(k,b)in z[f].items()for x in re.split(r'[.,\s]+',b)if x==w]
 hard=[(f,n)for f in z for n,(k,b)in z[f].items()for x in re.split(r'[.\s]+',b)if x==w]
 return dict(normalized_by_type=obs,n_total=sum(obs.values()),hits_on_115_rows=other,nominated_left=counts,unclean_split=dict(count=len(split),panels=len({f for f,n in split})),unclean_unsplit=dict(count=len(hard),panels=len({f for f,n in hard})))
def area():
 related=aligned();index=[i for i in range(12)if i!=6]
 right=[groups[related[i]['name']]if i!=6 else fixed[i]for i in range(12)]
 assert [right.index(u)for u in right]==alias
 ans={}
 for k,slots in [('original',fixed),('matched_115',right)]:
  m=matrix(slots)
  labels={}
  for role in ('Lf','Lc'):
   eligible=[bool(gather(*slots[i],role))for i in index]
   cross=[[len(shared(herbs[i],gather(*slots[j],role))[0])for j in index]for i in index]
   labels[role]=dict(n_eligible=sum(eligible),n_slots=len(eligible),positive_on_diagonal=sum(bool(r[j])for j,r in enumerate(cross)),positive_among_121=sum(bool(v)for row in cross for v in row),assignments_with_zero_label_hits=perm_count([[not v for v in row]for row in cross])['count'],comparison=cross)
  ans[k]=dict(slots=[[i+1,herbs[i],*slots[i]]for i in index],labels=labels,num_positive_exact=sum(bool(m[i][j][0])for i in index for j in index),num_positive_stems=sum(bool(m[i][j][1])for i in index for j in index))
  if k=='matched_115':
   ans[k]['sensitivity']=[study(m,alias,classH,index,restrict)for restrict in (False,True)]
 return ans
if __name__=='__main__':
 data={'local':probes(),'special':controls(),'aligned':area()}
 for k,v in data['local'].items():print(k,v['f99r.48'],v['comma_split']['fourth'],v['comma_join']['fourth'])
 print(data['special'])
 for k,z in data['aligned'].items():
  print(k,[(r,{key:value for key,value in b.items()if key!='comparison'})for r,b in z['labels'].items()],z['num_positive_exact'],z['num_positive_stems'])
  for t in z.get('sensitivity',[]):print(t['rare'])
 save('sensitivity.json',data)
