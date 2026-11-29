"""Готовит картинки и звук для сайта «Наказариум».
Запуск: python3 _build/assets.py   (из корня репозитория)
Берет исходники из соседних папок проекта, пишет в assets/ и _build/peaks.json.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.dirname(ROOT)
SITE = os.path.join(PROJ, 'Сайт — прототип', 'img')
SPOTS = os.path.join(PROJ, 'Иллюстрации', 'Виньетки глав', 'для макета')
RAW = os.path.join(ROOT, '_build', 'raw')
OUT = os.path.join(ROOT, 'assets', 'img')
AUD = os.path.join(ROOT, 'assets', 'audio')
os.makedirs(OUT, exist_ok=True); os.makedirs(AUD, exist_ok=True)

ENGR = ('cover pro-ryad pro-stolpA pro-stolpB pro-tabur '
        'ch1-kompot ch1-kovsh ch1-rozgi ch1-slovo '
        'ch2-galereya ch2-mayatnik ch2-povest ch2-pravila ch2-seriya '
        'ch3-chelobitnaya ch3-prigovor ch3-sud ch3-svidetel ch3-vesy '
        'ch4-buka ch4-fiziolog ch4-krik ch4-molchanka ch4-priruchit ch4-uslovnaya '
        'ch5-bashnya ch5-final ch5-koleso ch5-stena ch5-zhitie '
        'ch6-eva ch6-gramota ch6-lego ch6-pravda ch6-taimaut '
        'ch7-okno ch7-povest ch7-stud ch7-tri '
        'ch8-gromko ch8-onfim ch8-penicillin ch8-poklon '
        'ch9-bak ch9-indulgencia ch9-izvinenie ch9-sboy').split()

def save(im, name, width, q=82):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=q, method=6)
    return im.size

dims = {}
for n in ENGR:
    src = os.path.join(SITE, n + '.webp')
    im = Image.open(src).convert('RGB')
    dims[n] = save(im, n, 1600)
    save(im, n + '-800', 800)

# основы для часов: старая основа без стрелок переносится только в области стрелок
for n in ('ch2-mayatnik', 'ch5-bashnya'):
    new = Image.open(os.path.join(SITE, n + '.webp')).convert('RGB')
    old_full = Image.open(os.path.join(SITE, '_без-сов', n + '.webp')).convert('RGB')
    old_base = Image.open(os.path.join(SITE, n + '-base.webp')).convert('RGB')
    diff = ImageChops.difference(old_full, old_base).convert('L').point(lambda v: 255 if v > 18 else 0)
    diff = diff.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    W, H = new.size
    mask = diff.resize((W, H), Image.LANCZOS)
    patch = old_base.resize((W, H), Image.LANCZOS)
    base = Image.composite(patch, new, mask)
    save(base, n + '-base', 1600)
    bbox = diff.getbbox(); print(n, 'область стрелок', bbox)
    for part in ('hour', 'minute'):
        Image.open(os.path.join(SITE, f'{n}-{part}.webp')).save(os.path.join(OUT, f'{n}-{part}.webp'), 'WEBP', lossless=True)
for part in ('half', 'closed'):
    Image.open(os.path.join(SITE, f'pro-ryad-blink-{part}.webp')).save(os.path.join(OUT, f'pro-ryad-blink-{part}.webp'), 'WEBP', lossless=True)

# виньетки
for f in sorted(os.listdir(SPOTS)):
    if f.endswith('.png'):
        save(Image.open(os.path.join(SPOTS, f)).convert('RGB'), f[:-4], 640, 85)
# ремень-змея, портрет, логотип
save(Image.open(os.path.join(RAW, 'belt-snake.png')).convert('RGBA'), 'pro-spot-remen', 640, 85)
Image.open(os.path.join(RAW, 'portrait.png')).save(os.path.join(OUT, 'natalia.webp'), 'WEBP', quality=90)
save(Image.open(os.path.join(SITE, 'logo.webp')).convert('RGBA'), 'logo', 600, 90)
Image.open(os.path.join(SITE, 'cover.webp')).convert('RGB').resize((1200, 800), Image.LANCZOS).save(os.path.join(ROOT, 'assets', 'og.jpg'), quality=86)

# звук: моно 64 кбит/с и форма волны
AUDIO = {'prolog': os.path.join(PROJ, 'Озвучка — пролог', 'Nakazarium-prolog-2026-11-28.mp3')}
for i in range(1, 10):
    AUDIO[f'glava-{i}'] = os.path.join(PROJ, 'Озвучка — главы 1–9 (28.11)', 'mp3', f'0{i-1}_Chapter_{i}.mp3')
peaks, durs = {}, {}
for key, src in AUDIO.items():
    dst = os.path.join(AUD, key + '.mp3')
    if '--skip-audio' not in sys.argv or not os.path.exists(dst):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', '44100', '-b:a', '64k', dst], check=True)
    pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    durs[key] = round(len(a) / 8000, 2)
    N = 480
    chunks = np.array_split(a, N)
    rms = np.array([np.sqrt(np.mean(c * c)) if len(c) else 0 for c in chunks])
    rms = rms / (np.percentile(rms, 98) or 1)
    peaks[key] = [int(max(8, min(100, v * 100))) for v in rms]
    print(key, durs[key], 'с')
json.dump({'peaks': peaks, 'durs': durs, 'dims': dims}, open(os.path.join(ROOT, '_build', 'media.json'), 'w'))
print('готово')
