"""A single exploratory 111r strip for audit of a geometric candidate. No image is distributed."""
import os
from pathlib import Path
from PIL import Image
root=Path(os.environ.get('STAR_CACHE','/tmp/voy_stars'))
im=Image.open(root/'f111r.jpg')
assert im.size[1]==1600
im.crop((0,768,im.size[0],937)).save(root/'check111r.png')

im=Image.open(root/'f111v.jpg')
im.crop((0,1118,im.size[0],1310)).save(root/'check111v.png')
