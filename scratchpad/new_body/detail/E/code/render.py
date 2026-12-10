"""Paint E1/E2 eye detail on the 4x Lanczos head crop of T5, then composite only the eye regions back onto T5."""
import sys, json, numpy as np, cv2
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
sys.path.insert(0,'code'); from geom import EYES, hair_R
S=4; OX,OY=704,56
T5=np.asarray(Image.open('../../tall5/T5.png').convert('RGB')).astype(np.float32)/255
H4=np.asarray(Image.open('t5_head4x.png').convert('RGB')).astype(np.float32)/255
h,w=H4.shape[:2]
DEBUG='--debug' in sys.argv
BL4=np.asarray(Image.open('../../tall5/T5.png').convert('RGB').crop((704,56,1112,544)).resize((408*4,488*4),Image.BILINEAR)).astype(np.float32)/255
def hexc(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def mix(img,col,al): al=np.clip(al,0,1)[...,None]; return img*(1-al)+np.asarray(col)*al
LINE=hexc('140808')
def stroke_alpha(pts,wid,alp,xx,yy):
    tr=cKDTree(pts); q=np.stack([xx.ravel(),yy.ravel()],1)
    d,i=tr.query(q,distance_upper_bound=4.0); ok=np.isfinite(d); out=np.zeros(len(q),np.float32)
    ii=i[ok]; out[ok]=np.clip((wid[ii]/2-d[ok])*S+0.5,0,1)*alp[ii]; return out.reshape(xx.shape)
def densify(ctrl,step=0.05):
    ctrl=np.asarray(ctrl,float); seg=np.diff(ctrl,axis=0); L=np.hypot(*seg.T); t=np.concatenate([[0],np.cumsum(L)])
    s=np.arange(0,t[-1]+1e-9,step); return np.stack([np.interp(s,t,ctrl[:,0]),np.interp(s,t,ctrl[:,1])],1), s/max(t[-1],1e-9)
def bez(p0,p1,p2,n=80):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
def ip(p,x): return np.interp(x,p[:,0],p[:,1])

def render(variant):
    rng=np.random.default_rng(11)
    out4=H4.copy(); chg=np.zeros((h,w),np.float32); geo={}
    for eid,E in EYES.items():
        x0,x1,y0,y1=E['box']
        X0=int((x0-OX)*S); X1=int((x1+1-OX)*S); Y0=int((y0-OY)*S); Y1=int((y1+1-OY)*S)
        sub=H4[Y0:Y1,X0:X1].copy(); sh,sw=sub.shape[:2]
        smooth=BL4[Y0:Y1,X0:X1]
        xs=OX+(np.arange(X0,X1)+0.5)/S-0.5; ys=OY+(np.arange(Y0,Y1)+0.5)/S-0.5
        xx,yy=np.meshgrid(xs,ys)
        R8,G8,B8=sub[...,0]*255,sub[...,1]*255,sub[...,2]*255
        L=0.3*R8+0.59*G8+0.11*B8; gr=(G8+1)/(R8+1)
        Ls=(0.3*smooth[...,0]+0.59*smooth[...,1]+0.11*smooth[...,2])*255
        if eid=='L': prot=((L<150)&(yy<322.5)&(xx<1001))|(xx>1058.6)
        else: prot=hair_R(xx,yy,L)|((L<150)&(yy<333.2)&~((xx>884)&(xx<902)))|((xx<888.3-0.26*(yy-308)+1.6)&(L<110))
        E2=(variant=='E2')
        dc=E['delta'].copy(); rc_=E['raise_'].copy()
        if not E2: dc[:,1]=0; rc_[:,1]=0
        D=lambda x: np.interp(x,dc[:,0],dc[:,1]); Rz=lambda x: np.interp(x,rc_[:,0],rc_[:,1])
        top,bot=E['top'],E['bot']; xin,xout=top[0,0],top[-1,0]
        inx=(xx>=xin)&(xx<=xout)
        Yt0=ip(top,xx); Yb0=ip(bot,xx)
        Yt=Yt0+D(xx)
        Yb=Yb0-(0 if eid=='L' else Rz(xx))
        dO0=np.where(inx,np.minimum(yy-Yt0,Yb0-yy),-9)
        dIn=np.where(inx,np.minimum(yy-Yt,Yb-yy),-9)
        covP=np.clip((dIn+0.6)*S+0.5,0,1)
        core=dIn>0.75
        # ---- upper line alpha from T5 (darkness), crisped ----
        a0=(1-ss(45,125,L)); a0=np.where(dO0>0,a0*ss(0.25,0.38,gr),a0); a0[prot]=0
        al=ss(0.32,0.68,cv2.GaussianBlur(a0,(0,0),0.7))
        lowp,_=densify(E['low'],0.05)
        dlow=cKDTree(lowp).query(np.stack([xx.ravel(),yy.ravel()],1))[0].reshape(xx.shape)
        lowzone=(dlow<2.3)&(dO0<0.1)&~prot
        lowcut=(dlow<2.1)&(dO0<-0.25)
        if eid=='L': lowcut&=~((xx>1018.5)&(yy<351.2))   # keep the closing stroke's foot
        lab,_=ndi.label((al>0.5)&~lowcut)
        ring=inx&(np.abs(yy-Yt0)<1.0)
        if eid=='L': ring|=inx&(xx>1018.5)&(np.abs(Yb0-yy)<1.0)
        keep=np.unique(lab[ring&(lab>0)]); comp=cv2.dilate(np.isin(lab,keep).astype(np.uint8),np.ones((5,5)))>0
        comp&=~lowcut
        al=al*comp
        flick=(eid=='R')&(xx>911.5)&(xx<924)&(yy>341.5)&(yy<350)&(gr>=0.3)&(L<120)
        al[(dO0>0.75)&~flick]=0
        a0c=a0*comp
        if E2:
            cs=np.zeros_like(al)
            if eid=='L': cs=((xx>1019)&(xx<1047.5)&(yy>np.minimum(Yt0,335.2)+0.9)).astype(np.float32)
            cs=cv2.GaussianBlur(cs,(0,0),1.0)
            mx=np.tile(np.arange(sw,dtype=np.float32),(sh,1)); my=(np.arange(sh,dtype=np.float32)[:,None]-(D(xx)*S).astype(np.float32))
            upper=(1-cs)*(yy<np.minimum(Yt0,Yb0)+1.0)
            up_=cv2.remap((al*upper).astype(np.float32),mx,my,cv2.INTER_LINEAR,borderValue=0)
            al=np.maximum(up_,al*(1-upper)); al[prot]=0; al[core&~flick]=0
        # ---- skin estimate from a ringing-free upscale ----
        a0s=(1-ss(45,150,Ls))
        lowdark=lowzone&(Ls<215)
        near=cv2.dilate(((a0s>0.03)&~prot|(dO0>-0.6)|lowdark).astype(np.uint8),np.ones((5,5)))>0
        known=(~near)&(~prot)
        kn=known.astype(np.float32); est=np.zeros_like(sub); filled=np.zeros((sh,sw),bool)
        for sg in (2,4,8,16,32):
            num=cv2.GaussianBlur(smooth*kn[...,None],(0,0),sg); den=cv2.GaussianBlur(kn,(0,0),sg)
            ok=(den>0.05)&~filled; est[ok]=(num/np.maximum(den,1e-4)[...,None])[ok]; filled|=ok
        repl=((a0c>0.004)|(cv2.dilate((a0c>0.02).astype(np.uint8),np.ones((9,9)))>0))&(dO0<0.0)
        repl|=lowzone&(Ls<222)|((dlow<1.6)&(dO0<0.0))
        if E2: repl|=(dO0>0)&(dIn<=0.3)&(yy>Yt)
        repl&=~prot
        imk=cv2.dilate((repl|(dO0>-0.4)|(prot&False)).astype(np.uint8),np.ones((5,5)))
        srcimg=smooth.copy()
        if eid=='R': srcimg[prot]=np.median(smooth[(Ls>190)&~prot&(imk==0)],axis=0)
        inp=cv2.inpaint((np.clip(srcimg,0,1)*255).astype(np.uint8),imk,6,cv2.INPAINT_TELEA).astype(np.float32)/255
        est=np.where(imk[...,None]>0,cv2.GaussianBlur(inp,(0,0),1.0),est)
        rs=np.clip(cv2.GaussianBlur(repl.astype(np.float32),(0,0),1.0)*1.3,0,1)*~prot
        img=mix(sub,est,rs)
        if DEBUG: Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(f'dbg_under_{variant}_{eid}.png')
        # ---- crease and warm shadow ----
        cr,ct=densify(E['crease'],0.05)
        if eid=='L': cstr=(0.30+0.55*ss(0.45,0.8,ct))*ss(0.0,0.15,ct)*(1-ss(0.9,1.0,ct))
        else: cstr=0.45*ss(0,0.3,ct)*(1-ss(0.7,1,ct))+0.1
        ca=stroke_alpha(cr,np.full(len(cr),0.8),cstr,xx,yy)
        ycr=np.interp(xx,cr[:,0],cr[:,1]); dd=ycr-yy
        wsh=ss(-0.5,1.2,dd)*(1-ss(2.0,6.5,dd))*ss(cr[0,0]+2,cr[0,0]+8,xx)*(1-ss(cr[-1,0]-8,cr[-1,0]-1,xx))*0.20
        img=mix(img,hexc('E8BBB0'),wsh*~prot)
        img=mix(img,hexc('C79A90'),ca*~prot)
        x_in,x_out=E['eye_x']; tpos=(xx-x_in)/(x_out-x_in)
        if eid=='R': tpos=1-tpos
        if E2:
            te=np.full(sw,np.nan)
            for j in range(sw):
                c_=np.nonzero(al[:,j]>0.5)[0]
                if len(c_): te[j]=ys[c_.min()]
            ok=np.isfinite(te)
            if ok.sum()>2: te=np.interp(np.arange(sw),np.nonzero(ok)[0],te[ok])
            te=ndi.uniform_filter1d(te,9)[None,:]
            span=np.clip((yy-ycr)/np.maximum(te-ycr,1),0,1.5)
            wash=ss(0.0,0.4,span)*(yy<te+1.5)*ss(0.18,0.7,tpos)*(1-ss(1.0,1.08,tpos))*0.40
            img=mix(img,hexc('B77E8C'),wash*~prot)
        sm=np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((7,3))),(0,0),2.0)-al,0,1)*0.4*(yy<Yt+0.5)
        img=mix(img,hexc('2A1414'),sm*~prot)
        # ---- sclera ----
        cx,cy,ax,by=E['iris']; pcx,pcy,pw,ph=E['pupil']
        Hc=float(ip(bot,cx)-(ip(top,cx)+D(cx)))
        dtop=yy-Yt
        scl=np.zeros_like(sub)+hexc('ECE5E4')
        scl=mix(scl,hexc('B9AEB4'),(1-ss(0,6.0,dtop))*0.95)
        scl=mix(scl,hexc('DCD2D3'),(1-ss(0,1.0,Yb-yy))*0.5)
        if E['outer'] is not None:
            ox,oy=E['outer']; scl=mix(scl,hexc('CFC4C8'),(1-ss(1.0,7.0,np.hypot(xx-ox,yy-oy)))*0.85)
        else:
            scl=mix(scl,hexc('CFC4C8'),(1-ss(0,3.0,xx-(888.3-0.26*(yy-308))))*0.85)
        ix,iy=E['inner']; scl=mix(scl,hexc('DDA19C'),(1-ss(0.9,2.8,np.hypot(xx-ix,yy-iy)))*0.95)
        # ---- iris ----
        e=np.sqrt(((xx-cx)/ax)**2+((yy-cy)/by)**2); covI=np.clip((1-e)*ax*S+0.5,0,1)
        v=np.clip((yy-Yt)/Hc,0,1.2)
        body=lerp(hexc('7A0F22'),hexc('8E1A30'),ss(0.4,0.8,v)[...,None])
        shc=lerp(hexc('2A050B'),hexc('5A0C1A'),np.clip(v/0.42,0,1)[...,None])
        col=lerp(shc,body,ss(0.36,0.56,v)[...,None])
        hw=np.clip(1-((xx-cx)/(ax*0.88))**2,0,1)**0.6
        pool=lerp(hexc('B0263E'),hexc('C9384E'),ss(0.84,1.0,v)[...,None])
        col=mix(col,pool,ss(0.66,0.95,v)*hw*(1-ss(0.82,0.9,e))*(0.6+0.4*ss(0.3,0.7,e)))
        th=np.arctan2(yy-pcy,xx-pcx); rp=np.hypot(xx-pcx,(yy-pcy)/1.06); rc=7.9
        for k in range(18):
            tk=2*np.pi*k/18+rng.uniform(-0.1,0.1); wk=rng.uniform(0.45,0.75); ek=rng.uniform(0.76,0.9); ok_=rng.uniform(0.28,0.42)
            ad=np.abs(np.angle(np.exp(1j*(th-tk))))*rp
            c=np.clip((wk/2-ad)*S+0.5,0,1)*ss(rc*1.0,rc*1.3,rp)*(1-ss(ek-0.1,ek,e))*(0.4+0.6*ss(0.15,0.5,v))*ok_
            col=mix(col,hexc('A51E35') if k%2==0 else hexc('5A0A18'),c)
        col=mix(col,lerp(hexc('4A0A14'),hexc('3A0610'),ss(0.93,1.0,e)[...,None]),ss(0.80,0.90,e))
        p1,p2=rng.uniform(0,6.28,2)
        nz=0.6*np.sin(7*th+p1)+0.4*np.sin(12*th+p2)
        dcl=np.abs(rp-rc*(1+0.035*nz)); low=np.sin(th)
        gap=ss(-0.8,-0.5,np.sin(4*th+p2))
        ca2=np.clip((0.45-dcl)*S+0.5,0,1)*gap*(0.35+0.5*ss(-0.3,0.8,low))*(0.3+0.7*ss(0.25,0.55,v))
        col=mix(col,lerp(hexc('C2404F'),hexc('D04A5C'),ss(0,1,low)[...,None]),ca2)
        for ang,rad,cc in [(0.45,1.30,'E06A72'),(1.25,1.36,'E06A72'),(2.3,1.30,'D9603F'),(2.9,1.40,'E06A72')]:
            fx=pcx+np.cos(ang)*rc*rad; fy=pcy+np.sin(ang)*rc*rad*1.06
            col=mix(col,hexc(cc),np.clip((0.5-np.hypot(xx-fx,yy-fy))*S+0.5,0,1)*0.8)
        if eid=='R': col=col*0.88   # his right eye sits in the fringe's shadow (darker in T5 too)
        pe=np.sqrt(((xx-pcx)/pw)**2+((yy-pcy)/ph)**2)
        col=mix(col,hexc('3A0610'),(1-ss(1.0,1.0+1.0/pw,pe))*0.85*(pe>0.9))
        col=mix(col,hexc('12020A'),np.clip((1-pe)*pw*S+0.5,0,1))
        mcx,mcy=E['catch1']; mcy=mcy+D(mcx); hx,hy=2.8,2.3
        f=(np.abs((xx-mcx)/hx)**3+np.abs((yy-mcy)/hy)**3)**(1/3)-1
        c2x,c2y=E['catch2']; s2=np.hypot(xx-c2x,(yy-c2y)*1.15)
        col=mix(col,hexc('F2B8C0'),(1-ss(0.9,2.1,s2))*0.66)
        col=mix(col,hexc('FFF6F4'),np.clip(-f*hy*S+0.5,0,1))
        inter=scl*(1-covI[...,None])+col*covI[...,None]
        img=mix(img,inter,covP*~prot)
        # ---- lower lash line: thin, broken, on T5's path, hugging the opening ----
        x_in,x_out=E['eye_x']
        if eid=='L':
            xl=np.arange(988.0,1035.6,0.05)
            yib=np.interp(np.minimum(xl,1017),bot[:,0],bot[:,1])+0.6
            yl=yib+(np.interp(xl,lowp[:,0],lowp[:,1])-yib)*ss(1012,1024,xl)
            tl=(xl-x_in)/(x_out-x_in)
        else:
            xl=np.arange(876.0,918.0,0.05); yl=np.interp(xl,bot[:,0],bot[:,1])+0.6
            tl=1-(xl-x_in)/(x_out-x_in)
        yl=yl-np.interp(xl,rc_[:,0],rc_[:,1])
        lp=np.stack([xl,yl],1); tlp=(xl-xl[0])/(xl[-1]-xl[0])
        lw_=1.05+0.45*ss(0.62,0.9,tl)
        brk=np.ones(len(xl))
        for c0,hw_ in (([0.36,0.011],[0.62,0.009]) if eid=='L' else ([0.52,0.016],)):
            brk*=ss(0,0.006,np.abs(tlp-c0)-hw_)
        la=brk*(0.82+0.18*ss(0.62,0.9,tl))*ss(0,0.05,tlp)*(1-ss(0.95,1.0,tlp))
        aL=stroke_alpha(lp,lw_,la,xx,yy)
        wl=(yy>Yb-0.85)&(yy<Yb+0.1)
        wla=wl*ss(0.0,0.07,tpos)*(1-ss(0.58,0.68,tpos))*0.42*(covI<0.5)*(covP>0.5)
        img=mix(img,hexc('F3C9C6'),wla*~prot)
        img=mix(img,hexc('4A2A2A'),aL*~prot)
        ylp=np.interp(xx,xl,yl)
        if E2:
            ub=(yy>ylp+0.5)&(yy<ylp+2.8)&(xx>xl[0])&(xx<xl[-1]+1)
            img=mix(img,hexc('B77E8C'),ub*ss(0.62,0.8,tpos)*0.15*(1-ss(0.6,2.8,yy-ylp))*~prot)
        gx,gy=(ix+1.6,iy+0.4) if eid=='L' else (ix-1.6,iy+0.3)
        img=mix(img,hexc('FFFFFF'),np.clip((0.6-np.hypot(xx-gx,yy-gy))*S+0.5,0,1)*0.85*~prot)
        lows=[(1022,2.0),(1026.5,2.5),(1030.5,2.9),(1034,3.2)] if eid=='L' else [(880.5,2.6),(884.5,2.3),(888.5,2.0)]
        for bx,ln in lows:
            by_=np.interp(bx,xl,yl); b0=np.array([bx,by_+0.3]); dv=np.array([0.5 if eid=='L' else -0.5,0.87])
            pts=bez(b0,b0+dv*ln*0.5,b0+dv*ln+np.array([dv[0]*0.5,-0.15]))
            img=mix(img,hexc('4A2A2A'),stroke_alpha(pts,np.linspace(0.75,0.05,len(pts)),np.full(len(pts),0.85),xx,yy)*~prot)
        # ---- upper stroke on top ----
        img=mix(img,LINE,al)
        # ---- upper lashes ----
        topedge=np.full(sw,np.nan)
        for j in range(sw):
            c_=np.nonzero(al[:,j]>0.5)[0]
            if len(c_): topedge[j]=ys[c_.min()]
        def tat(x): return topedge[int(np.clip(round((x-xs[0])*S),0,sw-1))]
        ext=1.6 if E2 else 0.0
        if eid=='L':
            cl=[(1031.5,4.6,0.45),(1037,5.4,0.62),(1042.5,6.2,0.80),(1048,6.9,0.98)]
            serr=np.arange(1001,1028,2.3); sd_=1
        else:
            cl=[(890.0,4.4,-0.5),(885.6,5.2,-0.7),(881.4,6.0,-0.9)]
            serr=np.arange(892.5,902,2.3); sd_=-1
        lsh=np.zeros((sh,sw),np.float32)
        for n_,(bx,ln,dx) in enumerate(cl):
            ty=tat(bx)
            if not np.isfinite(ty): continue
            ln=ln+ext*(0.5 if n_==0 else 1.0)
            dv=np.array([dx,-1.0]); dv/=np.linalg.norm(dv); b0=np.array([bx,ty+0.7])
            pts=bez(b0,b0+dv*ln*0.55,b0+dv*ln+np.array([np.sign(dx)*0.8,0.5]))
            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(1.35,0.05,len(pts)),np.ones(len(pts)),xx,yy))
        for k,bx in enumerate(serr):
            ty=tat(bx)
            if not np.isfinite(ty): continue
            hg=0.45+0.35*((k*37)%5)/4
            pts,_=densify(np.array([[bx,ty+0.4],[bx+0.3*sd_,ty-hg]]),0.03)
            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(0.75,0.05,len(pts)),np.ones(len(pts)),xx,yy))
        lsh[prot]=0; img=mix(img,LINE,lsh)
        if E2 and eid=='L':
            poly=np.array([[1040.0,334.6],[1049.0,333.0],[1055.8,331.9],[1058.4,330.9],[1052.5,334.0],[1047.0,335.9],[1043.0,337.4]])
            pp=(poly-[xs[0],ys[0]])*S+0.5
            m=np.zeros((sh*4,sw*4),np.uint8)
            cv2.fillPoly(m,[np.round(pp*4*16).astype(np.int32)],255,cv2.LINE_AA,shift=4)
            wing=cv2.resize(m.astype(np.float32)/255,(sw,sh),interpolation=cv2.INTER_AREA)
            img=mix(img,LINE,wing*~prot)
        if E2 and eid=='R':
            r0=int(round((334.6-ys[0])*S))
            for j in range(sw):
                if 902.5<xs[j]<912.5 and L[r0,j]<90:
                    lim=np.nonzero(al[r0:,j]>0.5)[0]
                    if len(lim): img[r0:r0+lim[0]+2,j]=sub[r0,j]
        img[prot]=sub[prot]
        out4[Y0:Y1,X0:X1]=img; chg[Y0:Y1,X0:X1]=np.abs(img-sub).max(-1)
        geo[eid]=dict(delta_max=float(dc[:,1].max()),raise_max=float(rc_[:,1].max()))
    return out4,chg,geo

