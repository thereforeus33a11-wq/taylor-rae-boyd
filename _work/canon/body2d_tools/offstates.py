import json, numpy as np, os
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d'
V=S+'/verify_art'
lj=json.load(open(S+'/layers/layers.json'))
mg=json.load(open(S+'/under/final/merge.json'))
files={}
for p in lj['parts']:
    if p.get('file'): files[p['name']]=S+'/layers/'+p['file']
for f in os.listdir(S+'/under/final/layers'):
    if f.endswith('.png'): files[f[3:-4]]=S+'/under/final/layers/'+f
for k,v in mg['under'].items(): files[k]=S+'/under/'+v['file']
order=lj['order']
cache={}
def L(n):
    if n not in cache: cache[n]=np.array(Image.open(files[n]).convert('RGBA')).astype(np.float64)
    return cache[n]
def comp(parts):
    c=np.zeros((2496,1664,3))+np.array(lj['bg'],float)
    for n in order:
        if n in parts and n in files:
            p=L(n); a=p[...,3:4]/255; c=p[...,:3]*a+c*(1-a)
    return np.clip(np.round(c),0,255).astype(np.uint8)
dressed=['hair_back','skin_head','skin_neck','skin_upper','skin_mid','skin_rips','jeans','tee','tee_print','boots_R','boots_L','gloves_R','gloves_L','nails_R','nails_L','choker','p_helix_L','p_midhoop_L','p_lobe_L','p_rim_R','p_lobe_R','p_navel_skull','hair_front','hair_strand','p_septum','p_brow','p_vamp_R','p_vamp_L']
if __name__=='__main__':
    print({k:os.path.relpath(v,S) for k,v in files.items() if k in ('boots_R','jeans','skin_head','hair_front')})
    ref=np.array(Image.open('/home/user/kyoko-agent/taylor/live/rig/body.jpg').convert('RGB')).astype(int)
    d=np.abs(comp(dressed).astype(int)-ref).max(-1); print('dressed (B2/layers+final, orig boots?)', d.max(), (d>=2).sum())
    acc_off=[n for n in dressed if n not in ('choker','gloves_R','gloves_L','nails_R','nails_L','p_helix_L','p_midhoop_L','p_lobe_L','p_rim_R','p_lobe_R','p_navel_skull','boots_R','boots_L','p_septum','p_brow','p_vamp_R','p_vamp_L')]
    acc_off+=['skin_neck_under','skin_hands_under_R','skin_hands_under_L','skin_tips_R','skin_tips_L','skin_navel_under','skin_feet_R','skin_feet_L','skin_ear_under_helix_L','skin_ear_under_midhoop_L','skin_ear_under_lobe_L','skin_ear_under_rim_R','skin_ear_under_lobe_R','jeans_ankles_R','jeans_ankles_L']
    Image.fromarray(comp(acc_off)).save(V+'/off_all_barefoot.png')
    socks=acc_off+['socks_R','socks_L']
    Image.fromarray(comp(socks)).save(V+'/off_all_socks.png')
