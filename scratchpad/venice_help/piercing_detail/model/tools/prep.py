import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
im=Image.open(CANON).convert('RGB')
for g,b in GROUPS.items():
    c=im.crop(b); c=c.resize((c.width*UP,c.height*UP),Image.LANCZOS)
    c.save(f'{W}/in_{g}.png'); print(g,c.size)
