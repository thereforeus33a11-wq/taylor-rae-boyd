import cv2, numpy as np, json
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
ms=['A_cugan','B','C','D']
crops=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
for cr in crops:
    ims=[cv2.imread(f'look/diag_{cr}_{m}.png') for m in ms]
    row=np.concatenate([np.pad(i,((30,4),(4,4),(0,0))) for i in ims],1)
    for j,m in enumerate(ms): cv2.putText(row,m,(j*(ims[0].shape[1]+8)+8,22),0,0.7,(255,255,255),2)
    s=1600/row.shape[1]
    if s<1: row=cv2.resize(row,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'look/sheet_diag_{cr}.png',row)
