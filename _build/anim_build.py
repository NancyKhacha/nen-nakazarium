"""Режет гравюры на слои для микроанимаций (по _build/anim.py).
- слой: вырезка из гравюры с мягким краем (webp с прозрачностью) в assets/img/anim/;
- основа: та же гравюра, где под движущимися предметами место заполнено (cv2.inpaint),
  чтобы при движении не было двойного контура: assets/img/<имя>-a.webp и -a-800.webp;
- пишет _build/anim_layers.json для build.py."""
import json, os
import numpy as np, cv2
from PIL import Image
from anim import A

B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
IMG = os.path.join(ROOT, 'assets', 'img'); OUT = os.path.join(IMG, 'anim'); os.makedirs(OUT, exist_ok=True)
MOVING = {'sway', 'bob', 'rattle', 'crawl', 'twitch'}
BASE_OF = {'ch2-mayatnik': 'ch2-mayatnik-base', 'ch5-bashnya': 'ch5-bashnya-base'}
def silhouette(arr, x0, y0, x1, y1):
    """Контур предмета внутри рамки для штриховой гравюры. Возвращает маску 0..1 размера рамки.
    GrabCut тут не годится: внутри предмета та же бумага, что и вокруг, и он все считает фоном.
    Поэтому: штрих темнее бумаги -> замыкаем разрывы контура -> заливаем снаружи от краев
    расширенной области -> все, куда заливка не дошла, и есть предмет (контур с тем, что внутри)."""
    H, W = arr.shape[:2]
    m = max(10, int(min(x1 - x0, y1 - y0) * 0.25))
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    g = cv2.cvtColor(np.ascontiguousarray(arr[Y0:Y1, X0:X1]), cv2.COLOR_RGB2GRAY)
    paper = np.percentile(g, 90)
    ink = (g < paper - 38).astype(np.uint8)
    k = max(3, int(min(x1 - x0, y1 - y0) * 0.04)) | 1
    closed = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    free = (1 - closed).astype(np.uint8)
    h, w = free.shape
    ff = free.copy(); fm = np.zeros((h + 2, w + 2), np.uint8)
    for yy in range(h):
        for xx in (0, w - 1):
            if ff[yy, xx] == 1: cv2.floodFill(ff, fm, (xx, yy), 2)
    for xx in range(w):
        for yy in (0, h - 1):
            if ff[yy, xx] == 1: cv2.floodFill(ff, fm, (xx, yy), 2)
    obj = (ff != 2).astype(np.uint8) * 255
    # только то, что задевает середину рамки: соседний мусор и фоновая штриховка у краев не нужны
    n, lab, st, _ = cv2.connectedComponentsWithStats(obj)
    cx0, cy0 = x0 - X0 + (x1 - x0) // 4, y0 - Y0 + (y1 - y0) // 4
    cx1, cy1 = x1 - X0 - (x1 - x0) // 4, y1 - Y0 - (y1 - y0) // 4
    keep = np.zeros_like(obj)
    for c in range(1, n):
        if (lab[cy0:cy1, cx0:cx1] == c).any(): keep[lab == c] = 255
    keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
    mask = cv2.GaussianBlur(keep.astype(np.float32) / 255, (0, 0), 1.2)
    return mask[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]

meta = {}
for name, layers in A.items():
    src = BASE_OF.get(name, name)
    im = Image.open(os.path.join(IMG, src + '.webp')).convert('RGB')
    W, H = im.size
    arr = np.asarray(im).copy()
    hole = np.zeros((H, W), np.uint8)
    out = []
    for i, L in enumerate(layers):
        x0, y0, x1, y1 = L['box']
        px0, py0, px1, py1 = int(x0 * W / 100), int(y0 * H / 100), int(round(x1 * W / 100)), int(round(y1 * H / 100))
        w, h = px1 - px0, py1 - py0
        t = L['t']
        if t == 'drift':
            fx = max(24, int(w * 0.16)); fy = max(10, int(h * 0.35))
            top_f = 0 if py0 == 0 else fy
        else:
            fx = fy = max(5, int(min(w, h) * 0.16)); top_f = fy
        m = np.ones((h, w), np.float32)
        for k in range(fx):
            v = (k + 1) / (fx + 1); m[:, k] *= v; m[:, w - 1 - k] *= v
        for k in range(fy):
            v = (k + 1) / (fy + 1); m[h - 1 - k, :] *= v
        for k in range(top_f):
            v = (k + 1) / (top_f + 1); m[k, :] *= v
        if px0 == 0:
            m[:, :fx] = np.maximum(m[:, :fx], m[:, fx:fx + 1])
        if px1 >= W - 1:
            m[:, w - fx:] = np.maximum(m[:, w - fx:], m[:, w - fx - 1:w - fx])
        m = m ** 0.8
        if t != 'drift' or L.get('cut'):
            m = silhouette(arr, px0, py0, px1, py1) * np.clip(m * 3, 0, 1)
        crop = np.asarray(im)[py0:py1, px0:px1]
        rgba = np.dstack([crop, (m * 255).astype(np.uint8)])
        fn = f'{name}-{i}.webp'
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, fn), 'WEBP', quality=82, method=6)
        if t in MOVING or (t == 'drift' and L.get('cut')):
            core = cv2.dilate((m > 0.2).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
            hole[py0:py1, px0:px1] = np.maximum(hole[py0:py1, px0:px1], core)
        d = dict(t=t, file=fn, x=x0, y=y0, w=x1 - x0, h=y1 - y0, dur=L.get('dur', 3))
        if 'pivot' in L:
            d['ox'] = (L['pivot'][0] - x0) / (x1 - x0) * 100; d['oy'] = (L['pivot'][1] - y0) / (y1 - y0) * 100
        if t == 'drift': d['tx'] = L['amp'] * 100 / (x1 - x0)   # сдвиг в % ширины слоя
        elif 'amp' in L: d['amp'] = L['amp']
        out.append(d)
    if hole.any():
        # заплатка из соседней штриховки пробовалась (30.11): она переносит под предмет соседние фигуры.
        # Под маленькими поворотами видна лишь узкая полоска дыры, на бумаге inpaint ее не выдает.
        filled = cv2.inpaint(arr[:, :, ::-1].copy(), hole, 5, cv2.INPAINT_TELEA)[:, :, ::-1]
        base = Image.fromarray(np.ascontiguousarray(filled))
    else:
        base = Image.fromarray(arr)
    base.save(os.path.join(IMG, name + '-a.webp'), 'WEBP', quality=82, method=6)
    base.resize((800, round(H * 800 / W)), Image.LANCZOS).save(os.path.join(IMG, name + '-a-800.webp'), 'WEBP', quality=82, method=6)
    meta[name] = out
json.dump(meta, open(os.path.join(B, 'anim_layers.json'), 'w'), ensure_ascii=False, indent=0)
print(len(meta), 'гравюр,', sum(len(v) for v in meta.values()), 'слоев')
