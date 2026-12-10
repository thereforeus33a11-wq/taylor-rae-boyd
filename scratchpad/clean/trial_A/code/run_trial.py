import sys, os, json, time, glob
import onnxruntime as ort, numpy as np, cv2
from PIL import Image
ort.set_default_logger_severity(3)
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
T=S+'/trial_A'
MODELS={'cugan':'cugan_pro_conservative_2x.onnx','w2xswin':'w2x_swin_art_2x.onnx'}
SESS={}
def run(mf,x8,P=32):
    if mf not in SESS:
        so=ort.SessionOptions(); so.intra_op_num_threads=4
        SESS[mf]=ort.InferenceSession(S+'/models/'+mf,so,providers=['CPUExecutionProvider'])
    s=SESS[mf]; inp=s.get_inputs()
    x=x8.astype(np.float32)/255.; H,W=x.shape[:2]
    eh=(-(H+2*P))%4; ew=(-(W+2*P))%4
    xp=np.pad(x,((P,P+eh),(P,P+ew),(0,0)),mode='reflect'); Hp,Wp=xp.shape[:2]
    feed={inp[0].name:xp.transpose(2,0,1)[None]}
    if len(inp)>1: feed[inp[1].name]=np.array(1.0,np.float32)
    t0=time.time(); y=s.run(None,feed)[0][0].transpose(1,2,0); dt=time.time()-t0
    oy=(2*Hp-y.shape[0])//2; ox=(2*Wp-y.shape[1])//2
    y=y[2*P-oy:2*P-oy+2*H, 2*P-ox:2*P-ox+2*W]
    if y.max()<=1.5: y=y*255
    return np.clip(y+0.5,0,255).astype(np.uint8),dt,(oy,ox)
if __name__=='__main__':
    crops=sorted(glob.glob(S+'/crops/c*.png')); tim={}
    for tag,mf in MODELS.items():
        os.makedirs(f'{T}/{tag}',exist_ok=True)
        for c in crops:
            n=os.path.basename(c)[:-4]
            a=np.asarray(Image.open(c).convert('RGB'))
            y,dt,off=run(mf,a)
            assert y.shape[:2]==(2*a.shape[0],2*a.shape[1])
            Image.fromarray(y).save(f'{T}/{tag}/{n}_2x.png')
            d=cv2.resize(y,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
            Image.fromarray(d).save(f'{T}/{tag}/{n}_1x.png')
            # alignment check: phase correlation of 1x downscale vs input
            g0=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float64); g1=cv2.cvtColor(d,cv2.COLOR_RGB2GRAY).astype(np.float64)
            sh,_=cv2.phaseCorrelate(g0,g1)
            tim[f'{tag}/{n}']=dict(seconds=round(dt,2),in_size=[a.shape[1],a.shape[0]],out_border=off,shift_1x_px=[round(sh[0],3),round(sh[1],3)])
            print(tag,n,tim[f'{tag}/{n}'],flush=True)
    json.dump(tim,open(T+'/timing.json','w'),indent=1)
