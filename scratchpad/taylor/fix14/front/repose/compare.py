import sys
from PIL import Image, ImageDraw
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
V13='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/front/'
L=lambda p: Image.open(p).convert('RGB')
c13,b13,c14,b14=L(V13+'clothed_v13.png'),L(V13+'bare_v13.png'),L(FR+'clothed_v14a.png'),L(FR+'bare_v14a.png')
def lab(im,t):
    o=Image.new('RGB',(im.width,im.height+18),'white'); o.paste(im,(0,18)); ImageDraw.Draw(o).text((4,3),t,fill=(180,0,0)); return o
def hcat(ims,gap=8):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
    o=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+gap
    return o
def vcat(ims,gap=8):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1)
    o=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.height+gap
    return o
def crop(im,bx,sc,res=Image.NEAREST):
    c=im.crop(bx); return c.resize((int(c.width*sc),int(c.height*sc)),res)
# 1 whole figure
bx=(150,0,1546,2440); s=0.45
hcat([lab(crop(c13,bx,s,Image.LANCZOS),'clothed v13'),lab(crop(c14,bx,s,Image.LANCZOS),'clothed v14a'),
      lab(crop(b13,bx,s,Image.LANCZOS),'bare v13'),lab(crop(b14,bx,s,Image.LANCZOS),'bare v14a')]).save(FR+'compare_whole.png')
# 2 arms, 1x-ish
bx=(300,440,1400,1360); s=0.75
vcat([hcat([lab(crop(c13,bx,s,Image.LANCZOS),'clothed v13 arms'),lab(crop(c14,bx,s,Image.LANCZOS),'clothed v14a arms')]),
      hcat([lab(crop(b13,bx,s,Image.LANCZOS),'bare v13 arms'),lab(crop(b14,bx,s,Image.LANCZOS),'bare v14a arms')])]).save(FR+'compare_arms.png')
# 3 hands at 2.5x (v13 and v14a hands are at different places: different boxes)
H13R=(355,1070,505,1300); H14R=(435,1030,585,1330); H13L=(1120,1040,1345,1280); H14L=(1055,1030,1205,1340); s=2.5
vcat([hcat([lab(crop(c13,H13R,s),'clothed v13 her-right hand %s'%(H13R,)),lab(crop(c14,H14R,s),'clothed v14a her-right hand %s'%(H14R,)),
            lab(crop(b13,H13R,s),'bare v13'),lab(crop(b14,H14R,s),'bare v14a (fully tan, section I)')]),
      hcat([lab(crop(c13,H13L,s*0.75),'clothed v13 her-left hand %s (1.9x)'%(H13L,)),lab(crop(c14,H14L,s),'clothed v14a her-left hand %s'%(H14L,)),
            lab(crop(b13,H13L,s*0.75),'bare v13 (1.9x)'),lab(crop(b14,H14L,s),'bare v14a (fully tan)')])]).save(FR+'compare_hands.png')
# 4 detail crops, v13 | v14a at 3x
def pairs(A,B,boxes,out,sc=3,tag=''):
    rows=[]
    for name,bx in boxes:
        rows.append(hcat([lab(crop(A,bx,sc),'%s v13 %s'%(name,bx)),lab(crop(B,bx,sc),'v14a')]))
    # two columns
    half=(len(rows)+1)//2
    vcat([hcat([vcat(rows[:half]),vcat(rows[half:])],gap=20)]).save(out)
DC=[('knee L',(850,1600,975,1760)),('ankle L inner/outer',(880,2160,1030,2320)),('ankle R outer',(560,2200,665,2320)),
    ('waist R',(930,860,1030,1010)),('elbow R gap',(990,790,1060,880)),('crotch',(770,1150,850,1220)),
    ('V-line R',(845,930,940,1030)),('hip rim R',(555,1080,610,1180)),('hip/shorts L',(1000,1010,1060,1170)),
    ('underbust L strip',(990,585,1060,640)),('underbust R strip',(640,555,760,650)),('seam y958/1241',(600,940,700,975))]
pairs(c13,c14,DC,FR+'compare_details_clothed.png')
DB=[('knee L',(850,1600,975,1760)),('ankle L',(880,2160,1030,2320)),('ankle R outer',(560,2200,665,2320)),
    ('waist R',(930,860,1030,1010)),('elbow R gap',(990,790,1060,880)),('V-line R',(845,930,940,1030)),
    ('hip rim R',(555,1080,610,1180)),('hip L',(1000,1010,1060,1170)),('armpit L',(970,520,1025,580)),
    ('shoulder L freckles',(960,440,1080,560)),('shoulder R freckles',(655,440,770,560)),('hair ends R',(670,425,775,475)),
    ('visor ghost',(795,195,845,215)),('nipples',(690,555,950,605)),('feet R',(580,2330,750,2420)),('feet L',(860,2330,1020,2420))]
pairs(b13,b14,DB,FR+'compare_details_bare.png')
pairs(b13,b14,[('V-neck tan edge',(735,455,995,545)),('tuft',(725,995,855,1150))],FR+'compare_details_bare_vneck_tuft.png',sc=3)
for f in ['compare_whole','compare_arms','compare_hands','compare_details_clothed','compare_details_bare','compare_details_bare_vneck_tuft']:
    print(f, Image.open(FR+f+'.png').size)
