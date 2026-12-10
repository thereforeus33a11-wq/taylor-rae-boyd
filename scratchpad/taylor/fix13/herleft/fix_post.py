"""fixes on the warped base (coordinates of the final canvas)"""
import sys; sys.path.insert(0,'tools')
from lib import *
G=load('w/Gw.png')
# far foot: one continuous top contour from the big toe into the ankle (was broken + doubled + hooked)
pts=[(672,2289.6),(678,2286.6),(683,2285.6),(688,2287.6),(694,2289.6),(702,2289.0),(710,2286.4),(718,2281.6),(726,2275.6),(734,2268.6),(742,2261.4),(750,2256.4),(758,2252.6)]
G=rebuild_edge_h(G,pts,674,756,width=2.9,rimw=2.2,ext=9,maxfill=12)
save(G,'w/Gw.png')
