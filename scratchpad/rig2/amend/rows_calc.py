# computes §15 table amounts and budget slopes; amounts = f(P) - f(A0)
import math
A0 = 22.533
def ss(x): x=max(0,min(1,x)); return 3*x*x-2*x**3
def ramp(a,b,v): return lambda P: v*ss((P-a)/(b-a))
def ramplin(a,b,r): return lambda P: ss((P-a)/(b-a))*r*max(0,P-a)
def lin(r): return lambda P: r*max(0,P-A0)
def quad(P):
    # heightLoss, lead rulings FR 5 and FV (AGING §15.14): no budget cap; follows [S1]: 30 mm at 70, 50.0 mm at 80
    # (FV: added term 0.03125*max(0,P-70)^2, about 2 mm a year through the 70s)
    return 0.01875*max(0,P-30)**2 + 0.03125*max(0,P-70)**2
# skeleton-length rows: budget relative to length (Weber fraction w, §15.14 H1); Lref in mm (E until the canon pass)
# footLength left this budget (lead ruling FV): the foot lengthens from the arch and soft tissue, not bone, so it is
# checked on §4.5's pixels like every other row (its perDay / per30 px below, to 70)
W=0.02; LREF={'heightLoss':1854.0,'lateGrowth':1854.0}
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
for P in (60,70,75,80,90,110):
    print(f"heightLoss at {P}: {quad(P):.1f} mm; rate {2*0.01875*(P-30)+2*0.03125*max(0,P-70):.2f} mm/yr")
print(f"heightLoss 70->80 mean rate: {(quad(80)-quad(70))/10:.2f} mm/yr")
# daily height, lead ruling FV (H3 reading B): canon at s_c = spineLoad after 4 h up; offset 17 mm x (s_c - spineLoad)
SC=1-0.5**4
for h in (0,1,2,3,4,5,6,8,16):
    s_=1-0.5**h; print(f"daily height {h:2d} h up: spineLoad {s_:.5f}, drawn {17*(SC-s_):+.2f} mm vs canon")
m16=1-(1-0.5**16)/(16*math.log(2))
print(f"daily height: 16-h mean spineLoad {m16:.3f} ({17*(SC-m16):+.2f} mm); limits {17*SC:+.2f} / {17*(SC-1):+.2f} mm; R2 frames +{math.ceil(17*SC)} / {math.floor(17*(SC-1))} mm")
for P in (23,24,25): print(f"lateGrowth at {P}: {ramp(22.5,25,2.0)(P)-ramp(22.5,25,2.0)(A0):.3f} mm")
for P in (60,70,80): print(f"toothDarken {P}: {ramp(25,80,1.0)(P):.3f}; cornealArcus {P}: {ramp(50,80,1.0)(P):.3f}")
# notice ages (lead ruling FV: toothDarken about 38)
def first_age(f,v,a,b):
    lo,hi=a,b
    for _ in range(60):
        m=(lo+hi)/2
        if f(m)-f(A0)<v: lo=m
        else: hi=m
    return lo
print(f"notice ages: toothDarken 0.15 at {first_age(ramp(25,80,1.0),0.15,25,80):.1f}; cornealArcus 0.15 at {first_age(ramp(50,80,1.0),0.15,50,80):.1f}; chestBellyHair(if yes) 0.1 at {first_age(ramp(29,43,1.0),0.1,29,43):.1f}")
