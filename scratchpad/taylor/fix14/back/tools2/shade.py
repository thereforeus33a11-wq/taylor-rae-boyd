# parametric form shading for the lower back + buttocks (bare). Returns shade fields.
import numpy as np, cv2, json
W,H=1664,2496
c=828.5
def halfwidth():
    # silhouette half width per row (measured on the bare image), smooth
    ys=np.array([840,880,900,925,950,975,1000,1025,1050,1075,1100,1125,1150,1175,1200,1225,1260,1300])
    hw=np.array([150,153,156,169,176,195,206,214,227,237,245,252,257,260,263,264,262,258],float)
    v=np.interp(np.arange(H),ys,hw)
    return cv2.GaussianBlur(v[:,None].astype(np.float32),(1,0),sigmaX=0.1,sigmaY=18)[:,0]
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fields(P=None):
    P=P or {}
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    hw=halfwidth()[:,None].astype(np.float32)
    u=(xx-c)/(hw+P.get('hw_pad',10))
    uc=np.clip(u,-0.999,0.999)
    D=P.get('depth',0.8)
    # torso cylinder height (in px)
    h=D*hw*np.sqrt(1-uc**2)
    # buttocks: asymmetric super-ellipse bumps
    A=P.get('A',55.0)
    for sgn in (-1,1):
        cx=c+sgn*P.get('dx',92); cy=P.get('cy',1118)
        rx=P.get('rx',118); ryt=P.get('ryt',170); ryb=P.get('ryb',118)
        ry=np.where(yy<cy,ryt,ryb)
        q2=((xx-cx)/rx)**2+((yy-cy)/ry)**2
        h+=A*np.clip(1-q2,0,None)**P.get('bp',1.6)
    # cleft groove
    cl=np.array(P.get('cleft',[(826.2,1016),(828,1040),(831,1060),(833.4,1090),(833.8,1120),(833,1145),(831.5,1170),(829.3,1190),(828,1205)]))
    cxl=np.interp(yy,cl[:,1],cl[:,0])
    gw=P.get('gw',16.0); G=P.get('G',30.0)
    gy=smoothstep(cl[0,1]-30,cl[0,1]+25,yy)*(1-smoothstep(1228,1245,yy))
    h-=G*np.exp(-((xx-cxl)/gw)**2)*gy
    # sacral/lumbar dip (lordosis): lower back slightly concave above the sacrum
    h-=P.get('lord',10.0)*np.exp(-((yy-P.get('lord_y',905))/45)**2)*np.exp(-((xx-c)/90)**2)
    hs=cv2.GaussianBlur(h,(0,0),P.get('hblur',3.0))
    gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8; gy_=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8
    n=np.dstack([-gx,-gy_,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    Lv=np.array(P.get('light',(0.45,-0.50,0.74)),np.float32); Lv/=np.linalg.norm(Lv)
    I=(n*Lv).sum(2)
    return dict(h=h,I=I,u=u,xx=xx,yy=yy)
