from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
O=S+'/fix16/outline/back/review_r0_anatomy/r1'
def ld(k,v):
    p = f'{S}/fix14/back/{k}_v14.png' if v=='v14' else f'{S}/fix16/outline/back/{k}_v16outline.png'
    return Image.open(p).convert('RGB')
IM={(k,v):ld(k,v) for k in ['bare','clothed'] for v in ['v14','v16']}
items=[
 ('D1 clothed ankle seam R-med','clothed',(905,2270,965,2325),6),
 ('D1 clothed ankle seam R-lat','clothed',(985,2255,1030,2310),6),
 ('D1 clothed ankle seam L-lat','clothed',(628,2270,668,2320),6),
 ('D2 bare R-foot medial lobe teeth','bare',(900,2358,935,2392),9),
 ('D3 bare crotch arch ticks','bare',(795,1212,860,1242),7),
 ('D4 bare R fingers pinhole+skin dash','bare',(1194,1260,1216,1282),12),
 ('D5 clothed R sleeve cuff flattened','clothed',(1050,555,1090,615),6),
 ('D6 clothed L shorts cuff top cut/specks','clothed',(585,1040,630,1075),7),
 ('D7 bare R calf detached pale sliver','bare',(1028,1855,1056,1920),6),
 ('D8 bare/clothed thigh gap capsule (v14 shape)','bare',(760,1190,900,1420),2),
]
rows=[]
for lab,k,box,sc in items:
    a=IM[(k,'v14')].crop(box); b=IM[(k,'v16')].crop(box)
    w,h=a.size; a=a.resize((w*sc,h*sc),Image.NEAREST); b=b.resize((w*sc,h*sc),Image.NEAREST)
    t=Image.new('RGB',(a.size[0]*2+10,a.size[1]+16),'white'); d=ImageDraw.Draw(t)
    t.paste(a,(0,16)); t.paste(b,(a.size[0]+10,16)); d.text((2,2),f'{lab} {box} x{sc}  [v14 | v16]',fill=(200,0,0))
    rows.append(t)
# pack into 2 columns
colw=max(r.size[0] for r in rows)
cols=[[],[]]; hs=[0,0]
for r in rows:
    i=0 if hs[0]<=hs[1] else 1; cols[i].append(r); hs[i]+=r.size[1]+8
W=colw*2+20; H=max(hs)
out=Image.new('RGB',(W,H),(235,235,235))
for i,c in enumerate(cols):
    y=0
    for r in c: out.paste(r,(i*(colw+20),y)); y+=r.size[1]+8
out.save(O+'/summary_defects.png'); print(out.size)
