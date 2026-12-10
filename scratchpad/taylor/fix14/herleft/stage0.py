"""stage 0: rebuild v13 with an ink-preserving background clean (fixes the bg_clean blur regressions)"""
import sys; sys.path.insert(0,'tools')
from lib14 import *
import garmfix, post
Rb=load(F13+'w/Rb.png'); Cc0=load(F13+'w/Cc0.png')
b,_=newclean(Rb); b=post.bare(b); save(b,'w/B0.png')
c,_=newclean(Cc0); c=garmfix.run(c); c,_=newclean(c); c=post.clothed(c,None,None); save(c,'w/C0.png')
