import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/review_r2_design/tools')
from z import *
from m import *
from PIL import ImageDraw
D=[('D1 face too narrow: cheek contour (L)',(690,240,718,342),(230,0,0)),
   ('D1 (R)',(882,240,910,342),(230,0,0)),
   ('D1 liner wing over hair',(688,248,712,266),(230,0,0)),
   ('D2 hatch illegible',(712,296,750,324),(230,0,160)),
   ('D2',(850,296,890,324),(230,0,160)),
   ('D3 stray ticks',(958,296,1008,402),(0,140,0)),
   ('D4 brow end on 4-way junction',(716,210,740,238),(255,120,0)),
   ('D4',(872,222,892,242),(255,120,0)),
   ('D6 ahoge tip',(928,62,950,90),(0,90,200))]
DB=D[:-1]+[('D5 floating strand root',(782,190,806,212),(0,90,200)),('D6 ahoge tip',(928,62,950,90),(0,90,200))]
def sheet(key,items,out,title):
    x0,y0,x1,y1,s=600,20,1030,490,2
    im=crop(key,x0,y0,x1,y1,s,0,None); d=ImageDraw.Draw(im); f=font(13)
    for lab,(a,b,c,e),col in items:
        d.rectangle([(a-x0)*s,(b-y0)*s,(c-x0)*s,(e-y0)*s],outline=col,width=2)
        tx=(a-x0)*s; ty=max(0,(b-y0)*s-16)
        w=d.textlength(lab,font=f); d.rectangle([tx,ty,tx+w+4,ty+15],fill='white'); d.text((tx+2,ty),lab,fill=col,font=f)
    d.rectangle([0,0,len(title)*8+6,18],fill='white'); d.text((3,2),title,fill='black',font=font(14))
    im.save(out)
sheet('c',D,OUT2+'defects_clothed_2x.png','v17face r2 clothed 2x: review r2 design defects')
sheet('b',DB,OUT2+'defects_bare_2x.png','v17face r2 bare 2x: review r2 design defects')
# D1 evidence: matched IOD 108, guides at 7570 contour (150/350) and v17 contour (149.5/331.5)
g={'v':[(150,(255,0,255)),(350,(255,0,255)),(331.5,(0,0,255)),(240,(0,200,0))],'h':[(300,(0,160,255))]}
s=grid([('ORIGINAL 7570699c, IOD 108',O7570),('ORIGINAL 33a7 middle, IOD 108',O33a7),('v17face r2 clothed, IOD 108',V17c)],3,scale=2,crop=(90,200,390,420),guides=g)
d=ImageDraw.Draw(s); f=font(14)
txt=['D1: magenta = originals face contour at y300 (tile x 150 / 350, width 200 = 1.85 IOD); blue = v17 right contour (331.5).',
     'v17 contours x 709 / 891 abs (182 px = 1.68 IOD). Face/visor width: originals 0.91, v17 0.80. v17 liner wings end at x 692 / 907, 17 px past its own contour.']
S2=Image.new('RGB',(s.width,s.height+44),'white'); S2.paste(s,(0,44)); d=ImageDraw.Draw(S2)
for i,t in enumerate(txt): d.text((4,3+i*20),t,fill='black',font=f)
S2.save(OUT2+'D1_face_width_evidence_2x.png')
