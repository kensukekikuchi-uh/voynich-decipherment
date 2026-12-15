#!/usr/bin/env python3
"""Verify the two original blind stimuli from the declassified figure, in memory."""
from io import BytesIO
from pathlib import Path
from PIL import Image
import hashlib,subprocess,sys
pdf=Path(sys.argv[1])
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='5703a9def6104e8a1ff2c251387702367cf321dae9ac0931b629112e611ada12'
a=Image.open(BytesIO(subprocess.check_output(('pdftoppm','-scale-to','1700','-f','106','-l','106','-png','-singlefile',str(pdf)))))
assert a.size==(1335,1700)
im=Image.new('L',(980,261),255)
for i,box in enumerate([(100,981,1080,1068),(100,1101,1080,1176),(100,1257,1080,1310)]):im.paste(a.convert('L').crop(box),(0,i*94))
for im,h in [(im.resize((1666,444)),'b942a73743fa8f277127a78ee4524705e7ed56dcf198d7e464c2469449f0f2b1'),(a.crop((120,197,935,368)).resize((1630,342)),'76b0643d51c2257ede3a1f3ef77af418baa20b2af6a4846cb2abd59ed99a6294')]:
    f=BytesIO()
    im.save(f,format='PNG')
    assert hashlib.sha256(f.getvalue()).hexdigest()==h
    print(h)

