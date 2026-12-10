# computes §15 table amounts and budget slopes; amounts = f(P) - f(A0)
import math
A0 = 22.533
def ss(x): x=max(0,min(1,x)); return 3*x*x-2*x**3
def ramp(a,b,v): return lambda P: v*ss((P-a)/(b-a))
def ramplin(a,b,r): return lambda P: ss((P-a)/(b-a))*r*max(0,P-a)
def lin(r): return lambda P: r*max(0,P-A0)
def quad(P):
    # heightLoss, lead ruling X-L5/FR 5 (AGING §15.14): no budget cap; follows [S1] past 70 (30 mm at 70, 46.9 mm at 80)
    return 0.01875*max(0,P-30)**2
# skeleton-length rows: budget relative to length (Weber fraction w, §15.14 H1); Lref in mm (E until the canon pass)
W=0.02; LREF={'heightLoss':1854.0,'lateGrowth':1854.0,'footLength':270.0}
rows = {
 # id: (fn, scale px/mm at 2x or None for maps, unit)
 'hairlineMature': (ramp(26,44,10),3.2,'mm'),
 'greyHair': (ramp(35,70,0.5),None,'share'),
 'noseTip(new)': (ramplin(28,38,0.14),3.2,'mm'),
 'upperLipLength': (ramplin(25,35,0.10),3.2,'mm'),
 'orbitRimShade': (ramp(30,55,0.25),None,'map'),
 'jawAngleSoften': (ramp(30,60,1.0),3.2,'mm'),
 'upperLidHood': (ramp(38,65,0.30),None,'map'),
 'neckLines': (ramp(30,60,0.25),None,'map'),
 'neckBands': (ramp(50,75,0.30),None,'map'),
 'browHair': (ramp(45,70,0.40),None,'map'),
 'noseEarHair': (ramp(45,75,0.40),None,'map'),
 'earLobeStretch': (ramp(25,70,1.5),3.2,'mm'),
 'gumRecede': (ramp(35,70,0.30),None,'map'),
 'heightLoss': (quad,3.0,'mm'),
 'lateGrowth': (ramp(22.5,25,2.0),3.0,'mm'),
 'muscleLossLegs': (ramp(40,75,0.25),None,'frac'),
 'muscleLossUpper': (ramp(40,75,0.06),None,'frac'),
 'seatFlatten': (ramp(45,75,3.0),3.0,'mm'),
 'skinLaxityBody': (ramp(40,75,0.30),None,'map'),
 'handBackThin': (ramp(40,70,0.40),None,'map'),
 'handVeins': (ramp(35,65,0.35),None,'map'),
 'knuckleNodes': (ramp(50,80,0.30),None,'map'),
 'nailRidges': (ramp(40,70,0.30),None,'map'),
 'forefootWidth': (ramp(40,70,3.0),3.0,'mm'),
 'archFlatten': (ramp(40,75,2.0),3.0,'mm'),
 'footLength': (ramp(45,60,4.0),3.0,'mm'),
 'toenailThicken': (ramp(50,80,0.30),None,'map'),
 'calfVeins': (ramp(40,70,0.25),None,'map'),
 'kneeCrease': (ramp(35,65,0.30),None,'map'),
 'bodyHairDensity': (ramp(22,35,0.15),None,'frac'),
 'bodyHairGrey': (ramp(45,80,0.40),None,'share'),
 'skSpots': (ramp(30,65,8),None,'count'),
 'cherrySpots': (ramp(28,60,10),None,'count'),
 'testisSize': (ramp(60,85,0.10),None,'frac'),
 'kyphosisDeg': (ramplin(50,52,0.3),None,'deg'),
 'romDecline': (ramp(30,70,0.10),None,'frac'),
 'tattooSoften': (lin(0.002),None,'mm blur'),
 'toothDarken': (ramp(25,80,1.0),None,'map'),
 'cornealArcus': (ramp(50,80,1.0),None,'map'),
 'chestBellyHair(if yes)': (ramp(29,43,1.0),None,'map'),
}
ages=[25,30,35,40,50]
for k,(f,sc,u) in rows.items():
    vals=[f(P)-f(A0) for P in ages]
    # max slope per day over 22..70
    mx=0;m30=0
    P=A0
    top=90 if k in LREF else 70
    while P<top:
        d=f(P+1/365.2425)-f(P); d30=f(P+30/365.2425)-f(P)
        mx=max(mx,d); m30=max(m30,d30); P+=1/365.2425*5
    if sc: s=f"perDay {mx*sc:.4f}px per30 {m30*sc:.3f}px"
    else: s=f"perDay {mx:.6f} per30 {m30:.5f}"
    if k in LREF:
        mmD=mx; mm30=m30; L=LREF[k]
        s+=f"   length budget (to {top}): {mmD:.4f} mm/day of {W/300*L:.3f}, {mm30:.3f} mm/30d of {W/10*L:.2f}"
    print(f"{k:16s} {u:6s} "+" / ".join(f"{v:.3g}" for v in vals)+"   "+s)
for P in (60,70,80):
    print(f"heightLoss at {P}: {quad(P):.1f} mm; rate {2*0.01875*(P-30):.2f} mm/yr")
for P in (23,24,25): print(f"lateGrowth at {P}: {ramp(22.5,25,2.0)(P)-ramp(22.5,25,2.0)(A0):.3f} mm")
for P in (60,70,80): print(f"toothDarken {P}: {ramp(25,80,1.0)(P):.3f}; cornealArcus {P}: {ramp(50,80,1.0)(P):.3f}")
