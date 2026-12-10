import sys; sys.path.insert(0,'tools')
from rv import *
R={
 'r01_collar':((740,478,850,548),4),
 'r02_rib':((650,640,820,870),3),
 'r03_hipside':((690,960,810,1220),2),
 'r04_buttform':((930,1010,1030,1230),2),
 'r05_fold':((860,1235,1000,1325),4),
 'r06_foldnotch':((918,1275,982,1315),8),
 'r07_thighIT':((815,1360,895,1570),3),
 'r08_thighback':((895,1300,975,1540),3),
 'r09_vastus':((812,1565,872,1620),6),
 'r10_knee':((775,1600,945,1770),3),
 'r11_calf':((860,1790,975,2000),3),
 'r12_achilles':((895,2180,975,2305),4),
}
which=sys.argv[1:] or list(R)
for n in which:
    box,s=R[n]
    tiles=[];labels=[]
    for k in ['bare','clothed']:
        tiles+= [crop(base[k],box,s), crop(comp[k],box,s), Image.fromarray(enh(base[k],comp[k])[box[1]:box[3],box[0]:box[2]]).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.NEAREST)]
        labels+= [f'{k} v14',f'{k} r1',f'{k} diff x8']
    sheet(tiles,labels,f'{n} box {box} at {s}x nearest',f'{n}.png',cols=3)
