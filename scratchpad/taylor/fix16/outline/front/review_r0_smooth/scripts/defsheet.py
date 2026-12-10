from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/fix16/outline/front/review_r0_smooth/'
IM={'b14':S+'/fix14/front/bare_v14.png','b16':S+'/fix16/outline/front/bare_v16outline.png',
    'c14':S+'/fix14/front/clothed_v14.png','c16':S+'/fix16/outline/front/clothed_v16outline.png'}
I={k:Image.open(v).convert('RGB') for k,v in IM.items()}
D=[
('N1','b',(1028,476,1054,536),'new: shoulder band sliver clips freckle; line step at 532'),
('N2','c',(950,870,968,888),'new: hair-wedge tip cut, fill leaks (bare same)'),
('N3','c',(632,870,650,888),'new: hair-wedge tip cut, fill leaks (bare same)'),
('N4','c',(552,1150,568,1172),'new: ink seam under left cuff y1161'),
('N5','c',(1036,1128,1054,1150),'new: ink seam under right cuff y1140'),
('N6','c',(1031,1160,1042,1192),'new: light pink specks beside band'),
('N7a','b',(608,2366,690,2406),'new: toe separators ghost/swell/blob'),
('N7b','b',(912,2360,1000,2402),'new: toe separators hooks/ghost/blob'),
('N8a','b',(544,641,557,657),'new: re-ink start seam, step + red px'),
('N8b','b',(1045,583,1055,597),'new: re-ink start seam, notch'),
('N9','b',(634,923,642,932),'new: skin speck from fill'),
('N10','b',(1056,1122,1070,1150),'new: wrist-hand join width drop, blunt band end'),
('N11','b',(900,2255,915,2275),'seam at ankle re-ink end, speck, band type change'),
('N12','c',(1095,962,1104,978),'new: 1px step at re-ink start (clothed)'),
('L1a','b',(626,600,640,680),'v14: line jog at tan line + dotted streak'),
('L1b','b',(958,600,977,670),'v14: line jog at tan line + dotted streak'),
('L2a','b',(976,780,1000,856),'v14: hair cut y820, doubled bar, speckled band start'),
('L2b','b',(600,780,626,856),'v14: hair cut y820, doubled bar, speckled band start'),
('L3a','b',(585,2368,765,2410),'v14: toes jagged blobby contour'),
('L3b','b',(860,2362,1015,2406),'v14: toes jagged blobby contour'),
('L4a','b',(440,1180,545,1320),'v14: fingers soft thin brown, jaggies'),
('L4b','b',(1050,1180,1185,1320),'v14: fingers soft thin brown, jaggies'),
('L5','c',(978,958,1003,990),'v14 kept in clothed: waist notch + stepped cyan band'),
('L6a','c',(561,1128,578,1162),'v14: wide cyan-doubled band, cuff smudge'),
('L6b','c',(1029,1104,1048,1140),'v14: wide cyan-doubled band'),
('L7a','c',(1058,1030,1070,1058),'v14 echo: doubled band above glove'),
('L7b','c',(533,1030,545,1062),'v14 echo: doubled band above glove'),
('L8','b',(508,734,548,834),'v14: beaded hair line, lock tip merges arm line'),
('L9','b',(849,1600,869,1695),'v14: pale streak smudge at inner knee'),
('L10','b',(994,2326,1008,2364),'v14: pink-white fringe inside foot line'),
]
def tile(key,box,target=300,pad=10):
    x0,y0,x1,y1=box; X0,Y0,X1,Y1=x0-pad,y0-pad,x1+pad,y1+pad
    w=X1-X0; h=Y1-Y0; sc=max(2,min(12,int(target/max(w,h))))
    im=I[key].crop((X0,Y0,X1,Y1)).resize((w*sc,h*sc),Image.NEAREST)
    d=ImageDraw.Draw(im); d.rectangle([(pad*sc,pad*sc),((x1-X0)*sc,(y1-Y0)*sc)],outline=(255,0,0),width=2)
    return im,sc
cols=3; rows=[]
cells=[]
for (lab,img,box,txt) in D:
    a,sc=tile(img+'14',box); b,_=tile(img+'16',box)
    W=a.width+b.width+6; H=max(a.height,b.height)+30
    c=Image.new('RGB',(W,H),(255,255,255)); c.paste(a,(0,30)); c.paste(b,(a.width+6,30))
    dd=ImageDraw.Draw(c); dd.text((2,2),f'{lab} {"bare" if img=="b" else "clothed"} {box} {sc}x  v14 | v16',fill=(200,0,0)); dd.text((2,15),txt,fill=(0,0,0))
    cells.append(c)
page=0; i=0
while i<len(cells):
    chunk=cells[i:i+6]; i+=6
    cw=max(c.width for c in chunk); ch=max(c.height for c in chunk)
    sh=Image.new('RGB',(cols*(cw+10),((len(chunk)+cols-1)//cols)*(ch+10)),(235,235,235))
    for j,c in enumerate(chunk): sh.paste(c,((j%cols)*(cw+10),(j//cols)*(ch+10)))
    fn=R+f'defects_sheet_{page}.png'; sh.save(fn); print(fn,sh.size); page+=1
