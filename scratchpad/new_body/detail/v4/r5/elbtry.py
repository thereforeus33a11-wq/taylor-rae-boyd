import sys, json; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
import build5 as b5
from build5 import np, tolab
from PIL import Image, ImageOps, ImageDraw
B=np.array(Image.open('stage/nofix6/T8_E1.png').convert('RGB')).astype(np.float32)
T7=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/T7_E1.png').convert('RGB')).astype(np.float32)
a7=tolab(T7)[...,1]; L7=tolab(T7)[...,0]
tiles=[]
for spec in json.loads(sys.argv[1]):
    b5.ELB[1]=tuple(spec)
    O=b5.fix6_new(B); lo=tolab(O)
    x,y=spec[0],spec[1]; s=np.s_[y-10:y+11,x-10:x+11]; sl=np.s_[918:939,556:577]
    g=(lo[...,1]-a7)>3
    print(spec,'R lift a*',round(float((lo[...,1]-a7)[s].mean()),2),'dL',round(float((lo[...,0]-L7)[s].mean()),2),'| L lift',round(float((lo[...,1]-a7)[sl].mean()),2),'dL',round(float((lo[...,0]-L7)[sl].mean()),2),'| area L',int(g[860:1000,480:660].sum()),'R',int(g[860:1000,1280:1440].sum()))
    im=Image.fromarray(np.clip(np.round(O),0,255).astype(np.uint8))
    l=ImageOps.mirror(im.crop((480,860,660,1010))); r=im.crop((1260,860,1440,1010))
    t=Image.new('RGB',(366,150),'white'); t.paste(l,(0,0)); t.paste(r,(186,0)); tiles.append(t)
S=Image.new('RGB',(len(tiles)*372,300),'white')
for i,t in enumerate(tiles): S.paste(t.resize((732,300)) if False else t.resize((366*1,150*1)),(i*372,0)); 
S2=S.resize((S.width*2,S.height*2),Image.LANCZOS); S2.save('crops/elbtry_2x.png')
