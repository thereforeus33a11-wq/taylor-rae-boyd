from render import *
ths=[0,45,90,135,180,225,270,315]
tiles=[]
for th in ths:
    D=render(th, step=4)
    rgb=shade(D)
    ys,xs=np.where(np.isfinite(D))
    cx=int((xs.min()+xs.max())/2)
    x0=max(0,cx-650); tile=Image.fromarray(rgb[40:2480, x0:x0+1300]).resize((217,407),Image.LANCZOS)
    d=ImageDraw.Draw(tile); d.text((4,2),f'yaw {th}',fill=(0,0,0))
    tiles.append(tile)
S2=Image.new('RGB',(217*8,407),'white')
for i,t in enumerate(tiles): S2.paste(t,(217*i,0))
S2.save(OUT+'overlays/proxy_turntable_8yaw.png'); print(S2.size)
