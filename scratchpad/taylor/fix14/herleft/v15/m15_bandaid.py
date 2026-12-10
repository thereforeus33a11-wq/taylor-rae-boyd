"""band-aid outer outline (her-left near knee only): measured outline path, redrawn as a smooth even AA line"""
from common import *
from tools15 import *
A=[(776.5,1666),(779.5,1661),(784.5,1655),(789.5,1649),(795,1643),(801,1637),(807.5,1631),(813.5,1626.3),(819.5,1623.6),
   (825,1625.2),(830.5,1629.5),(834.5,1635),(836.7,1640.5),(836.9,1645),(834.5,1649),(831,1652.3),(827.5,1655),(821.5,1661),
   (815.5,1667),(809.5,1673),(803.5,1679),(798.5,1685),(794.5,1691),(790.5,1697),(787,1703),(784,1709),(782.3,1713)]
for nm in ['b','c']:
    im=load('w/m14_%s.png'%nm)
    Q=refine_centerline(im,A,search=1.2,sigma=3.0,thr=110)
    ctrl=[tuple(q) for q in Q[::5]]+[tuple(Q[-1])]
    out=redraw_line(im,ctrl,0.9,(812,1650),rmax=2.4,taper=(5,5),ink=np.array([38,20,16],np.float32),inkdist=60,iters=200)
    save(out,'w/m15_%s.png'%nm)
