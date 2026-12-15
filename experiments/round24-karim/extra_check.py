"""Auxiliary reading and independent string checks, without assigning a new meaning."""
from corpus import *
from letters import form
def located(k,a):
 p=D/k
 if not p.exists()and '--fetch'in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  b=urlopen(Request(a['url'],headers={'User-Agent':'Manuscript evidence audit/1.0'}),timeout=200).read()
  assert sha(b)==a['sha256'],k
  p.write_bytes(b)
 assert sha(p.read_bytes())==a['sha256']
 return p
def compatible(w,s):
 return any(all(a==b or b=='?' for a,b in zip(w,s[i:i+len(w)]))for i in range(len(s)-len(w)+1))
def main():
 lock()
 for key in ('LOCK2','LOCK3'):
  for l in (H/key).read_text().splitlines():
   h,n=l.split();assert sha((H/n).read_bytes())==h,n
 for k,m in (read('extra.json')|read('earlier.json')).items():located(k,m)
 chart=read('cells.json')
 data=read('readers.json');out={}
 for key in ('structure','cipher'):
  calls=data[key];assert len(calls)==len(chart)
  known=[(a,q[6])for a,q in zip(calls,chart)if q[6]!='a/o']
  out[key]={'controls':len(known),'exact':sum(x==y for x,y in known),'targets':{q[1]:a for a,q in zip(calls,chart)if q[6]=='a/o'}}
 if '--check-png'in sys.argv:
  import io
  b=io.BytesIO();form()[0].save(b,format='PNG');assert sha(b.getvalue())==data['sha256']
 st=[l.split('|')for l in (D/'m24labels.idx').read_text('latin1').splitlines()]
 out['external_locator']=[r[:7]+r[8:10]for r in st if r[0]in ('1282','1307','1310')]
 assert [r[6]for r in out['external_locator']]==['dar','ary','dar']
 lex,plans=originals()
 result=read('results.json')
 def pattern(row):return '.'.join(row)
 for f in list(read('sources.json'))[:4]:
  records=load(f,True)
  whole=flatten(records)
  points={n:(t,x)for s,j,l,n,t,x in records if n in ['f99r.28','f99r.35','f99v.5','f69r.7','f102r1.3']}
  lane=['f99r','f102r']
  other={s:flatten(on(records,s))for s in lane}
  test={}
  for s,x in other.items():
   joined=''.join(x)
   test[s]={'qot_forms':dict(Counter(w for w in x if 'qot'in w)),
     'dar_forms':dict(Counter(w for w in x if 'dar'in w)),
     'mix_other_substring':joined.count('qokeedy'),
     'wild1_for_three':{w:compatible(w,joined)for w in [*plans[s][2:],'qokeedy']}}
  # Independent word-sequence control by literal search with fixed left/right delimiter.
  z=result['sets'][f[:-4]+'/split']
  for s,q in plans.items():
   text=flatten(on(records,s));m=Counter(text)
   assert ('.'+pattern(q)+'.' in '.'+pattern(text)+'.')==bool(z['claims'][s]['face_any_line_contig'])
   assert all(m[w]>=q.count(w)for w in q)==z['claims'][s]['face_bag']
   assert ''.join(q)not in ''.join(whole)
  out[f]={
    'Lf_Lc_Lz_and_others':[[n,t,w] for s,j,l,n,t,x in records if t[1]=='L' for w in x if w in ('dar','dor')],
    'label_positions':{n:points[n] for n in ('f99r.35','f99v.5','f69r.7')},
    'label_single_record_token':{n:len(points[n][1])==1 for n in ('f99r.35','f99v.5','f69r.7')},
    'f99r.28_word4':points['f99r.28'][1][3],
    'root_differential':test,
    'single_or_multi_char_substring':{s:bool(re.search('.*?'.join(plans[s]),''.join(flatten(on(records,s)))))for s in plans}}
 words=Counter(w for w in flatten(load('ZL3b-n.txt',True))if re.fullmatch('[a-z]+',w))
 out['in_sample_43_type_ceiling']={'token_count':sum(sorted(words.values())[-43:]),'character_count':sum(sorted(len(w)*n for w,n in words.items())[-43:])}
 assert result['sets']['ZL3b-n/split']['coverage']['frequent43']['tokens']==out['in_sample_43_type_ceiling']['token_count']
 save('evidence.json',out)
 print({k:v for k,v in out.items()if not k.endswith('.txt')})
 for f in list(read('sources.json'))[:4]:
  print(f,out[f]['root_differential'],[k for k,v in out[f]['single_or_multi_char_substring'].items()if v])
if __name__=='__main__':main()

