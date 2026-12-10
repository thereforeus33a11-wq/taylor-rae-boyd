from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/'
M=Image.open(D+'merged.png').convert('RGB'); F=Image.open(D+'FRONT_v6.png').convert('RGB'); S1=Image.open(D+'legs/s1.png').convert('RGB')
def crop(im,box,sc,nearest=False):
    c=im.crop(box); return c.resize((int(c.width*sc),int(c.height*sc)),Image.NEAREST if nearest else Image.LANCZOS)
rows=[
 ('Legs overview 1x (x500-1200, y1150-2528): merged | FRONT_v6', crop(M,(500,1150,1200,2528),0.5), crop(F,(500,1150,1200,2528),0.5)),
 ('Item 1 image-right foot side wall, 3x (merged | after item 1, same coords x1060-1135 y2240-2480)', crop(M,(1060,2240,1135,2480),3,True), crop(S1,(1060,2240,1135,2480),3,True)),
 ('Item 1 image-left patches, 4x (merged | after item 1, x575-625 y2340-2490)', crop(M,(575,2340,625,2490),4,True), crop(S1,(575,2340,625,2490),4,True)),
 ('Items 2+3 feet, 1.4x (merged x560-1140 y2190-2510 | FRONT_v6 same box)', crop(M,(560,2190,1140,2510),1.4), crop(F,(560,2190,1140,2510),1.4)),
 ('Item 2 hip/cuff join, 2x (x790-1070 y1180-1330)', crop(M,(790,1180,1070,1330),2,True), crop(F,(790,1180,1070,1330),2,True)),
 ('Item 4 band-aid, 3x (merged x890-1030 y1570-1700 | FRONT_v6 x850-990 y1570-1700)', crop(M,(890,1570,1030,1700),3,True), crop(F,(850,1570,990,1700),3,True)),
 ('Item 4 band-aid, 1x (same boxes)', crop(M,(870,1550,1050,1720),1), crop(F,(830,1550,1010,1720),1)),
]
pad=10; lab=22
Wt=max(a.width+b.width+3*pad for _,a,b in rows); Ht=sum(max(a.height,b.height)+lab+pad for _,a,b in rows)+pad
sheet=Image.new('RGB',(Wt,Ht),(255,255,255)); d=ImageDraw.Draw(sheet); y=pad
for t,a,b in rows:
    d.text((pad,y+4),t+'   [left: before | right: after]',fill=(0,0,0)); y+=lab
    sheet.paste(a,(pad,y)); sheet.paste(b,(2*pad+a.width,y)); y+=max(a.height,b.height)+pad
sheet.save(D+'legs/contact_sheet_legs.png'); print(sheet.size)
