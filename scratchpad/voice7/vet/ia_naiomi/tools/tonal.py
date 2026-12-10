import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
N=2048; H=256; win=np.hanning(N)
def persist(a,b):
    seg=x[int(a*sr):int(b*sr)]
    fr=np.lib.stride_tricks.sliding_window_view(seg,N)[::H]*win
    S=np.abs(np.fft.rfft(fr,axis=1)); S=20*np.log10(S+1e-9)
    lo,hi=int(80*N/sr),int(4000*N/sr); S=S[:,lo:hi]
    pk=(S[:,1:-1]>S[:,:-2])&(S[:,1:-1]>S[:,2:])&(S[:,1:-1]>S.max(1,keepdims=True)-35)
    L=int(0.6*sr/H)  # 0.6 s persistence
    run=np.zeros(pk.shape[1]); cnt=0
    longest=np.zeros(pk.shape[1])
    for i in range(pk.shape[0]):
        p=pk[i]|np.roll(pk[i],1)|np.roll(pk[i],-1)
        run=np.where(p,run+1,0); longest=np.maximum(longest,run)
    return int((longest>=L).sum()), float(longest.max()*H/sr)
for a,b in [(0,15),(15,30),(30,45),(45,60),(85.7,99.7),(207.2,221.2),(310.7,324.7),(486.2,500.2),(636,642),(642,652),(652.7,666.7),(884.45,898.45),(940,955)]:
    n,m=persist(a,b); print(f'{a:7.1f}-{b:7.1f}s  bins with >=0.6s steady tone: {n:4d}   longest steady tone: {m:5.2f}s')
