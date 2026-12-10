from PIL import Image
import numpy as np, cv2
files = {
 'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png',
}
for k,f in files.items():
    im = np.asarray(Image.open(f).convert('RGB')).astype(int)
    h,w,_ = im.shape
    bg = np.median(np.concatenate([im[:20].reshape(-1,3), im[:, :20].reshape(-1,3)]),axis=0)
    d = np.abs(im-bg).sum(2)
    m = (d>45).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
    n,lab,stats,_ = cv2.connectedComponentsWithStats(m)
    big = 1+np.argmax(stats[1:,cv2.CC_STAT_AREA])
    m = (lab==big).astype(np.uint8)
    # fill holes
    ff = m.copy()*255
    mask = np.zeros((h+2,w+2),np.uint8)
    inv = ff.copy()
    cv2.floodFill(inv, mask, (0,0), 255)
    holes = cv2.bitwise_not(inv)
    m = ((ff|holes)>0)
    ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
    print(k, 'size',w,h,'bg',bg, 'bbox y',ys[0],ys[-1],'x',xs[0],xs[-1])
    np.save(k+'_mask.npy', m)
    Image.fromarray((m*255).astype(np.uint8)).resize((w//4,h//4)).save(k+'_mask.png')
