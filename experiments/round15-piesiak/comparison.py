"""Post-hoc check of the separate deinde comparison document. No reading is generated."""
from pathlib import Path
import sys,json,re
from collections import Counter
from trial import D,words,Y,FILES
notes=(D/'SMOKING_GUN_6_DEINDE_YTEDY_VALIDATION.md').read_text(encoding='utf8')
extracts=re.findall(r'\*\*Visible Text\*\* [^\n]*\n'+ '```'+r'\n(.*?)\n'+ '```',notes,re.S)
assert len(extracts)==2
n={name:len(re.findall(r'\bdeinde\b',text,flags=re.I)) for name,text in zip(['14v','11v'],extracts)}
groups=[];outside=0;by_page={}
for p in FILES:
    block=(D/p).read_text(encoding='utf8').split('=== TEXT (line by line) ===')[1].split('=======')[0]
    s=re.sub(r'\[.*?\]','',block)
    bins=[words(t).count(Y) for t in s.split('★')]
    groups+=bins[1:];outside+=bins[0];by_page[p[8:12]]=bins[1:]
result={'published_extracts_deinde_only':n,'raw_deinde_comparison_claims_848_and_at_least_4':('co najmniej 4' in notes and '848 occurrences' in notes),
       'raw_body_ytedy_per_star_interval':by_page,'raw_before_first_star':outside,'n_stars':len(groups),
       'n_ytedy':sum(groups),'n_groups_0_1_2_3plus':list(Counter(min(3,v) for v in groups)[i] for i in range(4))}
assert result['n_ytedy']==6421
print(json.dumps(result,indent=2,sort_keys=True))
