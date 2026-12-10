import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/herright/review_r0_quality'
boxes={'serratus':(855,680,915,745),'oblique_top':(920,860,975,950),'elbow':(720,775,755,830),'groin':(945,1010,995,1100),'malleolus':(730,2220,775,2305),'underbust':(870,605,990,660)}
for k in ['bare','clothed']:
    b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
    ps=[]
    for n,(x0,y0,x1,y1) in boxes.items():
        ps.append((n,Image.fromarray(b[y0:y1,x0:x1]).resize(((x1-x0)*4,(y1-y0)*4),Image.NEAREST)))
    W=sum(p.width for _,p in ps)+10*len(ps); Hh=max(p.height for _,p in ps)+20
    out=Image.new('RGB',(W,Hh),'white'); d=ImageDraw.Draw(out); x=0
    for n,p in ps:
        out.paste(p,(x,20)); d.text((x+2,4),n,fill='black'); x+=p.width+10
    out.save(f'{R}/ref_v14_lines_{k}_4x.png')
