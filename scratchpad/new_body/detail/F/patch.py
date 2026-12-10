import re,sys
p='code/render2.py'; s=open(p).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old)); s=s.replace(old,new)
# --- E2 wash: smooth vertical ramp that fades before the crease, horizontal fade before the sideburn, blurred edges
rep("""            span=np.clip((yy-ycr)/np.maximum(te-ycr,1),0,1.5)
            wash=ss(0.0,0.4,span)*(yy<te+1.5)*ss(0.18,0.7,tpos)*(1-ss(1.0,1.08,tpos))*0.40
            img=mix(img,hexc('B77E8C'),wash*~prot)""",
"""            span=np.clip((yy-ycr)/np.maximum(te-ycr,4.0),-1,1.5)
            hf=ss(0.18,0.7,tpos)*((1-ss(1041.0,1052.0,xx)) if eid=='L' else (1-ss(1.0,1.08,tpos)))
            wash=ss(0.12,0.75,span)*(1-ss(te+0.5,te+2.0,yy))*hf*0.40
            wash=cv2.GaussianBlur(wash.astype(np.float32),(0,0),4.5)
            img=mix(img,hexc('B77E8C'),wash*~prot)""")
# --- halo: soft dark falloff outside the crisp upper stroke (like T5's soft fringe), no pale band
rep("""        sm=np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((7,3))),(0,0),2.0)-al,0,1)*0.4*(yy<Yt+0.5)""",
"""        sm=np.clip(cv2.GaussianBlur(al,(0,0),3.0)*1.25-al,0,1)*0.80*(yy<Yt+0.5)""")
# --- R: band bottom (T5's near-black lid shadow over the top of the iris), iris shading starts below it
rep("""        Hc=float(ip(bot,cx)-(ip(top,cx)+D(cx)))
        dtop=yy-Yt""",
"""        Hc=float(ip(bot,cx)-(ip(top,cx)+D(cx)))
        Ytb=Yt
        if eid=='R':
            bbx=np.array([882,883,884,886,888,894,895,896,897,900,902,905,909,912,914,916,918],float)
            bby=np.array([348.5,346.5,343.6,342.6,341.6,341.6,343.0,342.4,341.6,341.6,341.0,340.6,340.4,341.6,342.6,343.4,344.0])
            bby=np.convolve(np.pad(bby,1,mode='edge'),[0.25,0.5,0.25],'valid')
            bbv=np.where((xx>=882)&(xx<=918),np.interp(xx,bbx,bby),-1e9)
            Ytb=np.maximum(Yt0,bbv)+D(xx)
            Hc=float(ip(bot,cx)-(max(ip(top,cx),np.interp(cx,bbx,bby))+D(cx)))
        dtop=yy-Yt""")
rep("""        v=np.clip((yy-Yt)/Hc,0,1.2)""","""        v=np.clip((yy-Ytb)/Hc,0,1.2)""")
# --- fibres: fine soft radial strokes instead of hard crack-like spokes
rep("""        for k in range(18):
            tk=2*np.pi*k/18+rng.uniform(-0.1,0.1); wk=rng.uniform(0.45,0.75); ek=rng.uniform(0.76,0.9); ok_=rng.uniform(0.28,0.42)
            ad=np.abs(np.angle(np.exp(1j*(th-tk))))*rp
            c=np.clip((wk/2-ad)*S+0.5,0,1)*ss(rc*1.0,rc*1.3,rp)*(1-ss(ek-0.1,ek,e))*(0.4+0.6*ss(0.15,0.5,v))*ok_
            col=mix(col,hexc('A51E35') if k%2==0 else hexc('5A0A18'),c)""",
"""        frng=np.random.default_rng(23 if eid=='L' else 29); NF=28
        for k in range(NF):
            tk=2*np.pi*k/NF+frng.uniform(-0.08,0.08); wk=frng.uniform(0.30,0.50); ek=frng.uniform(0.70,0.90); ok_=frng.uniform(0.14,0.28)
            r0=rc*frng.uniform(1.02,1.30); cur=frng.uniform(-0.012,0.012)
            ad=np.abs(np.angle(np.exp(1j*(th-tk-cur*(rp-rc)))))*rp
            c=np.exp(-(ad/(0.5*wk))**2)*ss(r0,r0+1.6,rp)*(1-ss(ek-0.16,ek,e))*(0.4+0.6*ss(0.15,0.5,v))*ok_
            col=mix(col,hexc('A51E35') if frng.random()<0.55 else hexc('5A0A18'),c)""")
