import json
from PIL import Image, ImageDraw, ImageFont
exec(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools/defects.py').read())
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
out={'bare':[],'clothed':[]}
for i,x in enumerate(D):
    imgs=['bare','clothed'] if x['img']=='both' else [x['img']]
    for im in imgs:
        out[im].append(dict(id=len(out[im])+1,image=im,kind=x['kind'],box=x['box'],description=x['description'],fix=x['fix']))
json.dump(out,open(O+'defects_back.json','w'),indent=1)
col={'cut/gap':(255,0,0),'jaggies':(255,140,0),'wobble/bump/notch/kink':(255,0,255),'width jump':(0,160,255),'doubled line':(0,0,255),'blob':(160,0,0),'halo':(0,200,200),'band defect':(0,180,0),'smudge/speck/blotch':(120,60,0),'unnatural shape':(200,0,120),'other':(90,90,90)}
for im in ['bare','clothed']:
    I=Image.open(B+im+'_v14.png').convert('RGB')
    crop=I.crop((380,0,1290,2496))
    dr=ImageDraw.Draw(crop)
    for x in out[im]:
        x0,y0,x1,y1=map(int,x['box'].split(','))
        if (x1-x0)>400 and (y1-y0)>400: continue
        c=col.get(x['kind'],(0,0,0))
        dr.rectangle([x0-380,y0,x1-380,y1],outline=c,width=2)
        dr.text((x1-380+2,y0),str(x['id']),fill=c,font=F)
    crop.save(O+'annotated_%s_full.png'%im)
    # 3 vertical parts for viewing
    h=crop.height
    for k,(a,b) in enumerate([(0,900),(850,1700),(1650,2496)]):
        crop.crop((0,a,910,b)).save(O+'annotated_%s_part%d.png'%(im,k+1))
print({k:len(v) for k,v in out.items()})
