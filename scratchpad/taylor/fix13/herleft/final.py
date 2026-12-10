import sys, subprocess; sys.path.insert(0,'tools')
from lib import *
import garmfix
OUT=D
subprocess.run([sys.executable,'compose.py'],check=True)
c,_,_=bg_clean(load('w/Cc0.png'))
c=garmfix.run(c)
c,_,_=bg_clean(c)
save(c,'w/clothed_pre.png')
b,_,_=bg_clean(load('w/Rb.png'))
save(b,'w/bare_pre.png')
print('ok')
