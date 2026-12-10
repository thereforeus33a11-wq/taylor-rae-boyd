import sys, glob, os
from PIL import Image, ImageDraw
base='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge3/left_likeness/'
sec=sys.argv[1]; cols=int(sys.argv[2]); cw=int(sys.argv[3])
names=['flux-3-image-edit__0','flux-3-image-edit__1','krea-3-edit__0','nano-banana-2-1-edit__0','nano-banana-2-1-edit__1','nano-banana-2-1-edit__2','nano-banana-pro-edit__0','nano-banana-pro-edit__1','nano-banana-pro-edit__2','qwen-image-2-1-pro-edit__0','qwen-image-2-1-pro-edit__1','wan-2-7-pro-edit__0']
ims=[]
for n in names:
    im=Image.open(base+f'{n}_{sec}.png')
    r=cw/im.width
    ims.append(im.resize((cw,int(im.height*r)),Image.LANCZOS))
ch=max(i.height for i in ims)+30
rows=(len(ims)+cols-1)//cols
G=Image.new('RGB',(cols*cw,rows*ch),'white')
d=ImageDraw.Draw(G)
for k,(n,i) in enumerate(zip(names,ims)):
    x=(k%cols)*cw; y=(k//cols)*ch
    G.paste(i,(x,y+30)); d.text((x+5,y+5),f'{k}:{n}',fill='black')
G.save(base+f'grid_{sec}.png'); print(G.size)
