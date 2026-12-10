import math
# fat rises at +0.5 kg/wk to +12 and holds; F30 = 30-day mean; gland up half-life 90 d
F=0.0; hist=[]; g=0.0; mx=0; mxday=0
for d in range(0,3*365):
    F=min(12.0,F+0.5/7); hist.append(F)
    F30=sum(hist[-30:])/len(hist[-30:])
    tgt=max(0,min(1,(F30-4)/8))
    k=1-0.5**(1/90) if tgt>g else 1-0.5**(1/180)
    ng=g+(tgt-g)*k
    rate=abs(ng-g)*8*3.0   # px/day at 3 px/mm
    if rate>mx: mx=rate; mxday=d
    g=ng
print("max gland outline px/day", round(mx,4), "on day", mxday, "gland at 1y", round(g,3))
# chest fat depot per side at +0.5 kg/wk: 25 g/wk/side
