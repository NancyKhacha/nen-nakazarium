"""Кадры в крайних положениях анимации: проверка, нет ли двойных контуров и пятен.
usage: python3 anim_sim.py out.png имя:индекс [имя:индекс ...]"""
import json, os, sys
from PIL import Image, ImageDraw
B = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(os.path.dirname(B), 'assets', 'img')
AL = json.load(open(os.path.join(B, 'anim_layers.json')))

def frame(name, idx, phase):
    base = Image.open(os.path.join(IMG, name + '-a.webp')).convert('RGBA'); W, H = base.size
    L = AL[name][idx]
    lay = Image.open(os.path.join(IMG, 'anim', L['file'])).convert('RGBA')
    x, y = round(L['x'] * W / 100), round(L['y'] * H / 100); w, h = lay.size
    t = L['t']; img = base.copy()
    if t in ('sway', 'twitch'):
        ang = L['amp'] * phase
        ox, oy = L['ox'] / 100 * w, L['oy'] / 100 * h
        pad = max(w, h)
        big = Image.new('RGBA', (w + 2 * pad, h + 2 * pad)); big.paste(lay, (pad, pad))
        big = big.rotate(-ang, center=(pad + ox, pad + oy), resample=Image.BICUBIC)
        img.alpha_composite(big, (x - pad, y - pad))
    elif t in ('bob', 'drift', 'crawl'):
        if t == 'bob': dx, dy = 0, -L['amp'] / 100 * h * (phase + 1) / 2
        elif t == 'drift': dx, dy = L['tx'] / 100 * w * (phase + 1) / 2, 0
        else: dx, dy = L['amp'] / 100 * w * (phase + 1) / 2, 0
        img.alpha_composite(lay, (int(round(x + dx)), int(round(y + dy))))
    elif t in ('breathe', 'flicker'):
        s = 1 + (0.035 if t == 'breathe' else 0.1) * (phase + 1) / 2
        l2 = lay.resize((w, int(h * s))); img.alpha_composite(l2, (x, y + h - l2.height))
    elif t == 'rattle':
        img.alpha_composite(lay.rotate(3 * phase, resample=Image.BICUBIC), (x + int(phase * w * 0.01), y))
    m = int(max(w, h) * 0.35)
    return img.crop((max(0, x - m), max(0, y - m), min(W, x + w + m), min(H, y + h + m))).convert('RGB')

out = sys.argv[1]; rows = []
for spec in sys.argv[2:]:
    n, i = spec.split(':'); i = int(i)
    fs = [frame(n, i, p) for p in (-1, 1)]
    hh = 300; fs = [f.resize((int(f.width * hh / f.height), hh)) for f in fs]
    row = Image.new('RGB', (sum(f.width for f in fs) + 10, hh + 16), 'white')
    xx = 0
    for f in fs: row.paste(f, (xx, 0)); xx += f.width + 10
    ImageDraw.Draw(row).text((2, hh + 2), f'{spec} {AL[n][i]["t"]}', fill='black'); rows.append(row)
W = max(r.width for r in rows); cols = 2
sheet = Image.new('RGB', (cols * (W + 10), ((len(rows) + 1) // 2) * 320), 'white')
for k, r in enumerate(rows): sheet.paste(r, ((k % 2) * (W + 10), (k // 2) * 320))
sheet.save(out); print(sheet.size)
