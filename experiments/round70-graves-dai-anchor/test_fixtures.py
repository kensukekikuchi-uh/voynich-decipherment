from check_dai import score
x=[(1,'P0','daiin.dai.qodairy.sa,daiin<->ad.aiind.!dai?'),(2,'Cc','otdai.daiin')]
for mode in ('strict','comma_split','comma_join'):
    for s in ('all','P0'):
        r,t=score(x,s,mode)
        assert r['strict_exact_dai']==1
        assert r['across_one_space_only']==1
        assert r['daiin_exact']==(2 if s=='all' else 1)+(mode=='comma_split')
        assert not any('!dai?' in z[-1] for z in t)
r=score([(1,'P0','sad<->aiin'),(2,'P0','dai,in')],'P0','strict')[0]
assert r['dai_anywhere']==r['across_one_space_only']==0
print('Six mode/view fixtures: literal dai, embedded dai, comma changes, and no joins across a drawing or line break.')
