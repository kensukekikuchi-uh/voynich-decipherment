from match import *
from PIL import ImageDraw
r=json.loads((D/'reverse.json').read_text());o=[]
b=C/'reader'
q=PRI/'f32v.jpg'
assert sha(q.read_bytes())=='e664856322574dcfb8bcf225a9d880ce28ab6d65bf6236e47624ae05c7d3764b'
im=Image.open(q)
# Cut from the beginning of the observed common line to one following group, not just published fragments.
r=(665,393,1600,578)
x=im.crop(r).resize((1262,250),R)
# Keep photographs separate from study results. No marks that could suggest candidate parsing.
d=b/'V02.jpg';x.save(d,quality=94,optimize=True)
print(r,sha(d.read_bytes()))
