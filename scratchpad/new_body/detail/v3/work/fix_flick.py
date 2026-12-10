from PIL import Image; import numpy as np
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/'
im=Image.open(P+'eyes_E2.png').convert('RGB'); a=np.asarray(im).astype(float)
L=lambda c: 0.299*c[0]+0.587*c[1]+0.114*c[2]
ink=(a[336,883]+a[337,887]+a[336,887])/3   # lowered lid's own ink
def to_L(x,y,target):
    old=a[y,x].copy(); lo,li=L(old),L(ink)
    if lo<=target: return
    t=(lo-target)/(lo-li); a[y,x]=old*(1-t)+ink*t
# fill the pale wedge under the flick so its base sits on the lid edge
for x,y,t in [(885,336,33),(886,336,35),   # notch in lid top row -> lid ink
              (885,335,58),(886,335,52),    # flick root joins the lid
              (884,335,96),(883,335,82)]:   # smooth the ragged grey AA edge
    to_L(x,y,t)
out=np.clip(np.round(a),0,255).astype(np.uint8)
Image.fromarray(out).save(P+'eyes_E2.png')
for y in range(332,339):
    print(y,' '.join('%3d'%L(out[y,x].astype(float)) for x in range(878,894)))
