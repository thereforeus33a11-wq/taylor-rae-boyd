import sys
from PIL import Image, ImageDraw, ImageFont
def gridcrop(src, box, scale, out, step=20, label_every=100):
    im = Image.open(src).convert('RGB').crop(box)
    w, h = im.size
    im = im.resize((int(w*scale), int(h*scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    x0, y0 = box[0], box[1]
    f = ImageFont.load_default()
    for X in range((x0//step)*step, box[2]+1, step):
        if X < x0: continue
        px = (X-x0)*scale
        major = X % label_every == 0
        d.line([(px,0),(px,im.size[1])], fill=(0,255,255,150 if major else 60), width=1)
        if major: d.text((px+2,2), str(X), fill=(0,0,0,255), font=f)
    for Y in range((y0//step)*step, box[3]+1, step):
        if Y < y0: continue
        py = (Y-y0)*scale
        major = Y % label_every == 0
        d.line([(0,py),(im.size[0],py)], fill=(0,255,255,150 if major else 60), width=1)
        if major: d.text((2,py+2), str(Y), fill=(0,0,0,255), font=f)
    im.save(out)
if __name__ == '__main__':
    src=sys.argv[1]; box=tuple(int(v) for v in sys.argv[2].split(',')); scale=float(sys.argv[3]); out=sys.argv[4]
    step=int(sys.argv[5]) if len(sys.argv)>5 else 20
    gridcrop(src, box, scale, out, step)
