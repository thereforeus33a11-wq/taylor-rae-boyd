import onnxruntime as ort, numpy as np, time, sys, json
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
M=S+'/clean/models/'
def run(name, img, scale_out=2, P=32):
    so=ort.SessionOptions(); so.intra_op_num_threads=4
    s=ort.InferenceSession(M+name,so,providers=['CPUExecutionProvider'])
    inp=s.get_inputs()
    x=np.asarray(img).astype(np.float32)/255.
    H,W=x.shape[:2]
    for extra in range(0,64):
        Hp,Wp=H+2*P+extra,W+2*P+extra
        xp=np.pad(x,((P,P+extra),(P,P+extra),(0,0)),mode='reflect')
        t=xp.transpose(2,0,1)[None]
        if 'fp16' in name: t=t.astype(np.float16)
        feed={inp[0].name:t}
        if len(inp)>1: feed[inp[1].name]=np.array(1.0,np.float32)
        try:
            t0=time.time(); y=s.run(None,feed)[0]; dt=time.time()-t0; break
        except Exception as e:
            err=str(e)[:200]; continue
    else:
        raise RuntimeError(err)
    y=y[0].astype(np.float32).transpose(1,2,0)
    sc=round(y.shape[1]/(Wp)) if y.shape[1]>=Wp*1.5 else None
    # estimate model scale from dims
    for scl in (4,2,1):
        if abs(y.shape[0]-scl*Hp)<=scl*40: break
    off=(scl*Hp - y.shape[0])//2 if y.shape[0]<scl*Hp else 0
    y0=scl*P-off
    out=y[y0:y0+scl*H, y0:y0+scl*W]
    out=np.clip((out if out.max()>2 else out*255)+0.5,0,255).astype(np.uint8)
    im=Image.fromarray(out)
    if scl!=scale_out: im=im.resize((W*scale_out,H*scale_out),Image.LANCZOS)
    return im,dt,scl,extra
if __name__=='__main__':
    img=Image.open(sys.argv[1]).convert('RGB'); outdir=sys.argv[2]
    res={}
    for name in sys.argv[3:]:
        try:
            im,dt,scl,extra=run(name,img); im.save(outdir+'/'+name.replace('.onnx','.png'))
            res[name]=dict(seconds=round(dt,1),native_scale=scl,pad_extra=extra); print(name,res[name],flush=True)
        except Exception as e:
            res[name]=dict(error=str(e)[:300]); print(name,'ERR',str(e)[:300],flush=True)
    json.dump(res,open(outdir+'/timing.json','w'),indent=1)
