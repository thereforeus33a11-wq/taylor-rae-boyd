import sys, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
U="/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
img=F.load_rgb(U+"dbcb6747-image.png"); s=0.621
im2=cv2.resize(img,(round(img.shape[1]*s),round(img.shape[0]*s)),interpolation=cv2.INTER_AREA)
# comic her-left crescent bounding area in scaled coords
c1=im2[int(105*s):int(105*s)+120, int(230*s):int(230*s)+230]
bc=F.load_rgb(FR+"/demo/back_clothed.png")
c2=bc[1060:1180, 590:820]
c3=bc[1040:1160, 860:1090]
k=int(sys.argv[1]) if len(sys.argv)>1 else 4
def up(c): return cv2.resize(c,(c.shape[1]*k,c.shape[0]*k),interpolation=cv2.INTER_CUBIC)
gap=np.full((120*k,8,3),255,np.uint8)
out=np.concatenate([up(c1),gap,up(c2),gap,up(c3)],1)
F.save_rgb(out, FR+f"/check_look/pair_crescent_{k}x.png")
out1=np.concatenate([c1,gap[:120,:4],c2,gap[:120,:4],c3],1)
F.save_rgb(out1, FR+"/check_look/pair_crescent_1x.png")