def finish(variant):
    out4,chg,geo=render(variant)
    xs=OX+(np.arange(w)+0.5)/S-0.5; ys=OY+(np.arange(h)+0.5)/S-0.5; XX,YY=np.meshgrid(xs,ys)
    L4=(0.3*H4[...,0]+0.59*H4[...,1]+0.11*H4[...,2])*255; hair4=hair_R(XX,YY,L4)&(XX<940)
    m4=cv2.GaussianBlur(cv2.dilate((chg>1/255).astype(np.float32),np.ones((7,7))),(0,0),1.5); m4=np.clip(m4*1.5,0,1); m4[hair4]=0
    res4=H4*(1-m4[...,None])+out4*m4[...,None]
    Image.fromarray((np.clip(res4,0,1)*255+0.5).astype(np.uint8)).save(f'work_{variant}_head4x.png')
    small=cv2.resize(out4,(w//S,h//S),interpolation=cv2.INTER_AREA)
    m1=cv2.resize((chg>1/255).astype(np.float32),(w//S,h//S),interpolation=cv2.INTER_AREA)
    m1=(m1>0.02).astype(np.float32); m1=cv2.dilate(m1,np.ones((3,3))); m1=np.clip(cv2.GaussianBlur(m1,(0,0),0.6)*1.5,0,1)
    X1,Y1=np.meshgrid(OX+np.arange(w//S),OY+np.arange(h//S))
    inbox=np.zeros_like(m1,bool)
    for E in EYES.values():
        a,b,c,d=E['box']; inbox|=(X1>=a)&(X1<=b)&(Y1>=c)&(Y1<=d)
    t1=T5[OY:OY+h//S,OX:OX+w//S]; L1=(0.3*t1[...,0]+0.59*t1[...,1]+0.11*t1[...,2])*255
    m1*=inbox; m1[hair_R(X1,Y1,L1)&(X1<940)]=0; m1[(X1>1058)&(Y1<346)&(X1<1070)]=0
    full=T5.copy(); reg=full[OY:OY+h//S,OX:OX+w//S]
    full[OY:OY+h//S,OX:OX+w//S]=reg*(1-m1[...,None])+small*m1[...,None]
    Image.fromarray((np.clip(full,0,1)*255+0.5).astype(np.uint8)).save(f'work_{variant}_full.png')
    np.save(f'work_{variant}_m1.npy',m1); json.dump(geo,open(f'work_{variant}_geo.json','w'),indent=1)
    print(variant,'mask px',int((m1>0).sum()),'px differing from T5:',int((np.abs(full-T5).max(-1)>0.5/255).sum()))
if __name__=='__main__':
    for v in [a for a in sys.argv[1:] if not a.startswith('--')]: finish(v)
