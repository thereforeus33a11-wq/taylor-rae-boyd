from sheet import sheet
C=['v07','v10','v11','v12c','v13c','v14ac','v14c']
B=['v12b','v13b','v14ab','v14b']
regs={'upper':(560,470,1030,700),'abdomen':(600,640,1030,1010),'hips':(560,940,1030,1310),'thighs':(570,1250,1020,1620),
'knees':(600,1540,980,1830),'shins':(560,1780,980,2160),'ankles':(560,2100,1080,2410),'arm':(690,520,900,1330)}
for k,b in regs.items():
    sheet(b,C,'%s_clothed.png'%k,scale=1.0,cols=4)
    sheet(b,B,'%s_bare.png'%k,scale=1.0,cols=4)
