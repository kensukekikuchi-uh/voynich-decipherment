"""Published Ch.4 supplement, supplemental diagnostics, independent inventory of physical crop values."""
from check import *
import csv,io,zipfile
def inventory(h):
 for a,b,end in ((49,112,'The 12 duplicated words'),(113,125,'Group II - Special modifiers')):
    cnt=collections.defaultdict(list);fail=collections.Counter()
    for n in range(a,b+1):
        s=h[n].split(end)[0]
        for raw in re.findall('[\uf021-\uf0ff]+',s):
            code=''.join(chr(ord(x)-61440)for x in raw)
            if set(code)<=set(E):
                cnt[code].append(n)
            else: fail[code]+=1
    yield cnt,dict(fail)
def extra(h,rows,raw):
    g=Grammar(h)
    stock=collections.defaultdict(list)
    for i in 'AB':
        for w,s,cla,num in appendices(h,i):
            stock[w].append([i,num])
    alls={}
    for key,(cnt,f)in zip(['ch4','ch4_plus_subcodes'],inventory(h)):
        old=g.I
        g.I=g.I.union(cnt)
        out={'raw_target_runs':sum(map(len,cnt.values()))+sum(f.values()),'types':len(cnt),
            'out_of_key':f,'new':len(g.I-old),'nI':len(g.I),'named_positions':{
                str(i+1):{'in_study':x['font']in g.I,'in_sections':cnt.get(x['font'],[])}
                for i,x in enumerate(rows)if x['category']=='main'},
            'special_ch4':{word:{'entry':cnt.get(glyphs(word),[]),'in_I':glyphs(word) in g.I,
                               'summary':g.summary(word)}
                      for word in ('ychykchy','ykchoch','ykchochdy','ykchochda','ychokchy','chykchy','chol','chdchy','otar','otal')}}
        for ed,p in raw.items():
            q=score(rows,p,g,g,stock)
            centers=[v for v in q['rows'] if 'word'in v.get('center',{})]
            out[ed]={'center':q['stats']['center'],'no_named':q['stats']['no_already_named'],
             'left':q['stats']['matched_left'],'right':q['stats']['matched_right'],
             'new_assignments':[[v['id'],v['center']['word'],v['EVA'],v['center']['top']] for v in centers if glyphs(v['EVA']) in g.I-old],
             'preferred':[v['id'] for v in centers if v['center']['preferred']],
             'exceptions':[[v['id'],v['center']['word'],v['EVA'],v['center']['word']==v['EVA']] for v in centers if v['center']['in_ch3']],
             'otherwise_prefix':[[v['id'],v['center']['word'],v['EVA'],v['center']['top']]for v in centers if v['center']['prefix']and not v['center']['preferred']]}
        alls[key]=out
    return alls
def gc(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'
    return [x for x in path.read_text().splitlines()if x.startswith(('<f16r.2,','<f16r.11,','<f16r.12,'))]
def ink(path,photo):
    assert hashlib.sha256(photo.read_bytes()).hexdigest()=='1a7e9d3d9e6c647d73899317cf21c2967ded0e30517c5020e7c2093f6d99f265'
    b=zipfile.ZipFile(path).read('glyph-map/letters.tsv')
    assert hashlib.sha256(b).hexdigest()=='a1db678831f4b914f764a9a83b30e5a00a065928ac5bc58449596dcd8dc8fe23'
    t=[r for r in csv.DictReader(io.StringIO(b.decode()),delimiter='\t') if r['word_id'].startswith(('f16r.2.w1','f16r.11.w5','f16r.11.w6','f16r.12.w1'))]
    assert ''.join(x['eva']for x in t)=='cthychykchy'
    gaps=[int(y['x0'])-int(x['x1'])for x,y in zip(t,t[1:])]
    return {'x_gaps_cthychykchy':gaps,'cthy_chy':gaps[3],'chy_kchy':gaps[6]}
if __name__=='__main__':
    h=doc(sys.argv[1]);r=claims(h)
    assert r==json.loads((M/'claims.json').read_text())
    raw={k[:2]:lines(Path(sys.argv[2])/k)for k in FILES}
    o=extra(h,r,raw)
    o.update(gc_literal=gc(Path(sys.argv[2])/'GC2a-n.txt'),physical=ink(Path(sys.argv[3]),Path(sys.argv[4])))
    print(json.dumps(o,indent=1,ensure_ascii=False))

