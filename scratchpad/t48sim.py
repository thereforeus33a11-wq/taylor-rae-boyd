def run(Fs,W0,days=1096):
    F=0.0;k=1-0.5**(1/180);out={};hit=None;pass12=None
    top=120.3-W0 if W0 else 1e9
    for d in range(1,days+1):
        step=(Fs-F)*k
        step=min(step,0.5/7) if step>0 else max(step,-0.75/7)
        F=min(F+step,top)
        if F>12 and pass12 is None: pass12=d
        if F>=top-1e-9 and hit is None: hit=d
        if d in (365,730,1095): out[d]=round(F,2)
    return out,pass12,hit,F
print(run(24,72.0)); print(run(24,None))
for W0 in (60.3,62,63,65,72,80,96.2,96.3):
    print(W0,run(60,W0)[2:])
