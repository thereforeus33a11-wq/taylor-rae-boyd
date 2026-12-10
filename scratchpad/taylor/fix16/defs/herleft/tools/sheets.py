import hl
from PIL import Image
def og(f,box,s,flip=False):
    im=Image.open(hl.OGD+f).convert('RGB').crop(box)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
R={
 # name: (v14 box, scale, [OG tiles (label,file,box,scale,flip)], version keys)
 'A_chest_ribs': ((650,440,900,800),1.6,[('OG p3 standing torso (x1450-2037,y679-1481) ribs/serratus','9a2d88df-image.jpg',(1700,800,2037,1250),1.15,False),('OG af7a torso (x660-960,y600-900)','af7a4a11-image.png',(660,600,960,900),1.6,False)],['v08','v12c','v12b','v13b','hr14ab','v14c','v14b']),
 'B_flank_abs': ((660,760,900,1030),1.6,[('OG p3 torso flank/obliques (x1700-2037,y1000-1400)','9a2d88df-image.jpg',(1700,1000,2037,1400),1.08,False),('OG p2 abdomen panel (x1260-2459,y0-1200)','f0e82b9e-image.png',(1500,150,2459,1100),0.45,False)],['v08','v12c','v12b','v13b','hr14ab','v14c','v14b']),
 'C_groin_mons': ((640,960,800,1220),2.0,[('OG p3 torso hipV/tuft (x1450-1800,y1150-1481)','9a2d88df-image.jpg',(1450,1150,1800,1481),1.57,False)],['v08','v12c','v12b','v13b','hr14ab','v14c','v14b']),
 'D_buttock_fold': ((880,960,1040,1340),1.6,[('OG 05b4 bottom-left buttock side (x0-1046,y1880-2816)','05b4bed0-image.png',(150,2050,800,2816),0.79,True),('OG 05b4 mid folds (x100-1584,y1066-1880)','05b4bed0-image.png',(100,1200,800,1880),0.89,False)],['v07','v10','v12c','v12b','v13b','hr14ab','v14c','v14b']),
 'E_thigh': ((690,1250,1000,1640),1.1,[('OG af7a thighs (x560-1160,y1150-1650)','af7a4a11-image.png',(860,1150,1160,1650),0.86,False),('OG 05b4 BL side thigh (x150-800,y2300-2816)','05b4bed0-image.png',(150,2300,800,2816),0.83,True)],['v07','v12c','v13b','v14b']),
 'F_knee': ((750,1560,980,1800),2.0,[('OG af7a her-left knee (x840-1080,y1480-1760)','af7a4a11-image.png',(840,1480,1080,1760),1.71,False),('OG p2 side knee (x0-760,y3150-3900)','f0e82b9e-image.png',(100,3200,560,3650),1.07,False)],['v07','v12c','v13b','hr14ab','v14c','v14b']),
 'G_calf_shin': ((780,1780,1000,2160),1.2,[('OG af7a shins (x560-1160,y1750-2300)','af7a4a11-image.png',(900,1750,1160,2200),1.01,False)],['v07','v12c','v13b','v14b']),
 'H_ankle': ((860,2150,1000,2330),2.5,[('OG p3 ankle side (x380-680,y0-330)','9a2d88df-image.jpg',(420,0,680,330),1.36,False),('OG af7a ankles (x560-1160,y2150-2400)','af7a4a11-image.png',(1000,2150,1150,2330),2.5,False)],['v08','v12c','v13b','v14c','v14b']),
 'I_arm_elbow': ((840,560,1010,1000),1.3,[('OG af7a forearm/elbow (x1000-1160,y700-1000)','af7a4a11-image.png',(1000,600,1160,1040),1.3,False)],['v07','v12c','v12b','v13b','v14c','v14b']),
}
if __name__=='__main__':
    for name,(box,s,ogs,keys) in R.items():
        tiles=[(l,og(f,b,sc,fl)) for (l,f,b,sc,fl) in ogs]
        tiles+=[(k,hl.crop(k,box,s)) for k in keys]
        print(name,hl.sheet(tiles,'sheet_'+name+'.png',maxw=2400))
