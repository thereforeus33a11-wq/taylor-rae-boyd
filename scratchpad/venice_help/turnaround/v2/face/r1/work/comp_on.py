import sys, json
from PIL import Image
from comp import build_mask, OX, OY, HEADBOX
out, specf, base, dst_full, dst_head = sys.argv[1:6]
o=Image.open(out).convert('RGB').resize((640,640),Image.LANCZOS)
b=Image.open(base).convert('RGB'); c=b.crop((OX,OY,OX+640,OY+640))
m=build_mask(json.load(open(specf))); bl=Image.composite(o,c,m); b.paste(bl,(OX,OY)); b.save(dst_full); b.crop(HEADBOX).save(dst_head)
