"""Contact sheet of a GIF: python3 tools/sheet.py build/stage2.gif out.png [n]"""
import sys
from PIL import Image, ImageSequence
im = Image.open(sys.argv[1])
fr = [f.copy().convert('L') for f in ImageSequence.Iterator(im)]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
pick = [fr[min(len(fr) - 1, i * len(fr) // n)] for i in range(n)]
W, H = pick[0].size
cols = 4
sheet = Image.new('L', (W * cols + 4 * cols, (H + 4) * ((n + cols - 1) // cols)), 128)
for i, f in enumerate(pick):
    sheet.paste(f, ((i % cols) * (W + 4), (i // cols) * (H + 4)))
sheet.save(sys.argv[2])