# --- collarette: soft, continuous-ish ring with gentle breaks (no hard-ended crack segments)
rep("""        gap=ss(-0.8,-0.5,np.sin(4*th+p2))
        ca2=np.clip((0.45-dcl)*S+0.5,0,1)*gap*(0.35+0.5*ss(-0.3,0.8,low))*(0.3+0.7*ss(0.25,0.55,v))""",
"""        gap=0.45+0.55*ss(-0.9,0.2,np.sin(3*th+p2)+0.4*np.sin(5*th+p1))
        ca2=np.exp(-(dcl/0.42)**2)*gap*(0.30+0.40*ss(-0.3,0.8,low))*(0.3+0.7*ss(0.25,0.55,v))""")
# --- R: sclera = T5's own shaded pixels (no flat white), band over the top of the iris
rep("""        inter=scl*(1-covI[...,None])+col*covI[...,None]
        img=mix(img,inter,covP*~prot)""",
"""        if eid=='R': scl=sub.copy()
        inter=scl*(1-covI[...,None])+col*covI[...,None]
        img=mix(img,inter,covP*~prot)
        if eid=='R':
            bandc=lerp(hexc('0C0100'),hexc('1E080B'),ss(Ytb-4.0,Ytb,yy)[...,None])
            ba=(1-ss(Ytb-0.45,Ytb+0.65,yy))*ss(Yt0-1.2,Yt0-0.2,yy)*(xx>=881)
            img=mix(img,bandc,ba*~prot)""")
# --- lower lid line: smooth path, irregular broken segments, varying weight; soft irregular flicks
rep("""        lw_=1.05+0.45*ss(0.62,0.9,tl)
        brk=np.ones(len(xl))
        for c0,hw_ in (([0.36,0.011],[0.62,0.009]) if eid=='L' else ([0.52,0.016],)):
            brk*=ss(0,0.006,np.abs(tlp-c0)-hw_)
        la=brk*(0.82+0.18*ss(0.62,0.9,tl))*ss(0,0.05,tlp)*(1-ss(0.95,1.0,tlp))""",
"""        yl=ndi.gaussian_filter1d(yl,40,mode='nearest')
        lr=np.random.default_rng(41 if eid=='L' else 43); sx=xl-xl[0]
        brk=np.zeros(len(xl)); pos=lr.uniform(0.0,1.2)
        while pos<sx[-1]:
            sl=lr.uniform(2.2,7.5); lv=lr.uniform(0.62,0.98)
            brk=np.maximum(brk,ss(pos,pos+lr.uniform(0.5,1.1),sx)*(1-ss(pos+sl-lr.uniform(0.5,1.1),pos+sl,sx))*lv)
            pos+=sl+lr.uniform(0.45,1.5)
        def lfn(n,amp,seed):
            g=np.random.default_rng(seed).normal(0,1,n); g=ndi.gaussian_filter1d(g,60); return amp*g/max(np.abs(g).max(),1e-6)
        yl=yl+lfn(len(xl),0.18,7 if eid=='L' else 8)
        lw_=(1.0+0.5*ss(0.62,0.9,tl))*(1+lfn(len(xl),0.22,9 if eid=='L' else 10))
        la=brk*(0.80+0.20*ss(0.62,0.9,tl))*ss(0,0.05,tlp)*(1-ss(0.95,1.0,tlp))""")
rep("""        lw_=1.05+0.45*ss(0.62,0.9,tl)""","""        pass""",0) if False else None
rep("""            ub=(yy>ylp+0.5)&(yy<ylp+2.8)&(xx>xl[0])&(xx<xl[-1]+1)
            img=mix(img,hexc('B77E8C'),ub*ss(0.62,0.8,tpos)*0.15*(1-ss(0.6,2.8,yy-ylp))*~prot)""",
"""            ub=ss(ylp+0.2,ylp+0.9,yy)*(1-ss(ylp+1.2,ylp+3.0,yy))*ss(xl[0],xl[0]+3,xx)*(1-ss(xl[-1]-2,xl[-1]+1,xx))
            ub=cv2.GaussianBlur((ub*ss(0.62,0.8,tpos)*0.15).astype(np.float32),(0,0),2.5)
            img=mix(img,hexc('B77E8C'),ub*~prot)""")
