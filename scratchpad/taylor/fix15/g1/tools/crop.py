"""crop.py <key> x0 y0 x1 y1 out.png [zoom] [grid]  -- read-only crop with coordinate ticks.
key: af7 | fc (v14 front clothed) | fb (v14 front bare) | or a path"""
import sys
from PIL import Image, ImageDraw
P = {
 'af7': '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/af7a4a11-image.png',
 'fc': '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/clothed_v14clean.png',
 'fb': '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/bare_v14clean.png',
}
def main():
  k = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); out = sys.argv[6]
  z = float(sys.argv[7]) if len(sys.argv) > 7 else 1
  g = int(sys.argv[8]) if len(sys.argv) > 8 else 50
  im = Image.open(P.get(k, k)).convert('RGB').crop((x0, y0, x1, y1))
  im = im.resize((int((x1-x0)*z), int((y1-y0)*z)), Image.LANCZOS)
  d = ImageDraw.Draw(im)
  for y in range((y0//g+1)*g, y1, g):
      Y = (y-y0)*z; d.line([(0, Y), (10, Y)], fill=(255, 0, 0), width=2); d.text((12, Y-5), str(y), fill=(255, 0, 0))
      d.line([(im.width-10, Y), (im.width, Y)], fill=(255, 0, 0), width=2)
  for x in range((x0//g+1)*g, x1, g):
      X = (x-x0)*z; d.line([(X, 0), (X, 10)], fill=(255, 0, 0), width=2); d.text((X-10, 12), str(x), fill=(255, 0, 0))
      d.line([(X, im.height-10), (X, im.height)], fill=(255, 0, 0), width=2)
  im.save(out)

if __name__ == '__main__':
  main()