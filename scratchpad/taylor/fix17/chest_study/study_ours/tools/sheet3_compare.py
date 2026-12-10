import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
TW,TH,NYT,D=400,240,90,1.5   # tile in HH333 px, nipple row in tile, display scale
CF=json.load(open('work/computed_front.json'))['front']; CS=json.load(open('work/computed_side.json'))
def fr(k):
    r=CF[k]; mx,my=r['undercurve_medial_end']
    lm=dict(N=[(709,579),(891,579)], fold=[(r['deepest_x'],r['undercurve_lowest_y']),(1600-r['deepest_x'],r['undercurve_lowest_y'])], med=[(mx,my),(1600-mx,my)])
    if 'hem_top_at_nipple_y' in r: lm.update(ht=r['hem_top_at_nipple_y'],hb=r['hem_bot_at_nipple_y'],htx=709,medgap=r['medial_end_to_hem_bottom_gap'])
    return lm
panels=[
 dict(name='ORIGINAL 58a6821a (sitting)',img=U+'58a6821a-image.png',HH=335,cx=696,ny=505,note='3/4 ~10-20 deg yaw, reclined, seen from below',
      lm=dict(N=[(781,505),(613,528)],ht=515,hb=527,htx=781,fold=[(775,582)],med=[(711,543),(681,551)],lat=[(843,538)])),
 dict(name='ORIGINAL 6df88b20 main (on the bike)',img=U+'6df88b20-image.png',HH=275,cx=588,ny=498.5,note='3/4 ~10-20 deg yaw, arm lifts near breast',
      lm=dict(N=[(650.5,498.5),(514,521)],ht=514,hb=523.5,htx=650.5,fold=[(644,550)],med=[(609,541),(566,543)],lat=[(675,543)])),
 dict(name='ORIGINAL 6df88b20 top strip (close-up)',img=U+'6df88b20-image.png',HH=380,cx=742,ny=39,note='near frontal; HH estimated (350-400); strip only',strip=(0,0,1099,128),
      lm=dict(N=[(849,39),(630,33)],ht=56,hb=70,htx=849,fold=[(844,102)],med=[(770,71),(706,66)])),
 dict(name='ORIGINAL 0d02bfb4 = 9a2d88df panel (standing)',img=U+'0d02bfb4-image.jpg',HH=404,cx=1868-1374,ny=752,note='~18 deg turn; rotated 25 deg (R25 frame)',rot=(25,(506,800)),
      lm=dict(N=[(1975-1374,752),(1717-1374,765)],ht=780,hb=795,htx=1975-1374,fold=[(1995-1374,847),(1735-1374,851)],med=[(1900-1374,805),(1835-1374,805)],lat=[(2052-1374,810)])),
 dict(name='ORIGINAL 7570699c (frontal bust)',img=U+'7570699c-image.png',HH=410,cx=740,ny=706,note='bust frontal (0+-4 deg); left nipple under hair (inferred)',
      lm=dict(N=[(849.4,706),(630,699)],ht=724,hb=737,htx=849.4,fold=[(844,769),(638,756)],med=[(775,737),(703,730)],lat=[(900,751)])),
 dict(name='OURS front v14 CLOTHED',img=P+'fix14/front/clothed_v14.png',HH=331,cx=800,ny=579,note='straight front',lm=fr('v14_clothed')),
 dict(name='OURS front v16 CLOTHED (rejected)',img=P+'fix16/chest/clothed_v16chest_shade0.png',HH=331,cx=800,ny=579,note='straight front',lm=fr('v16_clothed')),
 dict(name='OURS herleft v14 CLOTHED',img=P+'fix14/herleft/clothed_v14.png',HH=334,cx=760,ny=576,note='profile, faces left',lm=dict(N=[(667,576)],ht=596,hb=611,htx=667,fold=[(677,645)])),
 dict(name='OURS front v14 BARE',img=P+'fix14/front/bare_v14.png',HH=331,cx=800,ny=579,note='straight front',lm=fr('v14_bare')),
 dict(name='OURS front v16 BARE (rejected)',img=P+'fix16/chest/bare_v16chest.png',HH=331,cx=800,ny=579,note='straight front',lm=fr('v16_bare')),
 dict(name='OURS herleft v14 BARE',img=P+'fix14/herleft/bare_v14.png',HH=334,cx=760,ny=576,note='profile, faces left',lm=dict(N=[(667,576)],fold=[(677,645)])),
]
cols=3; tw,th=int(TW*D),int(TH*D)
rows=(len(panels)+1+cols-1)//cols
sheet=Image.new('RGB',(cols*(tw+14)+14,110+rows*(th+64)),'white'); sd=ImageDraw.Draw(sheet)
text(sd,(14,8),'SAME SCALE: originals vs ours, every tile scaled to 1 HH = 333 px (shown at 1.5x) and aligned on the nipple row (white line)',sz=19,bold=True)
text(sd,(14,36),'thin dotted lines in every tile = OUR v14 front levels: hem top N+20 (red), hem bottom N+34 (red), fold N+66 (cyan).  Ticks = that tile\'s own landmarks: white dot nipple, red tick hem top/bottom at the nipple column, cyan dot lowest under-curve, yellow dot medial end of the under-curve.',sz=13)
text(sd,(14,56),'Originals are NOT square-on (yaw, roll, recline; see each caption). Horizontal positions are centred on each bust\'s own midline; the gap and lune widths are only comparable for the frontal tiles (strip, 7570699c) and ours.',sz=13)
for i,p in enumerate(panels):
    im=Image.open(p['img']).convert('RGB')
    if 'rot' in p: im=im.rotate(p['rot'][0],center=p['rot'][1],resample=Image.BICUBIC,fillcolor=(255,255,255))
    if 'strip' in p:
        bg=Image.new('RGB',im.size,(255,255,255)); bg.paste(im.crop(p['strip']),p['strip'][:2]); im=bg
    s=333.0/p['HH']; cx,ny=p['cx'],p['ny']
    box=(cx-TW/2/s, ny-NYT/s, cx+TW/2/s, ny+(TH-NYT)/s)
    pad=Image.new('RGB',(im.width+2000,im.height+2000),(255,255,255)); pad.paste(im,(1000,1000))
    bb=tuple(int(round(v))+1000 for v in box)
    tile=pad.crop(bb).resize((tw,th),Image.LANCZOS)
    d=ImageDraw.Draw(tile)
    def T(x,y): return ((x-box[0])*s*D,(y-box[1])*s*D)
    yN=NYT*D
    d.line([(0,yN),(tw,yN)],fill=(255,255,255),width=1)
    for off,col in [(20,(230,0,0)),(34,(230,0,0)),(66,(0,200,230))]:
        dashed(d,(0,(NYT+off)*D),(tw,(NYT+off)*D),col,width=1,dash=3,gap=4)
    lm=p['lm']
    for xy in lm.get('N',[]): dot(d,T(*xy),4,(255,255,255))
    if 'ht' in lm:
        x,_=T(lm['htx'],0)
        for key in ('ht','hb'):
            _,y=T(0,lm[key]); d.line([(x-14,y),(x+14,y)],fill=(255,0,0),width=3)
    for xy in lm.get('fold',[]): dot(d,T(*xy),4,(0,220,255))
    for xy in lm.get('med',[]): dot(d,T(*xy),4,(255,230,0))
    for xy in lm.get('lat',[]): dot(d,T(*xy),3,(120,255,120))
    ox=14+(i%cols)*(tw+14); oy=80+(i//cols)*(th+64)
    text(sd,(ox,oy),p['name'],sz=15,bold=True,fill=(150,0,0) if p['name'].startswith('ORIG') else (0,60,150))
    sheet.paste(tile,(ox,oy+20))
    # caption with key numbers
    cap=p['note']+f"; HH {p['HH']} px, scale x{s:.3f}"
    if 'ht' in lm:
        n=lm['N'][0][1]; f=lm['fold'][0][1]
        cap2=f"N->hem top {(lm['ht']-n)*s:.0f}, N->fold {(f-n)*s:.0f}, exposed {(f-lm['hb'])*s:.0f} @333"
        if 'med' in lm:
            g=abs(lm['med'][0][0]-lm['med'][1][0])*s; mg=lm.get('medgap',0)*s
            cap2+=f"; med. ends {g:.0f} apart" + (f", {mg:.0f} px under the hem" if 'OURS' in p['name'] else ", at the hem")
        text(sd,(ox,oy+22+th+2),cap,sz=12); text(sd,(ox,oy+22+th+18),cap2,sz=12)
    else:
        text(sd,(ox,oy+22+th+2),cap,sz=12)
# legend slot
i=len(panels); ox=14+(i%cols)*(tw+14); oy=80+(i//cols)*(th+64)
lines=['How to read:','- white line: nipple row (aligned)','- dotted: our v14 front hem top/bottom and fold',
 '- red ticks: that panel\'s own hem top/bottom','- cyan: lowest point of the under-curve','- yellow: medial end of the under-curve',
 '  originals: it climbs to the hem; ours: it stops','  14 px (v14) / 21 px (v16) below the hem','Scale note: ours x1.006 (HH 331); strip HH estimated']
for j,l in enumerate(lines): text(sd,(ox,oy+20+j*20),l,sz=14,bold=(j==0))
sheet.save('sheet3_compare_originals_vs_ours_HH333.png'); print(sheet.size)
