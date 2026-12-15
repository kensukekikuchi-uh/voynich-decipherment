"""Independent static-data implementation. Never imports or executes code from the downloaded archive."""
from pathlib import Path
import ast, itertools, collections, re, zipfile, json, os, hashlib
sha=lambda b:hashlib.sha256(b).hexdigest()
base=Path(os.environ.get("VM_ROOT",Path(__file__).resolve().parent.parent))
commit='ba3ffea6d517721b389e22af3a67f78db3674e73'
editions={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
          'structure/IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
          'structure/RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
ws='shey ol sheey qokedy lchedy qokaiin dal daiin chedy'.split()
gs="sciede|lo|sciede|accede|la chiede|occhigione|dalla|d'ogni|chiede".split('|')
target='f77v.P.25;H'
def ivtff(fname):
 b=(base/fname).read_bytes()
 assert sha(b)==editions[fname],fname
 lines=[(int(n),typ,s.strip()) for n,typ,s in re.findall(r'^<f77v\.(\d+),([^>]+)>[ \t]*(.+)$',b.decode("latin1"),re.M)]
 rows=[r for r in lines if r[1].endswith('P0')]
 assert [r[0] for r in rows[:25]]==list(range(6,31))
 assert all(i[1].endswith('Lt') for i in lines[:5])
 n,kind,raw=rows[24]
 eq=[i+1 for i,(a,b) in enumerate(zip(raw.split('.'),ws)) if a==b]
 return dict(P0_count=len(rows),ordinal25=n,kind=kind,sequence=raw,total=len(raw.split('.')),equal_slots=eq,
            other_raw_25=next(t for l,q,t in lines if l==25),whole_exact_locations=[l for l,q,t in lines if t=='.'.join(ws)])
def src(text):
 groups={}
 p=None
 for line in text.splitlines():
  line=line.strip()
  if m:=re.fullmatch(r'<(f\d+[rv]\d*)>',line):
   p=m[1];groups.setdefault(p,[]);continue
  if p is None or not(m:=re.fullmatch(r'<([^>]+)>\s+(.+)',line)):continue
  if f:=re.match(r'f\d+[rv]\d*',m[1]):p=f[0]
  dest=groups.setdefault(p,[])
  tokens=[w for raw in re.split(r'[.\s]+',m[2]) if (w:=re.sub(r'[*\-!?%,;]','',raw).lower().strip())]
  if tokens:dest.append((m[1],tokens))
 return groups
def mapdata(code):
 m=[q.value for q in ast.parse(code).body if isinstance(q,ast.Assign) and any(isinstance(t,ast.Name)and t.id=='WORD_MAP' for t in q.targets)]
 assert len(m)==1 and isinstance(m[0],ast.Dict)
 rows=[(ast.literal_eval(k),ast.literal_eval(v)) for k,v in zip(m[0].keys,m[0].values)]
 assert all(isinstance(k,str)and isinstance(v,tuple) and len(v)==3 and all(isinstance(s,str) for s in v)for k,v in rows)
 return rows
def summarize():
 with zipfile.ZipFile('vlegels.zip')as z:
  assert z.comment.decode()==commit
  data={f.filename.split('/',1)[1]:z.read(f) for f in z.infolist()if not f.is_dir()}
 members={k:sha(b) for k,b in data.items()}
 assert data['results/voynich_corpus.json']==data['voynich_corpus.json']
 corpus=json.loads(data['results/voynich_corpus.json'])
 docs=data['HANDOFF.md'].decode()
 assert re.search('^EVA: +(.+)$',docs,re.M)[1].split()==ws
 assert re.search('^ITA: +(.+)$',docs,re.M)[1].split()==' '.join(gs).split()
 mat=re.search(r'Global corpus coverage \| .+? \(([\d,]+) / ([\d,]+) tokens\)',docs)
 stated=[int(t.replace(',','')) for t in mat.groups()]
 eva=data['data/voynich_eva_takahashi.txt'].decode(errors='replace')
 assert re.findall(r'^<f77v\.P\.25;H>\s+(.+)$',eva,re.M)==['.'.join(ws)]
 parsed=src(eva)
 assert [k for k,x in parsed['f77v']if k.startswith('f77v.P.')][:25]==[f'f77v.P.{i};H' for i in range(1,26)]
 rows=mapdata(data['voynich_folio_decode.py'].decode())
 mapping=dict(rows)
 def render(t):
  if t in mapping:return mapping[t][0],mapping[t][2].count('★'),'direct'
  if t.startswith('k') and len(t)>1 and 'qo'+t in mapping and 'o'+t[1:] not in mapping:
   return mapping['qo'+t][0],4,'noqo'
  for p,it in (('k','e'),('p','per'),('op','o per'),('t','tutto')):
   if t.startswith(p)and t[len(p):] in mapping:return it+' '+mapping[t[len(p):]][0],3,'prefix_'+p
  return None,0,'unassigned'
 counts=collections.Counter()
 via=collections.Counter()
 mismatches=[]
 targetslots=[]
 assert list(parsed)==[f['id']for f in corpus['folios']]
 for face in corpus['folios']:
  byhand=parsed[face['id']]
  assert len(byhand)==len(face['lines'])
  for (header,tokens),ref in zip(byhand,face['lines']):
   assert header==ref['header']and tokens==[t['eva']for t in ref['tokens']]
   for i,t in enumerate(ref['tokens']):
    w=t['eva'];counts[w]+=1
    output,conf,rule=render(w);via[rule]+=1
    if (output,conf,output is not None)!=(t['italian'],t['confidence'],t['decoded']):
     mismatches.append({'loc':header,'slot':i+1,'eva':w,'archive':t['italian'],'replication':output})
    if header==target:targetslots.append(dict(i=i+1,EVA=w,Italian=output,confidence=conf,rule=rule,archive=t['italian']))
 assert [t['EVA']for t in targetslots]==ws and [t['Italian']for t in targetslots]==gs
 def preimages(keys):
  choices=[sorted(k for k in keys if render(k)[0]==g)for g in gs]
  alphabet=set()
  for seq in itertools.product(*choices):
   assert [render(x)[0]for x in seq]==gs
   alphabet.add(seq)
  assert tuple(ws)in alphabet
  equal=sum(s[0]==s[2]for s in alphabet)
  return dict(choices=choices,distinct_sequences=len(alphabet),with_identical_sciede_spellings=equal)
 swap=ws.copy();swap[0],swap[2]=ws[2],ws[0]
 assert swap!=ws and [render(k)[0]for k in swap]==gs
 qok=[]
 for w,num,claim in re.findall(r'^\| (qok[a-z]+) \| (\d+)× \| ([^|]+) \|',docs,re.M):
  qok.append(dict(eva=w,printed_count=int(num),observed_count=counts[w],printed_gloss=claim,implemented_gloss=render(w)[0]))
 eye={w:dict(occurrences=counts[w],italian=g,rule=t)for w in sorted(counts)for g,c,t in [render(w)]if g in ('occhigione','occhigion')}
 printed=collections.Counter(t['italian']for f in corpus['folios']for l in f['lines']for t in l['tokens']if t['decoded'])
 panel=json.loads(Path('panel.json').read_text())
 labels=[q['expected']for q in panel]
 assert [q['expected']for q in sorted(panel,key=lambda t:t['loc']) if q['loc'].startswith('30.')]==ws
 intakes=json.loads(Path('blind.json').read_text())
 views=[]
 for incoming in intakes['readings']:
  picks=incoming.split()
  assert len(picks)==len(labels)
  views.append(dict(exact_certain=sum(x==y for x,y in zip(picks,labels)),uncertain=[i+1 for i,w in enumerate(picks)if '?'in w],prefer_same=sum(x.rstrip('?')==y for x,y in zip(picks,labels)),
        target_w1_w3=[next(picks[k]for k,j in enumerate(panel) if j['loc']==loc) for loc in ('30.1','30.3')]))
 return dict(commit=commit,member_SHA256=members,source_count=len(members),
             absent_referenced=[f for f in ('voynich_reverse_match.py','voynich_phoneme_map.py') if f in docs and not any(Path(x).name==f for x in members)],
             map_rows=len(rows),map_unique=len(mapping),duplicate_keys=sorted(k for k,m in collections.Counter(k for k,v in rows).items()if m>1),
             HANDOFF_counts=stated,archive_counts=[corpus['total_decoded'],corpus['total_tokens']],reported_decoded=sum(printed.values()),
             independently_rendered=[sum(counts.values())-via['unassigned'],sum(counts.values())],face_headers=len(parsed),nonempty_faces=sum(bool(t)for t in parsed.values()),rules=via,
             source_slots_verified=sum(counts.values()),gloss_confidence_discrepancy_count=len(mismatches),first_discrepancies=mismatches[:10],
             qok_examples=qok,eye_inventory=eye,eye_direct=sum(x['occurrences'] for x in eye.values()if x['rule']=='direct'),
             eye_all=sum(x['occurrences'] for x in eye.values()),eye_archive=sum(printed[x]for x in ('occhigione','occhigion')),
             target=target,ordered_slots=targetslots,blind=views,
             ivtff_SHA256=editions,ivtff={k:ivtff(k)for k in editions},swapped_same_gloss=' '.join(swap),
             direct_reverse=preimages(mapping),observed_reverse=preimages(counts))
if __name__=='__main__':
 out=summarize()
 Path('native.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print({k:v for k,v in out.items()if k not in ('member_SHA256','ivtff_SHA256','ordered_slots','ivtff')})

