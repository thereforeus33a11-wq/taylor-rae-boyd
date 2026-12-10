# t04a: aliased/stepped rim-band inner edges (left knee, right outer thigh) -> smooth AA edges. Same pixels in both images.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from edgefix import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t03.png'); C=L(D+'/stages2/C_t03.png')
band=(174,184,198)
def run(img):
    out=img.copy()
    # knee: band on the left, skin on the right
    box=(634,652,1683,1740)
    p=measure(img,box,band,(173,110,90),'row',+1)
    ps=smooth(p,med=5,win=31,poly=2)
    A=lambda t,q: img[t,int(np.floor(p[t-box[2]] if not np.isnan(p[t-box[2]]) else ps[t-box[2]]))-3]
    Bc=lambda t,q: img[t,int(np.ceil(max(p[t-box[2]] if not np.isnan(p[t-box[2]]) else 0,ps[t-box[2]])))+3]
    out=apply(out,box,ps,A,Bc,'row',+1,span=(2,2))
    # right outer thigh: skin on the left, band on the right
    box=(1066,1086,1160,1250)
    p=measure(img,box,(225,160,135),band,'row',+1)
    ps=smooth(p,med=7,win=41,poly=2)
    A=lambda t,q: img[t,int(np.floor(min(p[t-box[2]],ps[t-box[2]])))-3]
    Bc=lambda t,q: img[t,int(np.ceil(max(p[t-box[2]],ps[t-box[2]])))+2]
    out=apply(out,box,ps,A,Bc,'row',+1,span=(2,2))
    return out
B4=run(B); C4=run(C)
S(B4,D+'/stages2/B_t04a.png'); S(C4,D+'/stages2/C_t04a.png')
