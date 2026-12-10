from rim import *
b=load('w/m2_b.png'); c=load('w/m2_c.png')
same=(np.abs(b-c).max(2)==0)
nb=rim_rebuild(b,574,616,926,962,{'tan':range(618,650),'pale':range(548,570)},tanline=585)
# blend rows at the ends
w=np.zeros((H,W),np.float32); w[574:616,926:962]=1
w[574:578]*=np.linspace(0,1,4)[:,None]; w[612:616]*=np.linspace(1,0,4)[:,None]
nb=b*(1-w[...,None])+nb*w[...,None]
diff=(np.abs(b-c).max(2)>25)&box(920,560,970,620)
reg=box(926,574,962,616)&~dil(diff,1)
nc=c.copy(); nc[reg]=nb[reg]
save(nb,'w/m3_b.png'); save(nc,'w/m3_c.png')
