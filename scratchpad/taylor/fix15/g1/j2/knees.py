from PIL import Image, ImageDraw
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
# show h 640..820 (front after foot fix: h=2371-y)
hlo,hhi=630,830; sc=3
views=[('front (h=2371-y)',2371,(560,1000)),('back',2406,(560,1100)),('herleft',2380,(560,1000))]
tiles=[]
for v,sole,(x0,x1) in views:
    vv=v.split()[0]
    im=Image.open(I+vv+'/bare_v14clean.png').convert('RGB').crop((x0,sole-hhi,x1,sole-hlo))
    im=im.resize((im.width*sc//2,im.height*sc//2),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for h in range(hlo,hhi+1,10):
        y=(hhi-h)*sc/2
        d.line([(0,y),(25 if h%50 else 60,y)],fill=(255,0,255),width=1)
        if h%50==0: d.text((62,y-6),str(h),fill=(255,0,255))
    d.line([(0,(hhi-720)*sc/2),(im.width,(hhi-720)*sc/2)],fill=(0,0,0),width=1)
    d.text((70,4),v,fill=(0,0,0)); tiles.append(im)
W=sum(t.width for t in tiles); o=Image.new('RGB',(W,tiles[0].height),'white'); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width
o.save('knees_h.png'); print(o.size)
