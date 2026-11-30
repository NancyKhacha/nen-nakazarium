"""Лист проверки: рамки анимируемых слоев поверх гравюр."""
import os, sys
from PIL import Image, ImageDraw
from anim import A
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]; names = sys.argv[2:]
W = 600; tiles = []
COL = {'drift': (40, 120, 220), 'sway': (220, 40, 40), 'bob': (30, 160, 60), 'breathe': (200, 120, 0), 'rattle': (160, 0, 160),
       'spin': (0, 150, 150), 'tick': (0, 150, 150), 'flicker': (255, 90, 0), 'crawl': (100, 100, 100), 'twitch': (230, 0, 120)}
for n in names:
    im = Image.open(os.path.join(ROOT, 'assets', 'img', n + '-800.webp')).convert('RGB')
    im = im.resize((W, round(im.height * W / im.width))); H = im.height
    d = ImageDraw.Draw(im)
    for L in A.get(n, []):
        c = COL[L['t']]
        if 'box' in L:
            x0, y0, x1, y1 = L['box']; d.rectangle([x0 * W / 100, y0 * H / 100, x1 * W / 100, y1 * H / 100], outline=c, width=2)
            d.text((x0 * W / 100 + 2, y0 * H / 100 + 2), L['t'], fill=c)
        if 'pivot' in L:
            px, py = L['pivot']; d.ellipse([px * W / 100 - 4, py * H / 100 - 4, px * W / 100 + 4, py * H / 100 + 4], fill=c)
        if 'c' in L:
            cx, cy = L['c']; r = L['r'] * W / 100
            d.ellipse([cx * W / 100 - r, cy * H / 100 - r, cx * W / 100 + r, cy * H / 100 + r], outline=c, width=2)
    d.rectangle([0, 0, 150, 14], fill='white'); d.text((3, 2), n, fill='black')
    tiles.append(im)
hmax = max(t.height for t in tiles); rows = (len(tiles) + 1) // 2
s = Image.new('RGB', (2 * W + 10, rows * (hmax + 10)), 'white')
for i, t in enumerate(tiles): s.paste(t, ((i % 2) * (W + 10), (i // 2) * (hmax + 10)))
s.save(out); print(s.size)
