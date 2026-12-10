# Geometry for MOUTH_SPEC (MA and MB). Import-safe; prints tables when run.
import json, numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
_m=json.load(open(os.path.join(HERE,'..','measure','measure.json')))
_lp={int(k):v['y'] for k,v in _m['line_path'].items()}
XL,XR=912.5,990.5           # corner tips (T5)
XC=950.0                    # mouth centre / cupid dip
SLOPE=-0.087                # eye axis (head roll)
from scipy.ndimage import gaussian_filter1d
_xs=np.array(sorted(_lp)); _ys=np.array([_lp[k] for k in _xs])
# over the right fang the detector catches the fang walls: the line there is the row-431/432 stroke
_ys=np.where((_xs>=971)&(_xs<=989),431.6,_ys)
_ys=gaussian_filter1d(_ys,1.5,mode='nearest')
def yA(x):
    xs=_xs; ys=_ys
    # bridge the centre break 937-946 with a smooth line between 936 and 947
    return float(np.interp(x,xs,ys))
def ylev(x): return 433.9+SLOPE*(x-XC)
def ss(t):
    t=np.clip(t,0,1); return t*t*(3-2*t)
# --- MA lip heights
def hu(x):   # upper lip height (px above line centre)
    if x<=XC: t=(XC-x)/(XC-XL)
    else: t=(x-XC)/(XR-XC)
    base=0.8+3.6*np.cos(np.clip(t,0,1)*np.pi/2)**0.9
    bow=0.55*np.exp(-((x-944.5)/2.2)**2)+0.55*np.exp(-((x-955.5)/2.4)**2)-0.45*np.exp(-((x-950)/1.6)**2)
    return base+bow
def hd(x):   # lower lip height below line centre
    if x<=XC: t=(XC-x)/(XC-XL)
    else: t=(x-XC)/(XR-XC)
    return 11.2*max(0.0,1-t*t)**0.8
# --- MB path
TR_CORNER_Y=438.0   # his right corner: ~0.9 px below level (reads flat)
XT=float(os.environ.get('MB_XT',910.0))   # MB his-right corner tip (tail 912.5 -> XT)
def dR(x):  # his-right half vertical offset (old x == new x; no horizontal remap)
    if x>=946: return 0.0
    tgt=ylev(x)+0.9*(946-x)/33.5
    b=1.0 if x<=934 else 1-ss((x-934)/12)
    return b*(tgt-yA(max(x,XL)))
RISE_IN=float(os.environ.get('MB_RIN',1.7))   # rise 955->970 (before the fang)
RISE_FANG=float(os.environ.get('MB_RF',1.9)) # extra rise across the fang 970->990.5
FLICK=float(os.environ.get('MB_FL',5.0))     # flick 990.5->XE (new stroke past the old corner)
XE=float(os.environ.get('MB_XE',995.5))      # MB his-left corner tip
def dL(x):
    if x<=955: return 0.0
    if x<=970: return -RISE_IN*ss((x-955)/15)
    if x<=XR: return -RISE_IN-RISE_FANG*((x-970)/(XR-970))**1.2
    t=min((x-XR)/(XE-XR),1.0)
    return -RISE_IN-RISE_FANG-FLICK*(t**1.25)
def delta(x):   # MB vertical displacement of the lip (and fang columns) at column x
    if x<=955: return dR(x)
    return dL(x)
def yB(x):
    if x<XL:   # tail 912.5 -> XT, follows level
        return yA(XL)+dR(XL)+0.087*(XL-x)*0+0.0
    if x>XR:
        return yA(XR)+dL(x)
    return yA(x)+delta(x)
if __name__=='__main__':
    print('x   yA     ylev   hu    hd   | MB yB   d')
    for x in list(range(913,991,3))+[990]:
        print('%d %.2f %.2f %.2f %.2f | %.2f %+.2f'%(x,yA(x),ylev(x),hu(x),hd(x),yB(x),yB(x)-yA(x)))
    for xn in [991,992,993,994,995,XE]:
        print('MB flick x %.1f yB %.2f (level %.2f -> %.2f above level)'%(xn,yB(xn),ylev(xn),ylev(xn)-yB(xn)))
    print('MB his-right corner tip (%.1f, %.2f), level there %.2f'%(XT,yB(XT),ylev(XT)))
    print('MB fang shear: left', ' '.join('%d:%+.2f'%(x,delta(x)) for x in range(913,935,3)), '| right',' '.join('%d:%+.2f'%(x,delta(x)) for x in range(969,991,3)))
