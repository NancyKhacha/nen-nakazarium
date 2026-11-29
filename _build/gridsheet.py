"""Листы гравюр с сеткой 10% — чтобы выбрать, что в каждой анимировать, и снять координаты."""
import os, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'img')
OUT = sys.argv[1]
names = sys.argv[2:]
W = 600
tiles = []
for n in names:
    im = Image.open(os.path.join(IMG, n + '-800.webp')).convert('RGB')
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for k in range(1, 10):
        x = round(W * k / 10); y = round(im.height * k / 10)
        d.line([(x, 0), (x, im.height)], fill=(220, 40, 40), width=1)
        d.line([(0, y), (W, y)], fill=(220, 40, 40), width=1)
        d.text((x + 2, 2), str(k * 10), fill=(220, 40, 40))
        d.text((2, y + 2), str(k * 10), fill=(220, 40, 40))
    d.rectangle([0, 0, 170, 14], fill=(255, 255, 255)); d.text((4, 2), n, fill=(0, 0, 0))
    tiles.append(im)
cols = 2
rows = (len(tiles) + 1) // 2
hmax = max(t.height for t in tiles)
sheet = Image.new('RGB', (cols * W + 10, rows * (hmax + 10)), 'white')
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * (W + 10), (i // cols) * (hmax + 10)))
sheet.save(OUT)
print(sheet.size)
