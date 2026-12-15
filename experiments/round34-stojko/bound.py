"""Liberal projected alternatives at metadata-coded single signs, not a fitted grammar."""
from check import *
def run():
    src=(R/sources[0]).read_text(encoding='latin1')
    wanted,_=texts()
    out={}
    for page,prop in wanted.items():
        # Chunks in curly groups remain in the same place; allow each @nnn; to add at most one projected sign instead of 0
        lines=[t for t in src.splitlines() if re.match(r'^<'+page+r'\.\d+,.P0>',t)]
        forms=[]
        for line in lines:
            t=re.sub(r'<[^>]*>','',line)
            words={''}
            for chunk in re.split(r'(@\d+;|\[[^\]]+\])',t):
                if chunk.startswith('@'):opts=['','o','l','d']
                else:opts=[''.join(ch for ch in v if ch in 'old')for v in chunk.strip('[]').split(':')]
                words={s+x for s in words for x in opts}
            forms.append(sorted(words))
        path=''.join(prop)
        vals=[(ref(path,''.join(v)),sum(ref(x,y)for x,y in itertools.zip_longest(prop,v,fillvalue=''))) for v in itertools.product(*forms)]
        out[page]={'allow_0_or_1_per_at_and_bracket_readings':len(vals),'global_min':min(x for x,y in vals),'line_sum_min':min(y for x,y in vals)}
    return out
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
