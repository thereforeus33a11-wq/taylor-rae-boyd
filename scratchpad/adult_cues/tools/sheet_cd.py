"""Comparison sheets with C and D: canon | A | B | C | D, full body at 1/3 size, and head/neck crops at 1:1.
Writes options/sheet_CD_<view>.png and options/sheet_CD_<view>_head.png."""
import sys
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C
from sheet import row

HEAD = {'front': (560, 20, 1120, 640), 'hisleft': (540, 20, 1100, 640)}

if __name__ == '__main__':
    for v in ('front', 'hisleft'):
        ims = [Image.fromarray(C.load_canon(v))] + [Image.open(C.BASE + '/options/%s/%s.png' % (o, v)).convert('RGB') for o in 'ABCD']
        labels = ['canon', 'A: body + neck cues', 'B: A + head 0.88', 'C: B + face cues, head 0.865', 'D: C pushed, head 0.81, neck, shoulders']
        row([i.resize((i.width // 3, i.height // 3), Image.LANCZOS) for i in ims], labels, C.BASE + '/options/sheet_CD_%s.png' % v)
        row([i.crop(HEAD[v]) for i in ims], labels, C.BASE + '/options/sheet_CD_%s_head.png' % v)
