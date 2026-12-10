from sheet import sheet
B=['v12b','v13b','v14ab','v14b']
Z={'A_ribs':(800,600,1010,800),'B_navelV':(860,780,1015,1010),'C_groin':(890,990,1015,1210),'D_lumbar':(620,740,800,1060),
'E_glute':(560,1040,770,1300),'F_hipside':(700,1000,960,1250),'G_upperback':(590,470,780,760)}
for k,b in Z.items():
    w=b[2]-b[0]; s=2.0 if w<=230 else 1.6
    sheet(b,B,'z_%s_bare.png'%k,scale=s,cols=4,grid=25)
