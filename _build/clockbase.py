"""Новая основа для анимированных часов: в свежей гравюре (с совами) стираем стрелки,
перенося старую основу только в круге вокруг оси стрелок."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(os.path.dirname(ROOT), 'Сайт — прототип', 'img')
OUT = os.path.join(ROOT, 'assets', 'img')
PIVOT = {'ch2-mayatnik': (236.5, 192.3), 'ch5-bashnya': (685.4, 298.0)}  # в координатах 1400 px
R = 96
for n, (px, py) in PIVOT.items():
    new = Image.open(os.path.join(SITE, n + '.webp')).convert('RGB')
    old_full = Image.open(os.path.join(SITE, '_без-сов', n + '.webp')).convert('RGB')
    old_base = Image.open(os.path.join(SITE, n + '-base.webp')).convert('RGB')
    circle = Image.new('L', old_full.size, 0)
    ImageDraw.Draw(circle).ellipse((px - R, py - R, px + R, py + R), fill=255)
    hands = ImageChops.difference(old_full, old_base).convert('L').point(lambda v: 255 if v > 28 else 0)
    hands = hands.filter(ImageFilter.MaxFilter(9))
    mask = ImageChops.multiply(hands, circle).filter(ImageFilter.GaussianBlur(1.5))
    W, H = new.size
    base = Image.composite(old_base.resize((W, H), Image.LANCZOS), new, mask.resize((W, H), Image.LANCZOS))
    base.resize((1600, round(H * 1600 / W)), Image.LANCZOS).save(os.path.join(OUT, n + '-base.webp'), 'WEBP', quality=82, method=6)
    s = W / 1400
    box = (int((px - 140) * s), int((py - 140) * s), int((px + 140) * s), int((py + 140) * s))
    Image.fromarray(__import__('numpy').hstack([__import__('numpy').asarray(new.crop(box)), __import__('numpy').asarray(base.crop(box))])).save(os.path.join(ROOT, '_build', 'raw', n + '-check.png'))
    print(n, 'маска', mask.getbbox())
