import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
O=S+'/fix16/outline/back/review_r0_hunt/fresh'
L={}
def ld(k,v):
    key=(k,v)
    if key not in L:
        p=f'{S}/fix14/back/{k}_v14.png' if v=='v14' else f'{S}/fix16/outline/back/{k}_v16outline.png'
        L[key]=Image.open(p).convert('RGB')
    return L[key]
# id, image, defect box, zoom
D=[
('B1','bare',(803,1226,855,1240),5),('B2','bare',(816,1200,848,1232),5),('B3','bare',(794,1250,864,1332),3),
('B4','bare',(826,1145,838,1202),5),('B5a','bare',(1072,1266,1080,1313),5),('B5b','bare',(1012,1715,1021,1743),5),
('B5c','bare',(1040,1868,1046,1914),5),('B5d','bare',(611,1886,617,1916),5),('B5e','bare',(1023,2374,1027,2378),8),
('B6','bare',(918,124,968,282),3),('B7','bare',(702,186,718,212),6),('B8','bare',(703,428,719,442),6),
('B9','bare',(962,432,1006,446),6),('B10','bare',(1025,802,1050,814),6),('B11','bare',(1200,1266,1212,1275),8),
('B12a','bare',(645,2292,662,2320),5),('B12b','bare',(715,2288,729,2318),5),('B12c','bare',(926,2295,942,2320),5),('B12d','bare',(998,2292,1008,2314),5),
('B13','bare',(723,2311,728,2316),8),('B14','bare',(916,2372,923,2380),8),('B15','bare',(1163,1088,1180,1152),4),
('B16','bare',(762,1492,772,1548),5),('B17','bare',(844,1288,872,1442),3),
('L4','bare',(989,940,998,950),6),('L5','bare',(1026,2343,1050,2387),4),('L6','bare',(449,1212,457,1229),6),
('C1a','clothed',(476,998,487,1012),5),('C1b','clothed',(523,1004,534,1017),5),('C1c','clothed',(1132,1008,1143,1021),5),('C1d','clothed',(1177,998,1187,1011),5),
('C2','clothed',(1148,1060,1159,1076),6),('C3','clothed',(1062,560,1080,598),5),('C4','clothed',(601,548,610,566),6),
('C5','clothed',(589,664,604,676),6),('C6','clothed',(840,946,854,957),8),('C7','clothed',(597,1050,616,1061),6),
('C8a','clothed',(626,958,650,1010),4),('C8b','clothed',(1020,998,1032,1010),6),('C9','clothed',(610,1010,632,1058),4),
('C10a','clothed',(639,2288,658,2308),5),('C10b','clothed',(716,2286,730,2302),5),('C10c','clothed',(922,2292,942,2312),5),('C10d','clothed',(997,2272,1008,2302),5),
('C12','clothed',(800,1226,858,1240),5),
]
def crop(k,v,box,z,pad):
    x0,y0,x1,y1=box; X0,Y0,X1,Y1=x0-pad,y0-pad,x1+pad,y1+pad
    im=ld(k,v).crop((X0,Y0,X1,Y1)).resize(((X1-X0)*z,(Y1-Y0)*z),Image.NEAREST)
    d=ImageDraw.Draw(im)
    if v=='v16': d.rectangle([pad*z-2,pad*z-2,(x1-X0)*z+1,(y1-Y0)*z+1],outline=(255,0,0),width=2)
    return im
tiles=[]
for id_,k,box,z in D:
    pad=max(8,int(0.6*max(box[2]-box[0],box[3]-box[1])))
    a=crop(k,'v14',box,z,pad); b=crop(k,'v16',box,z,pad)
    W=a.width+b.width+6; H=a.height+18
    t=Image.new('RGB',(W,H),(255,255,255)); t.paste(a,(0,18)); t.paste(b,(a.width+6,18))
    ImageDraw.Draw(t).text((2,3),f'{id_} {k} box {box} z{z}  [left v14 | right v16]',fill=(0,0,0))
    tiles.append(t)
# pack into pages of max width 1500
pages=[];cur=[];curw=0;rows=[];row=[];roww=0
MAXW=1500
for t in tiles:
    if roww+t.width>MAXW and row: rows.append(row); row=[]; roww=0
    row.append(t); roww+=t.width+8
rows.append(row)
page=[];ph=0;n=0
def flush(page):
    global n
    W=MAXW; H=sum(max(t.height for t in r)+8 for r in page)
    im=Image.new('RGB',(W,H),(235,235,235)); y=0
    for r in page:
        x=0
        for t in r: im.paste(t,(x,y)); x+=t.width+8
        y+=max(t.height for t in r)+8
    im.save(f'{O}/defects_sheet_{n}.png'); print(f'{O}/defects_sheet_{n}.png',im.size); n+=1
for r in rows:
    h=max(t.height for t in r)+8
    if ph+h>1500 and page: flush(page); page=[]; ph=0
    page.append(r); ph+=h
if page: flush(page)