rep("""        lows=[(1022,2.0),(1026.5,2.5),(1030.5,2.9),(1034,3.2)] if eid=='L' else [(880.5,2.6),(884.5,2.3),(888.5,2.0)]
        for bx,ln in lows:
            by_=np.interp(bx,xl,yl); b0=np.array([bx,by_+0.3]); dv=np.array([0.5 if eid=='L' else -0.5,0.87])
            pts=bez(b0,b0+dv*ln*0.5,b0+dv*ln+np.array([dv[0]*0.5,-0.15]))
            img=mix(img,hexc('4A2A2A'),stroke_alpha(pts,np.linspace(0.75,0.05,len(pts)),np.full(len(pts),0.85),xx,yy)*~prot)""",
"""        lows=[(1023.6,1.3,0.30,0.50),(1029.3,2.3,0.62,0.62),(1033.0,1.7,0.85,0.55)] if eid=='L' else [(887.1,1.5,-0.35,0.45),(882.6,2.1,-0.7,0.55)]
        for bx,ln,dx_,aa in lows:
            by_=np.interp(bx,xl,yl); b0=np.array([bx,by_+0.2]); dv=np.array([dx_,0.9]); dv/=np.linalg.norm(dv)
            pts=bez(b0,b0+dv*ln*0.5+np.array([0,0.1]),b0+dv*ln+np.array([dv[0]*0.6,-0.25]))
            img=mix(img,hexc('4A2A2A'),stroke_alpha(pts,np.linspace(0.85,0.02,len(pts)),np.full(len(pts),aa),xx,yy)*~prot)""")
# --- upper lashes: irregular clumps (spacing, length, angle, a twin), irregular serrations
rep("""        if eid=='L':
            cl=[(1031.5,4.6,0.45),(1037,5.4,0.62),(1042.5,6.2,0.80),(1048,6.9,0.98)]
            serr=np.arange(1001,1028,2.3); sd_=1
        else:
            cl=[(890.0,4.4,-0.5),(885.6,5.2,-0.7),(881.4,6.0,-0.9)]
            serr=np.arange(892.5,902,2.3); sd_=-1""",
"""        sr=np.random.default_rng(57 if eid=='L' else 59)
        if eid=='L':
            cl=[(1030.4,4.3,0.38,1.25),(1035.6,5.7,0.60,1.40),(1040.9,6.4,0.74,1.35),(1042.3,4.6,0.95,1.05),(1048.4,7.0,1.00,1.45)]
            sa,sb,sd_=1000.5,1027.5,1
        else:
            cl=[(890.4,4.0,-0.45,1.25),(886.8,5.4,-0.66,1.40),(885.5,3.7,-0.95,1.0),(881.3,6.1,-0.92,1.40)]
            sa,sb,sd_=892.0,902.0,-1
        serr=[]; q=sa+sr.uniform(0,1.2)
        while q<sb:
            if sr.random()>0.22: serr.append((q,sr.uniform(0.25,0.95),sr.uniform(-0.15,0.45),sr.uniform(0.5,0.85)))
            q+=sr.uniform(1.2,3.6)""")
rep("""        for n_,(bx,ln,dx) in enumerate(cl):""","""        for n_,(bx,ln,dx,bw) in enumerate(cl):""")
rep("""            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(1.35,0.05,len(pts)),np.ones(len(pts)),xx,yy))
        for k,bx in enumerate(serr):
            ty=tat(bx)
            if not np.isfinite(ty): continue
            hg=0.45+0.35*((k*37)%5)/4
            pts,_=densify(np.array([[bx,ty+0.4],[bx+0.3*sd_,ty-hg]]),0.03)
            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(0.75,0.05,len(pts)),np.ones(len(pts)),xx,yy))""",
"""            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(bw,0.05,len(pts)),np.ones(len(pts)),xx,yy))
        for bx,hg,sl_,bw in serr:
            ty=tat(bx)
            if not np.isfinite(ty): continue
            pts,_=densify(np.array([[bx,ty+0.4],[bx+sl_*sd_,ty-hg]]),0.03)
            lsh=np.maximum(lsh,stroke_alpha(pts,np.linspace(bw,0.05,len(pts)),np.ones(len(pts)),xx,yy))""")
# --- R: blend the outer end (under the lock) back into T5's shaded transition
rep("""        img[prot]=sub[prot]
        out4[Y0:Y1,X0:X1]=img""",
"""        if eid=='R':
            wR=np.where(yy>Yt0-1.0,ss(879.5,887.5,xx),1.0).astype(np.float32)
            wR=cv2.GaussianBlur(wR,(0,0),2.0); img=mix(sub,img,wR)
        img[prot]=sub[prot]
        out4[Y0:Y1,X0:X1]=img""")
open(p,'w').write(s); print('ok')
