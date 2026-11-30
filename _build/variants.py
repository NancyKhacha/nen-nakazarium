"""Облегченные копии гравюр (30.11): к каждой <имя>.webp (1536 px) добавляются
<имя>-1200.webp и AVIF трех размеров (<имя>.avif, -1200.avif, -800.avif).
Сайт отдает AVIF браузерам, которые его понимают (вдвое легче WebP на той же штриховке),
остальным — WebP; размер браузер выбирает сам по ширине экрана.
Пересчитывается только то, что старше исходной картинки. Запуск: python3 _build/variants.py
(build.py проверяет наличие и падает с подсказкой, если копий нет)."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(os.path.dirname(B), 'assets', 'img')
AVIF_Q, WEBP_Q = 65, 80
SIZES = (('', None), ('-1200', 1200), ('-800', 800))


def wide(name):
    return Image.open(os.path.join(IMG, name + '.webp')).width > 1200


def targets(name):
    big = wide(name)
    out = [(f'{name}-1200.webp', 1200, 'WEBP')] if big else []
    for suf, w in SIZES:
        if w == 1200 and not big: continue
        out.append((f'{name}{suf}.avif', w, 'AVIF'))
    return out


def make(name):
    src = os.path.join(IMG, name + '.webp')
    if not os.path.exists(src): return name, 'нет исходника'
    t0 = os.path.getmtime(src); done = []
    im = None
    for fn, w, fmt in targets(name):
        dst = os.path.join(IMG, fn)
        if os.path.exists(dst) and os.path.getmtime(dst) >= t0: continue
        if im is None: im = Image.open(src).convert('RGB')
        x = im if not w or im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        if fmt == 'AVIF': x.save(dst, 'AVIF', quality=AVIF_Q, speed=4)
        else: x.save(dst, 'WEBP', quality=WEBP_Q, method=6)
        done.append(fn)
    return name, done


def names():
    dims = json.load(open(os.path.join(B, 'media.json'), encoding='utf-8'))['dims']
    return sorted(n for n in dims if os.path.exists(os.path.join(IMG, n + '.webp')))


def missing():
    return [n for n in names() for fn, _, _ in targets(n)
            if not os.path.exists(os.path.join(IMG, fn)) or os.path.getmtime(os.path.join(IMG, fn)) < os.path.getmtime(os.path.join(IMG, n + '.webp'))]


if __name__ == '__main__':
    todo = sys.argv[1:] or names()
    with ProcessPoolExecutor() as ex:
        for name, res in ex.map(make, todo):
            if res: print(name, res if isinstance(res, str) else len(res), 'файлов')
    print('готово:', len(todo), 'гравюр')
