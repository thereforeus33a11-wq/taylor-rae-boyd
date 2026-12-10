import json,hashlib,os,struct,itertools
import numpy as np
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
k=json.load(open(f'{R}/judge_G3_key.json'))
def chunks(b):
    assert b[:8]==b'\x89PNG\r\n\x1a\n'; i=8; out=[]
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0]; out.append(b[i+4:i+8].decode()); i+=12+n
    return out
ok=True
for cn,c in k['crops'].items():
    d=f'{R}/judge_G3/{cn}'; files=sorted(f for f in os.listdir(d) if f.startswith('option_'))
    assert len(files)==len(c['options']); arrs={}; hs=set()
    for f in files:
        b=open(f'{d}/{f}','rb').read(); o=f[:-4]
        ch=set(chunks(b)); im=Image.open(f'{d}/{f}')
        good= ch<= {'IHDR','IDAT','IEND'} and im.mode=='RGB' and list(im.size)==c['size_2x'] and hashlib.sha256(b).hexdigest()==c['options'][o]['sha256']
        ok&=good; hs.add(hashlib.sha256(b).hexdigest()); arrs[o]=np.asarray(im)
    same=[(a,b) for a,b in itertools.combinations(sorted(arrs),2) if np.array_equal(arrs[a],arrs[b])]
    print(cn,c['crop'],len(files),'options',c['size_2x'],'distinct_files',len(hs)==len(files),'pixel_identical:',same or 'none')
    ok&=len(hs)==len(files)
print('ALL_OK',ok)
print(os.listdir(f'{R}/judge_G3'))
