"""Совы для охоты на сайте (30.11): где на каждой гравюре сидит сова, в процентах картинки.

Источник — тот же, что у ключа розыгрыша (Иллюстрации/owl_key.py): проверка Codex «Совы/проверка/<имя>.json»
(рамки в пикселях исходника) плюс последняя удачная правка «Совы/правки/<имя>_[vrs]*.json» (дорисованная сова,
рамка в пикселях правки), минус находки, которые оказались не совами.
Пишет _build/owls.json: {гравюра: [[x0, y0, x1, y1], ...]} и, если передан путь, лист проверки по картинкам сайта.
usage: python3 owls.py [лист.jpg]"""
import glob, json, os, sys
from PIL import Image, ImageDraw

B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
OWL = os.path.join(os.path.dirname(ROOT), 'Иллюстрации', 'Совы')
IMG = os.path.join(ROOT, 'assets', 'img')
NOT_OWLS = {"ch4-fiziolog": [2, 3], "pro-ryad": [1], "ch4-buka": [1]}  # как в owl_key.py
NAMES = sorted(os.path.basename(p)[:-5] for p in glob.glob(f'{OWL}/проверка/*.json'))


def latest_edit(n):
    for p in sorted(glob.glob(f"{OWL}/правки/{n}_[vrs]*.json"), key=os.path.getmtime, reverse=True):
        j = json.load(open(p, encoding="utf-8"))
        if j.get("file") and os.path.exists(f"{OWL}/правки/{j['file']}"):
            return j
    return None


out, total = {}, 0
for n in NAMES:
    chk = json.load(open(f"{OWL}/проверка/{n}.json", encoding="utf-8"))
    new = latest_edit(n)
    drop = set(NOT_OWLS.get(n, [])) | ({new["replaced"]} if new and new.get("replaced") else set())
    bw, bh = Image.open(f"{OWL}/исходники/{n}.png").size
    boxes = []
    for i, o in enumerate(chk.get("list", []), 1):
        if i in drop: continue
        x0, y0, x1, y1 = o["box"]; boxes.append([x0 / bw * 100, y0 / bh * 100, x1 / bw * 100, y1 / bh * 100])
    if new:
        ew, eh = Image.open(f"{OWL}/правки/{new['file']}").size
        x0, y0, x1, y1 = new["box"]; boxes.append([x0 / ew * 100, y0 / eh * 100, x1 / ew * 100, y1 / eh * 100])
    out[n] = [[round(v, 2) for v in b] for b in boxes]
    total += len(boxes)
json.dump(out, open(os.path.join(B, 'owls.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'гравюр,', total, 'сов')

if len(sys.argv) > 1:  # лист: каждая сова, вырезанная из картинки сайта по процентам
    tiles = []
    for n, boxes in out.items():
        im = Image.open(os.path.join(IMG, n + '.webp')).convert('RGB'); W, H = im.size
        for k, (x0, y0, x1, y1) in enumerate(boxes):
            p = 3
            c = im.crop((int((x0 - p) * W / 100), int((y0 - p) * H / 100), int((x1 + p) * W / 100), int((y1 + p) * H / 100)))
            d = ImageDraw.Draw(c); s = c.width / ((x1 - x0 + 2 * p) * W / 100)
            d.rectangle([p * W / 100 * s, p * H / 100 * s, c.width - p * W / 100 * s, c.height - p * H / 100 * s], outline='red', width=2)
            c.thumbnail((170, 170)); t = Image.new('RGB', (174, 190), 'white'); t.paste(c, (2, 2))
            ImageDraw.Draw(t).text((2, 176), f'{n}:{k}', fill='red'); tiles.append(t)
    cols = 10
    S = Image.new('RGB', (cols * 174, ((len(tiles) + cols - 1) // cols) * 190), 'white')
    for i, t in enumerate(tiles): S.paste(t, ((i % cols) * 174, (i // cols) * 190))
    S.save(sys.argv[1], quality=85); print(sys.argv[1], S.size)
