from common import *
import numpy as np, json
# measured chest mask (front, clothed and bare): top of bust to 12 px below the lowest underbust fold (y=646)
CHEST=(625,500,975,658)
Wd,Ht=1696,2528
m=Image.new('L',(Wd,Ht),0); ImageDraw.Draw(m).rectangle(CHEST,fill=255); m.save(OUT+'chest_mask_measured.png')
F={
 'vulva_cleft':[(800,1137),(800,1146),(799.6,1156),(799.2,1165),(798.8,1172)],
 'mons_L':[(777,1131),(786,1139),(796,1141)], 'mons_R':[(823,1131),(814,1139),(804,1141)],
 'ab_centre':[(800,664),(800.5,690),(800.5,720),(800,748),(799.5,772)],
 'hipV_L':[(663,925),(666,937),(670,949),(674,961),(679,973),(684,985),(689,997),(694,1009),(699,1021),(705,1033),(711,1045),(717,1057),(723,1069),(729,1081),(736,1093),(743,1105),(751,1117),(758,1129),(767,1141),(776,1153),(787,1165)],
 'hipV_R':[(937,925),(934,937),(930,949),(925,961),(921,973),(916,985),(911,997),(905,1009),(900,1021),(895,1033),(889,1045),(883,1057),(877,1069),(870,1081),(863,1093),(856,1105),(849,1117),(842,1129),(833,1141),(824,1153),(813,1165)],
 'oblique_L_opt':[(670,868),(666,890),(664,908),(663,925)],
 'oblique_R_opt':[(930,868),(934,890),(936,908),(937,925)],
 'rib_L_ext':[(661,684),(670,698),(679,713),(687,725)], 'rib_R_ext':[(939,684),(930,698),(920,713),(912,725)],
 'collar_outer_L':[(700,462),(680,458),(662,456),(640,455),(612,453)],
 'collar_outer_R':[(900,462),(920,458),(938,456),(960,455),(988,453)],
 'ankle_lat_L':[(612,2279),(620,2269),(628,2261),(635,2254)],
 'ankle_lat_R':[(1001,2280),(997,2266),(993,2250),(990,2234)],
 'ankle_med_R_opt':[(914,2186),(916,2200),(915,2215)],
 'elbow_R_2nd_opt':[(1031,776),(1027,792),(1024,806)],
}
json.dump({'chest_mask_box_x0y0x1y1':CHEST,'features':F},open(OUT+'census_polylines_v14.json','w'),indent=1)
col={'vulva':(255,0,255),'mons':(255,120,255),'ab':(255,0,0),'hipV':(0,90,255),'oblique':(0,200,255),'rib':(255,140,0),'collar':(0,170,0),'ankle':(160,0,200),'elbow':(120,60,0)}
def colour(n):
    for k,v in col.items():
        if n.startswith(k): return v
    return (0,0,0)
for img in ['v14b','v14c']:
    im=load(img).copy(); d=ImageDraw.Draw(im,'RGBA')
    fm=np.asarray(Image.open(S+'taylor/fix16/front/measure/allowed_mask.png'))>0
    ov=np.zeros((Ht,Wd,4),np.uint8); ov[fm]=(0,0,255,50)
    cm=np.asarray(m)>0; ov[cm]=(255,200,0,50)
    im=Image.alpha_composite(im.convert('RGBA'),Image.fromarray(ov)); d=ImageDraw.Draw(im)
    for n,p in F.items():
        if img=='v14c' and n.split('_')[0] in ('vulva','mons','collar'): continue
        d.line(p,fill=colour(n)+(255,),width=2)
        d.text((p[0][0]+4,p[0][1]-14),n,fill=colour(n)+(255,),font=FONT)
    im=im.convert('RGB'); im.save(OUT+'census_overlay_%s_full.png'%img)
    im.crop((520,420,1080,1240)).save(OUT+'census_overlay_%s_torso.png'%img)
    im.crop((560,2140,1060,2320)).resize((1000,360),Image.LANCZOS).save(OUT+'census_overlay_%s_ankles.png'%img)
print('ok')
