from pathlib import Path
import hashlib,os,json,random,sys
from PIL import Image,ImageDraw,ImageFont
R=Path(os.environ.get("VM_ROOT",Path(__file__).absolute().parent.parent))
P=Path(os.environ.get("VM_PHOTOS","/tmp/vm-units/raw"))
OUT=Path(os.environ.get("VM_TILES","/tmp/voy_cipher/roncero_tiles"))
M=R/'round3-star-geometry'
X={
 "f103r": [
  270,
  273,
  300,
  321,
  303,
  318,
  345,
  333,
  332,
  357,
  360,
  378,
  375,
  381,
  366,
  384,
  390,
  375,
  354
 ],
 "f104r": [
  267,
  279,
  273,
  282,
  291,
  321,
  309,
  300,
  300,
  326,
  332,
  354,
  354
 ],
 "f104v": [
  384,
  406,
  408,
  408,
  414,
  406,
  439,
  441,
  446,
  467,
  493,
  488,
  484
 ],
 "f105r": [
  354,
  232,
  251,
  278,
  290,
  277,
  294,
  301,
  320,
  314
 ],
 "f105v": [
  310,
  345,
  336,
  322,
  320,
  342,
  348,
  366,
  345,
  342
 ],
 "f107v": [
  468,
  480,
  461,
  462,
  454,
  436,
  457,
  458,
  454,
  439,
  420,
  441,
  405,
  438,
  430
 ],
 "f108v": [
  480,
  482,
  488,
  499,
  507,
  505,
  534,
  547,
  541,
  507,
  535,
  539,
  548,
  541,
  545,
  548
 ],
 "f112v": [
  810,
  774,
  720,
  689,
  633,
  647,
  578,
  572,
  578,
  532,
  532,
  505,
  503
 ],
 "f113r": [
  159,
  150,
  145,
  142,
  156,
  159,
  160,
  181,
  174,
  174,
  179,
  182,
  179,
  159,
  192,
  195
 ],
 "f113v": [
  322,
  334,
  337,
  342,
  351,
  356,
  368,
  387,
  400,
  394,
  394,
  399,
  402,
  416,
  419
 ],
 "f114r": [
  171,
  129,
  151,
  159,
  165,
  166,
  169,
  165,
  157,
  159,
  157,
  144,
  144
 ],
 "f114v": [
  441,
  447,
  452,
  465,
  457,
  461,
  493,
  483,
  461,
  505,
  498,
  498
 ],
 "f115r": [
  189,
  186,
  165,
  183,
  205,
  213,
  178,
  180,
  186,
  151,
  153,
  145,
  154
 ],
 "f115v": [
  351,
  360,
  390,
  390,
  392,
  403,
  405,
  431,
  441,
  444,
  466,
  462,
  474
 ]
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def store(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=1)+'\n',encoding='utf8')
def centers():
    Y=json.loads((M/'margins.json').read_text())
    heads=json.loads((M/'lines.json').read_text())["lines"]
    assert [f for f,z in Y.items()if len(z)==sum(t[4]for t in heads[f])or f in ('f103r','f108v')]==list(X)
    entries=[]
    for f,xx in X.items():
        assert len(xx)==len(Y[f])
        with Image.open(P/(f+'.jpg')) as img:
            for i,(x0,y0)in enumerate(zip(xx,Y[f]),1):
                y=round((y0-28)*img.height/1260)
                entries.append((f,i,x0,y))
    assert len(entries)==191
    rng=random.Random(4901)
    entries.extend(rng.sample(entries,9))
    rng.shuffle(entries)
    return entries
def sheets():
    OUT.mkdir(exist_ok=True,parents=True)
    labels=centers(); pics={}
    for f in X:
        im=Image.open(P/(f+'.jpg'))
        for nm,j,x,y in labels:
            if f!=nm:continue
            pics[(f,j)]=im.crop((x-50,y-50,x+50,y+50)).resize((150,150), Image.Resampling.LANCZOS)
        im.close()
    hashes={}
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
    for h in range(8):
        sheet=Image.new('RGB',(800,890),'#e7e9eb');draw=ImageDraw.Draw(sheet)
        for j in range(25):
            a=h*25+j
            f,i,x,y=labels[a]
            xo=(j%5)*160;yo=(j//5)*178
            draw.text((xo+5,yo+1),f'{a+1:03}',fill='black',font=font)
            sheet.paste(pics[(f,i)],(xo+5,yo+22))
        target=OUT/f'L{h+1}.png';sheet.save(target)
        hashes[target.name]=sha(target)
    print(hashes)
    store('tiles.json',dict(cases=labels,sheets=hashes))
if __name__=='__main__':sheets()
