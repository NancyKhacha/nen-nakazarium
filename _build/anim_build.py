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
MOVING = {'sway', 'bob', 'rattle', 'crawl'}
BASE_OF = {'ch2-mayatnik': 'ch2-mayatnik-base', 'ch5-bashnya': 'ch5-bashnya-base'}
def silhouette(arr, x0, y0, x1, y1):
    """Контур предмета внутри рамки (GrabCut), мягкий край 1–2 px. Возвращает маску 0..1 размера рамки."""
    H, W = arr.shape[:2]
    m = max(8, int(min(x1 - x0, y1 - y0) * 0.15))
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    sub = np.ascontiguousarray(arr[Y0:Y1, X0:X1, ::-1])
    gm = np.zeros(sub.shape[:2], np.uint8)
    rect = (x0 - X0 + 2, y0 - Y0 + 2, (x1 - x0) - 4, (y1 - y0) - 4)
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(sub, gm, rect, bg, fg, 6, cv2.GC_INIT_WITH_RECT)
        mask = np.where((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    except cv2.error:
        mask = np.zeros(sub.shape[:2], np.uint8); mask[rect[1]:rect[1] + rect[3], rect[0]:rect[0] + rect[2]] = 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    if n > 1:  # оставить крупные куски (мелкий мусор GrabCut выбросить)
        big = max(st[1:, cv2.CC_STAT_AREA])
        keep = np.zeros_like(mask)
        for k in range(1, n):
            if st[k, cv2.CC_STAT_AREA] >= big * 0.12: keep[lab == k] = 255
        mask = keep
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    mask = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.2)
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
        filled = cv2.inpaint(arr[:, :, ::-1].copy(), hole, 7, cv2.INPAINT_TELEA)[:, :, ::-1]
        base = Image.fromarray(np.ascontiguousarray(filled))
    else:
        base = Image.fromarray(arr)
    base.save(os.path.join(IMG, name + '-a.webp'), 'WEBP', quality=82, method=6)
    base.resize((800, round(H * 800 / W)), Image.LANCZOS).save(os.path.join(IMG, name + '-a-800.webp'), 'WEBP', quality=82, method=6)
    meta[name] = out
json.dump(meta, open(os.path.join(B, 'anim_layers.json'), 'w'), ensure_ascii=False, indent=0)
print(len(meta), 'гравюр,', sum(len(v) for v in meta.values()), 'слоев')
