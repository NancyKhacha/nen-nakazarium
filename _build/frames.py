"""Кадры живых деталей: Codex дорисовывает ту же гравюру с чуть измененной деталью
(кот приоткрыл глаз, ухо наклонилось, колокольчик качнулся), а сайт показывает этот кадр
поверх гравюры короткими вспышками, как моргание глаза в торговом ряду.

Двигается сам рисунок, а не вырезанный кусок, поэтому нет ни швов, ни размытых дыр.

Из правки берется только то, что изменилось внутри рамки детали:
1) правка совмещается с оригиналом (фазовая корреляция по кольцу вокруг рамки);
2) тон правки подгоняется под оригинал по тому же кольцу;
3) маска — заметная разница внутри рамки с запасом, с мягким краем;
4) кадр — оригинал + правка по маске, вырезанный по рамке маски, с прозрачностью.

Описание кадров — _build/frames_spec.py (FRAMES). Правки — «Иллюстрации/Кадры/правки».
Пишет assets/img/fr/<имя>-<n>.webp и _build/frames.json, плюс лист проверки в scratchpad, если указан.
usage: python3 frames.py [лист-проверки.jpg]
"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from frames_spec import FRAMES
from tone import align, recolor

B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
IMG = os.path.join(ROOT, 'assets', 'img'); OUT = os.path.join(IMG, 'fr'); os.makedirs(OUT, exist_ok=True)
EDITS = os.path.join(os.path.dirname(ROOT), 'Иллюстрации', 'Кадры', 'правки')
BASES = os.path.join(os.path.dirname(ROOT), 'Иллюстрации', 'Кадры', 'основы')


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def frame(name, spec):
    A = load(os.path.join(IMG, name + '.webp')); H, W = A.shape[:2]
    path = os.path.join(EDITS, spec.get('file') or f"{name}_{spec['key']}_v1.png")
    if not os.path.exists(path): return 'нет', None
    E = load(path)
    if E.shape != A.shape:
        E = np.asarray(Image.fromarray(E.astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)
    bx = spec['box']
    box = [int(bx[0] * W / 100), int(bx[1] * H / 100), int(round(bx[2] * W / 100)), int(round(bx[3] * H / 100))]
    E, shift = align(A, E, box)
    # с чем сравнивать: правку целиком (v1) Codex делал от прежней гравюры из «основы»; если гравюру с тех пор
    # поправили (лица, совы), разница с новой гравюрой дала бы лишнее. Правки крупно (_c) собраны от текущей.
    fn = os.path.basename(path); ref_p = os.path.join(BASES, name + '.png')
    R = A if fn.endswith('_c.png') or not os.path.exists(ref_p) else load(ref_p)
    if R.shape != A.shape: R = A
    E = recolor(A, E)  # цвет детали — из палитры самой гравюры (30.11: «цвет более коричневый»)
    pad = spec.get('pad', 0.35)
    pw, ph = int((box[2] - box[0]) * pad), int((box[3] - box[1]) * pad)
    X0, Y0, X1, Y1 = max(0, box[0] - pw), max(0, box[1] - ph), min(W, box[2] + pw), min(H, box[3] + ph)
    ga = cv2.GaussianBlur(cv2.cvtColor(R.astype(np.uint8), cv2.COLOR_RGB2GRAY), (0, 0), 1.6).astype(np.float32)
    ge = cv2.GaussianBlur(cv2.cvtColor(E.astype(np.uint8), cv2.COLOR_RGB2GRAY), (0, 0), 1.6).astype(np.float32)
    d = (np.abs(ga - ge) > spec.get('thr', 26)).astype(np.uint8)
    mask = np.zeros((H, W), np.uint8); mask[Y0:Y1, X0:X1] = d[Y0:Y1, X0:X1]
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    for (ax, ay, bx, by, th) in spec.get('keep', []):  # что оставить как в гравюре (например, стрелку часов поверх совы)
        cv2.line(mask, (int(ax * W / 100), int(ay * H / 100)), (int(bx * W / 100), int(by * H / 100)), 0, int(th))
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    # 30.11: без дыр. Внутри новой детали тон иногда совпадает со старой гравюрой (чулок поверх юбки),
    # и там проступал оригинал: нога «полупрозрачная», крылья совы просвечивают. Замыкаем контур и заливаем все внутри.
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    inv = np.pad((1 - mask).astype(np.uint8), 1, constant_values=1)  # рамка из «снаружи», чтобы заливка шла от края даже у деталей в углу
    cv2.floodFill(inv, np.zeros((H + 4, W + 4), np.uint8), (0, 0), 2)
    mask = np.where(inv[1:-1, 1:-1] == 1, 1, mask).astype(np.uint8)
    mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 4)
    mask = np.clip(mask * 1.6, 0, 1)
    if spec.get('keep'):
        keep = np.zeros((H, W), np.uint8)
        for (ax, ay, bx, by, th) in spec['keep']:
            cv2.line(keep, (int(ax * W / 100), int(ay * H / 100)), (int(bx * W / 100), int(by * H / 100)), 1, int(th))
        keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.5)
        mask = mask * (1 - np.clip(keep * 1.5, 0, 1))
    ys, xs = np.nonzero(mask > 0.01)
    if not len(xs): return None, shift
    cx0, cy0, cx1, cy1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgb = (A * (1 - mask[..., None]) + E * mask[..., None])[cy0:cy1, cx0:cx1]
    rgba = np.dstack([rgb, mask[cy0:cy1, cx0:cx1] * 255]).astype(np.uint8)
    return (Image.fromarray(rgba, 'RGBA'), (cx0, cy0, cx1, cy1), (W, H), A, E, mask), shift


meta = {}; sheet = []
for name, items in FRAMES.items():
    out = []
    for i, spec in enumerate(items):
        res, shift = frame(name, spec)
        if res == 'нет':
            print(name, spec['key'], 'правки еще нет'); continue
        if res is None:
            print(name, i, 'кадр пустой — правка ничего не изменила'); continue
        im, (x0, y0, x1, y1), (W, H), A, E, mask = res
        fn = f'{name}-{i}.webp'
        im.save(os.path.join(OUT, fn), 'WEBP', lossless=True, method=6)
        out.append(dict(file=fn, x=x0 / W * 100, y=y0 / H * 100, w=(x1 - x0) / W * 100,
                        kind=spec['kind'], dur=spec.get('dur', 6), delay=spec.get('delay', 0)))
        print(f'{name}:{i} {spec["kind"]:6} сдвиг правки {shift[0]:+.1f},{shift[1]:+.1f} кадр {x1 - x0}x{y1 - y0}')
        if len(sys.argv) > 1:  # лист: оригинал | кадр | где маска
            m = int(max(x1 - x0, y1 - y0) * 0.5)
            bb = (max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m))
            a = Image.fromarray(A.astype(np.uint8)); f = a.copy(); f.paste(im, (x0, y0), im)
            t = a.copy().convert('RGBA'); tint = np.zeros((H, W, 4), np.uint8); tint[..., 0] = 230; tint[..., 3] = (mask * 120).astype(np.uint8)
            t = Image.alpha_composite(t, Image.fromarray(tint, 'RGBA')).convert('RGB')
            tiles = [x.crop(bb) for x in (a, f, t)]
            s = 300 / tiles[0].height; tiles = [x.resize((int(x.width * s), 300), Image.LANCZOS) for x in tiles]
            row = Image.new('RGB', (sum(x.width for x in tiles) + 20, 316), 'white'); xx = 0
            for x in tiles: row.paste(x, (xx, 0)); xx += x.width + 10
            ImageDraw.Draw(row).text((2, 302), f'{name}:{i} {spec["kind"]}', fill='black'); sheet.append(row)
    if out: meta[name] = out
json.dump(meta, open(os.path.join(B, 'frames.json'), 'w'), ensure_ascii=False, indent=0)
if len(sys.argv) > 1 and sheet:
    Wm = max(r.width for r in sheet); S = Image.new('RGB', (Wm, sum(r.height for r in sheet)), 'white'); y = 0
    for r in sheet: S.paste(r, (0, y)); y += r.height
    S.save(sys.argv[1], quality=88)
print(len(meta), 'гравюр,', sum(len(v) for v in meta.values()), 'кадров')
