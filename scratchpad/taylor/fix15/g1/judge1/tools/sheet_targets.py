# Crown-aligned sheet: four v14 views (bare and clothed) with the G1-D targets. Read-only on the inputs.
import json
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/'
OUT=B+'g1/judge1/'
J=json.load(open(OUT+'G1_targets.json')); T=J['targets_crown_rel']; HH=J['HH']
show=['crown','eye','chin','shoulder','nipple','navel','side_waistband','cb_waistband','cf_waistband','button','side_seam_leg_opening',
      'crotch','fold','knee','knee_joint_line','ankle','sole']
cols={'crown':(200,0,0),'eye':(0,140,140),'chin':(200,110,0),'shoulder':(140,90,20),'nipple':(200,0,160),'crop_hem_cf':(160,60,60),
 'navel':(0,0,210),'side_waistband':(90,160,0),'cb_waistband':(0,100,60),'cf_waistband':(0,140,0),'button':(0,90,0),
 'side_seam_leg_opening':(120,120,0),'crotch':(150,0,200),'gusset_clothed':(150,0,200),'crotch_back':(150,0,200),
 'rear_hem_back':(90,90,160),'fold':(220,40,110),'knee':(0,110,220),'knee_joint_line':(0,70,160),'ankle':(110,60,20),'sole':(0,0,0)}
V=[('front','bare',480,1120),('back','bare',500,1160),('herleft','bare',520,1160),('front','clothed',480,1120),('back','clothed',500,1160),('herleft','clothed',520,1160)]
S=0.42; TOP=50; LW=300
try:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
except Exception: F=FB=None
ws=[int((x1-x0)*S) for _,_,x0,x1 in V]
W=LW+sum(ws); H=TOP+int(2420*S)+50
sh=Image.new('RGB',(W,H),(238,238,238)); d=ImageDraw.Draw(sh)
x=LW
for (v,kind,x0,x1),w in zip(V,ws):
    vi=J['views'][v]; c=vi['crown_y']
    im=Image.open(B+'inputs/%s/%s_v14clean.png'%(v,kind)).convert('RGB')
    cr=im.crop((x0,c-60,x1,c+2400)); cr=cr.resize((w,int(cr.size[1]*S)),Image.LANCZOS)
    sh.paste(cr,(x,TOP-int(60*S)))
    d.text((x+4,6),'%s %s'%(v,kind),fill=(0,0,0),font=FB)
    for k,r in vi['landmarks'].items():
        if k not in show and k not in ('gusset_clothed','crotch_back','rear_hem_back','crop_hem_cf'): continue
        ys=TOP+r['now_crown_rel']*S; col=cols.get(k,(0,0,0))
        d.line([(x,ys),(x+28,ys)],fill=col,width=3)
        if r['needs_move']:
            yt=TOP+T[k]*S; d.line([(x+14,ys),(x+14,yt)],fill=col,width=2); d.ellipse([(x+10,yt-4),(x+18,yt+4)],outline=col,width=2)
            d.text((x+30,ys-7),'%+d'%round(r['move_px']),fill=col,font=F)
    x+=w
for k in show+['crotch_back','rear_hem_back','gusset_clothed','crop_hem_cf']:
    r=T[k]; ys=TOP+r*S; col=cols.get(k,(80,80,80))
    for xx in range(LW,W,9): d.line([(xx,ys),(xx+4,ys)],fill=col,width=1)
    if k in show: d.text((4,ys-7),'%-14s %4d  h%4d  %.2fHH'%(k[:14],r,J['crown_to_sole']-r,r/HH),fill=col,font=F)
d.text((4,H-42),'G1-D (judge 1). Views crown-aligned, x%.2f. Dashed = targets (px below crown, HH %d). Tick = v14 now;'%(S,HH),fill=(0,0,0),font=F)
d.text((4,H-26),'arrow+circle = move > 8 px to the target. Garment rows are measured on clothed; anatomy on bare.',fill=(0,0,0),font=F)
sh.save(OUT+'G1_D_targets_crown_aligned.png'); print(sh.size)
