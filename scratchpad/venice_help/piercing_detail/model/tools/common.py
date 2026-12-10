# Shared settings for the model crop re-render prototype. Reads the canon; writes only under piercing_detail/model/.
import numpy as np
from PIL import Image
BASE='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
CANON=BASE+'/him/him_front_Apose.png'
M=BASE+'/piercing_detail/model'
W=M+'/work'
UP=4
# group: crop box in canon px (x0,y0,x1,y1)
GROUPS={
 'mouth':(798,408,882,492),   # 1 septum, 3+4 vampire bites
 'left': (896,296,1020,452),  # 2 brow barbell, 5 helix ball, 6 mid helix hoop, 7 lobe hoop (his left)
 'right':(670,388,758,472),   # 8 rim hoop, 9 lobe hoop (his right)
 'navel':(786,948,890,1020),  # 10 navel barbell + skull
 # round 2: wider crops so the model draws at ~11-13x canon and its outline weight survives the downsample
 'mouth2':(758,384,922,512),
 'left2': (880,280,1040,460),
 'right2':(640,360,800,500),
 'navel2':(760,930,916,1040),
 # round 3: lips only, for the vampire bites
 'vamp3':(755,428,925,513),
}
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,p): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p,optimize=True)
