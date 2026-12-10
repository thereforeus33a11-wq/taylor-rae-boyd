from PIL import Image
im=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png').convert('RGB')
W,H=im.size
px=im.load()
def isskin(c):
    r,g,b=c
    return r>190 and g>140 and b>130 and r>b+15
def isdark(c):
    r,g,b=c
    lum=0.3*r+0.59*g+0.11*b
    return lum<120 and r>g and r>=b-5 and r>40
mask=set()
for y in range(250,1800):
    for x in range(150,1500):
        if isdark(px[x,y]): mask.add((x,y))
seen=set();found=[]
for p in list(mask):
    if p in seen: continue
    q=[p];seen.add(p);comp=[]
    while q:
        c=q.pop();comp.append(c)
        if len(comp)>80: break
        for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            n=(c[0]+d[0],c[1]+d[1])
            if n in mask and n not in seen: seen.add(n);q.append(n)
    if q: 
        # drain
        while q:
            c=q.pop()
            for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
                n=(c[0]+d[0],c[1]+d[1])
                if n in mask and n not in seen: seen.add(n);q.append(n)
        continue
    if not (3<=len(comp)<=80): continue
    xs=[c[0] for c in comp]; ys=[c[1] for c in comp]
    cx,cy=sum(xs)//len(xs),sum(ys)//len(ys)
    w=max(xs)-min(xs)+1; h=max(ys)-min(ys)+1
    if w>14 or h>14: continue
    # ring check: pixels at radius 7 all skin
    ring=[(cx+dx,cy+dy) for dx in range(-8,9) for dy in range(-8,9) if max(abs(dx),abs(dy))==8]
    sk=sum(1 for (x,y) in ring if 0<=x<W and 0<=y<H and isskin(px[x,y]))
    if sk/len(ring)>0.8:
        found.append((cx,cy,len(comp),'%02X%02X%02X'%px[cx,cy]))
for f in sorted(found,key=lambda t:t[1]): print(f)
