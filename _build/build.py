"""Собирает сайт «Наказариум»: главную (index.html), пролог (prolog/index.html) и девять глав (glava-N/index.html).
Тексты глав — _build/content.json (снимок прототипа, сверен с общим документом 28.11),
тексты пролога — из макета в Фигме (PROLOG ниже), решения верстки — plan.py.
Запуск из корня репозитория: python3 _build/build.py
"""
import datetime, html, json, os, re
from plan import WORD, H1ACC, H2ACC, FACT, SPOTS, SPOT_DESK_ONLY, SIDE_IMG, MOVE_IMG, IMG_MODE, DOC_SIDE, FINAL_LEFT

B = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(B)
DATA = json.load(open(os.path.join(B, 'content.json'), encoding='utf-8'))
MEDIA = json.load(open(os.path.join(B, 'media.json'), encoding='utf-8'))
STRESS = json.load(open(os.path.join(B, 'stress.json'), encoding='utf-8'))
ALT = DATA.get('alt', {})
ANIM = DATA.get('anim', {})
ANIM.pop('ch5-bashnya', None)  # 30.11: Анастасия — вместо стрелок пусть вылетает сова (кадр в frames_spec)
DIMS = MEDIA['dims']
CH = DATA['chapters']
SITE_URL = 'https://nancykhacha.github.io/nen-nakazarium/'

# ---------- текст ----------
NB = re.compile(r'(?<![А-Яа-яЁёA-Za-z\-́])([А-Яа-яЁё]{1,2}|[Нн]е|[Нн]и)\s(?=\S)')
WORD_RE = re.compile(r'[А-Яа-яЁё]+')
ACC = STRESS['all']; STYL_ONLY = set(STRESS['styl_only'])

def typo(s):
    s = NB.sub(lambda m: m.group(1) + ' ', s)
    return s.replace(' —', ' —')

def accent(s, styl=False):
    def rep(m):
        w = m.group(0); k = w.lower().replace('ё', 'е')
        if k in ACC and (styl or k not in STYL_ONLY):
            t = ACC[k]
            if w[:1].isupper(): t = t[:1].upper() + t[1:]
            return t
        return w
    return WORD_RE.sub(rep, s)

def esc(s): return html.escape(s, quote=False)

def txt(s, styl=False):
    return esc(accent(typo(s), styl))

def rich(h, styl=False):
    out = []
    for m in re.finditer(r'(<[^>]+>)|([^<]+)', h):
        if m.group(1):
            tag = m.group(1)
            if tag.startswith('<a '):
                href = re.search(r'href="([^"]+)"', tag)
                h_ = href.group(1) if href else "#"
                tag = f'<a href="{h_}">' if h_.startswith('#') else f'<a href="{h_}" target="_blank" rel="noopener">'
            out.append(tag)
        else:
            out.append(esc(accent(typo(html.unescape(m.group(2))), styl)))
    return ''.join(out)

def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h))

def with_acc(text_html, acc):
    """Обернуть акцентный кусок заголовка в span.acc (пробелы и nbsp не различаем)."""
    if not acc: return text_html
    pat = re.escape(esc(acc)).replace(r'\ ', r'[\s ]')
    return re.sub(pat, lambda m: f'<span class="acc">{m.group(0)}</span>', text_html, count=1)

def natfix(s):
    """Слово Натальи: кавычки-елочки, тире вместо дефисов, без «ё» (правило НЭН)."""
    s = re.sub(r'[“"]([^”"]+)[”"]', r'«\1»', s)
    s = s.replace(' - ', ' — ').replace('ё', 'е').replace('Ё', 'Е')
    return s

TEXT_FIX = {  # правки текста, связанные с версткой
    'Проверьте себя. Правильные ответы ниже, но сначала попробуйте сами.': 'Проверьте себя: нажмите на вариант, который выбрали бы вы, и сразу узнаете, что с ним так, а что нет.',
    'вот текст, который можно просто скопировать:': 'вот текст, который можно просто переслать:',
}
# тест шестой главы: что значит каждый вариант (Анастасия, 30.11: ответ сразу в том же окне, как только кликнули)
QUIZ_WHY = {
    (6, 0): {'а': 'Мимо. Мультики к обоям отношения не имеют: сын запомнит, что мама злится, но не поймет, что стены не для рисования. К тому же неделя — это долго, к четвергу уже никто не вспомнит, за что.',
             'б': 'Да. Последствие связано с проступком и исправляет вред: что испачкал, то и отмываешь. А то, что вы рядом, превращает его в починку, а не в каторгу.',
             'в': 'Нет. Стыд и молчанка — звери невидимого ремня из четвертой главы. Стена от них чище не станет, а сын поймет только то, что он плохой, но не то, как все исправить.'},
    (6, 1): {'а': 'Да. Последствие прямо про лего, короткое и понятное: завтра можно попробовать снова. А ваши пятки до утра в безопасности.',
             'б': 'Мимо. Сладкое к лего отношения не имеет, поэтому дочь вынесет из этого «мама наказывает», а не «игрушки убирают». И до выходных слишком далеко.',
             'в': 'Слишком. Последствие несоразмерно проступку, а это вторая статья Правды домашней. И выбросить лего — это навсегда, а последствие должно быстро заканчиваться миром.'},
    (6, 2): {'а': 'Слишком. Месяц за полтора часа несоразмерен, и к третьей неделе вы оба будете думать уже не о договоренности, а о том, кто кого переупрямит.',
             'б': 'Мимо, хотя звучит логично. Телефон как раз то, через что доверие и восстанавливают: по нему сын пишет, где он. Без телефона вы будете волноваться еще больше.',
             'в': 'Да. Сломалось доверие, поэтому чинить надо доверие: короткий срок, понятное условие и возможность заслужить прежнюю свободу.'},
}

def why_html(w):
    """Первое слово пояснения («Да.», «Мимо.», «Слишком.») — цветом: синим у верного, баканом у остальных."""
    m = re.match(r'^(\S+?[.,])\s(.*)$', w)
    return f'<span class="quiz__v">{txt(m.group(1))}</span> {txt(m.group(2))}' if m else txt(w)

def fix(s):
    for a, b in TEXT_FIX.items(): s = s.replace(a, b)
    return s

def svg(name, cls=''):
    s = open(os.path.join(B, 'svg', name + '.svg'), encoding='utf-8').read()
    s = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="currentColor"', s)
    s = re.sub(r'<svg[^>]*>', lambda m: re.sub(r'\s(width|height)="[^"]*"', '', m.group(0)), s, count=1)  # размеры только у самого <svg>, не у его фигур
    s = s.replace('<svg ', f'<svg class="{cls}" aria-hidden="true" focusable="false" ', 1)
    return s

# ---------- картинки ----------
# 30.11: вырезанные слои (anim.py / anim_build.py) сняты: Анастасия — «просто какие-то вырезанные куски».
# Живые детали теперь только дорисованными кадрами (frames.py), плюс моргание стражника и часы.
AL = {}
# кадры живых деталей (frames.py): дорисованный Codex кадр детали вспыхивает поверх гравюры
FR = json.load(open(os.path.join(B, 'frames.json'), encoding='utf-8')) if os.path.exists(os.path.join(B, 'frames.json')) else {}
# охота на сов (30.11): где сидят совы, в процентах гравюры (owls.py); пятидесятая — в блоке записи к психологу
OWLS = json.load(open(os.path.join(B, 'owls.json'), encoding='utf-8'))
OWL_TOTAL = sum(len(v) for v in OWLS.values()) + 1

def owl_hits(name):
    return ''.join(f'<button type="button" class="owl-hit" data-owl="{name}-{k}" aria-label="Сова" '
                   f'style="left:{b[0]:.2f}%;top:{b[1]:.2f}%;width:{b[2] - b[0]:.2f}%;height:{b[3] - b[1]:.2f}%"></button>'
                   for k, b in enumerate(OWLS.get(name, [])))
for _n in FR: AL.pop(_n, None)  # у гравюры с кадрами вырезанные слои не нужны

def frame_layers(P, name):
    return ''.join(f'<img class="fr fr--{f["kind"]}" src="{P}assets/img/fr/{f["file"]}?v={_ver(os.path.join('assets', 'img', 'fr', f['file']))}" alt="" aria-hidden="true" loading="lazy" decoding="async" '
                   f'style="left:{f["x"]:.3f}%;top:{f["y"]:.3f}%;width:{f["w"]:.3f}%;--dur:{f["dur"]}s;--dl:{f["delay"]}s">' for f in FR.get(name, []))


import hashlib
def _ver(path):  # метка версии в ссылке, чтобы браузер не держал старые стили после выкладки
    return hashlib.sha1(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]
VER_CSS, VER_JS = _ver('assets/site.css'), _ver('assets/site.js')

_IV = {}
def _imgver(base):
    if base not in _IV:
        f = os.path.join(ROOT, 'assets', 'img', base + '.webp')
        _IV[base] = _ver(os.path.join('assets', 'img', base + '.webp')) if os.path.exists(f) else '0'
    return _IV[base]

def anim_layers(P, name):
    out = []
    for L in AL.get(name, []):
        st = f'left:{L["x"]:.3f}%;top:{L["y"]:.3f}%;width:{L["w"]:.3f}%;--dur:{L["dur"]}s'
        if 'ox' in L: st += f';transform-origin:{L["ox"]:.1f}% {L["oy"]:.1f}%'
        if 'tx' in L: st += f';--tx:{L["tx"]:.2f}%'
        if 'amp' in L: st += f';--amp:{L["amp"]}'
        out.append(f'<img class="al al--{L["t"]}" src="{P}assets/img/anim/{L["file"]}" alt="" aria-hidden="true" loading="lazy" decoding="async" style="{st}">')
    return ''.join(out)

def picture(P, name, alt=None, sizes='100vw', eager=False, anim=True):
    w, h = DIMS[name]
    a = esc(alt if alt is not None else ALT.get(name, ''))
    an = ANIM.get(name)
    base = an['base'] if an and an.get('base') else name
    if anim and name in AL: base = name + '-a'
    if not anim: an = None; base = name
    load = 'eager" fetchpriority="high' if eager else 'lazy'
    v = _imgver(base)  # метка версии: после правки гравюры браузер берет новый файл, а не старый из кэша
    if base in (name, name + '-a'):
        # 30.11: AVIF (вдвое легче на штриховке) для браузеров, которые его понимают, иначе WebP; 1200 px — промежуточный размер для телефонов
        mid = w > 1200
        def ss(ext):
            return ', '.join([f'{P}assets/img/{base}-800.{ext}?v={v} 800w'] + ([f'{P}assets/img/{base}-1200.{ext}?v={v} 1200w'] if mid else []) +
                             [f'{P}assets/img/{base}.{ext}?v={v} {w}w'])
        img = (f'<picture><source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}">'
               f'<img class="eng__img" src="{P}assets/img/{base}.webp?v={v}" srcset="{ss("webp")}" '
               f'sizes="{sizes}" width="{w}" height="{h}" alt="{a}" loading="{load}" decoding="async"></picture>')
    else:
        img = f'<img class="eng__img" src="{P}assets/img/{base}.webp" sizes="{sizes}" width="{w}" height="{h}" alt="{a}" loading="{load}" decoding="async">'
    layers = ''
    if an:
        W0, H0 = DATA['dims'][name]
        pct = lambda v, t: f'{v / t * 100:.3f}%'
        if an['type'] == 'blink':
            layers = ''.join(f'<img class="lay {l["cls"]}" src="{P}assets/img/{l["file"]}" alt="" aria-hidden="true" '
                             f'style="left:{pct(l["x"], W0)};top:{pct(l["y"], H0)};width:{pct(l["w"], W0)}">' for l in an['layers'])
        elif an['type'] == 'clock':
            layers = ''.join(f'<img class="lay hand {h_["cls"]}" src="{P}assets/img/{h_["file"]}" alt="" aria-hidden="true" '
                             f'style="left:{pct(h_["x"], W0)};top:{pct(h_["y"], H0)};width:{pct(h_["w"], W0)};'
                             f'transform-origin:{pct(h_["px"], h_["w"])} {pct(h_["py"], h_["h"])};--a0:{h_["a0"]}deg">' for h_ in an['hands'])
        elif an['type'] == 'snow':
            layers = '<div class="snow" aria-hidden="true"></div>'
    if anim: layers = anim_layers(P, name) + frame_layers(P, name) + layers + owl_hits(name)
    return f'<div class="eng" style="aspect-ratio:{w}/{h}">{img}{layers}</div>'

SPOT_ANIM = {'kniga': 'float', 'tablichka': 'tilt', 'klyuchi': 'swing', 'rostok': 'sway', 'varezhka': 'tap',
             'podushka': 'squish', 'botinki': 'hop', 'lupa': 'peer', 'mozg': 'pulse', 'sklyanki': 'wobble',
             'truba': 'shake', 'shapka': 'snowfall', 'venik': 'sweep', 'zerkalo': 'glint', 'ulitka': 'peek',
             'venok': 'swing', 'schety': 'shake', 'zapiska': 'flutter', 'chaynik': 'rattle', 'kolokolchik': 'bell',
             'remen': 'wobble'}
def spot(P, name):
    kind = SPOT_ANIM.get(name.split('-')[-1], 'float')
    extra = '<div class="snow snow--spot" aria-hidden="true"></div>' if kind == 'snowfall' else ''
    extra += '<span class="glint" aria-hidden="true"></span>' if kind == 'glint' else ''
    return (f'<div class="spot" data-anim="{kind}"><img src="{P}assets/img/{name}.webp" width="640" height="640" alt="" '
            f'loading="lazy" decoding="async">{extra}</div>')

# ---------- общие куски страницы ----------
def head(P, title, desc, cls):
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#F8EDD7">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<link rel="icon" type="image/png" sizes="64x64" href="{P}assets/img/favicon.png?v={_ver('assets/img/favicon.png')}">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&family=PT+Serif:ital,wght@0,400;0,700;1,400;1,700&display=swap">
<link rel="stylesheet" href="{P}assets/site.css?v={VER_CSS}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{cls}" data-owls-total="{OWL_TOTAL}">
'''

def topbar(P, where):
    return f'''<header class="top">
  <div class="top__in">
    <a class="top__logo" href="{P or './'}" aria-label="Наказариум, на главную"><img src="{P}assets/img/logo.svg?v={_ver('assets/img/logo.svg')}" width="720" height="139" alt="Наказариум"></a>
    <span class="top__where">{esc(where)}</span>
    <button type="button" class="owlc" data-owl-counter aria-label="Охота на сов: правила и сколько найдено">{svg('owl', 'owlc__i')}<span><b data-owl-n>0</b> из {OWL_TOTAL}</span></button>
    <nav class="top__nav">
      <a class="top__link" href="{P}prolog/#oglavlenie">Все главы</a>
      <a class="btn btn--bal" href="#zapis">Записаться к психологу</a>
    </nav>
  </div>
</header>
'''

MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
SHORT = ['янв', 'февр', 'марта', 'апр', 'мая', 'июня', 'июля', 'авг', 'сент', 'окт', 'нояб', 'дек']
DOW = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс']
def booking(bal, P='../'):
    d0 = datetime.date.today() + datetime.timedelta(days=1)
    days = [d0 + datetime.timedelta(days=i) for i in range(6)]
    cells = ''.join(f'<button type="button" class="cell{" is-on" if i == 0 else ""}" data-date="{d.isoformat()}" aria-pressed="{"true" if i == 0 else "false"}">'
                    f'<b>{d.day} {SHORT[d.month - 1]}</b><small>{DOW[d.weekday()]}</small></button>' for i, d in enumerate(days))
    times = ''.join(f'<button type="button" class="cell cell--time{" is-on" if t == "12:00" else ""}" data-time="{t}" aria-pressed="{"true" if t == "12:00" else "false"}">{t}</button>'
                    for t in ['10:00', '12:00', '14:00', '16:00', '18:00', '20:00'])
    first = f'{days[0].day} {MONTHS[days[0].month - 1]}, 12:00'
    return f'''<section class="book" id="zapis" aria-labelledby="book-h">
  <div class="book__in wrap">
    <div class="book__offer">
      {svg('balansity', 'book__logo')}
      <h2 class="book__h" id="book-h">{txt(bal[0])}</h2>
      <p class="book__p">{txt(bal[1])}</p>
    </div>
    <div class="book__widget" data-book>
      <p class="book__price"><b>1&nbsp;800&nbsp;₽</b> <s>5&nbsp;000&nbsp;₽</s></p>
      <button type="button" class="owl-hit owl-hit--book" data-owl="zapis" aria-label="Сова"><img src="{P}assets/img/owl50.webp" width="240" height="240" alt="" loading="lazy" decoding="async"></button>
      <p class="book__lbl">Дата</p>
      <div class="cells cells--dates" data-dates>{cells}</div>
      <p class="book__lbl">Время, по вашему часовому поясу</p>
      <div class="cells cells--times" data-times>{times}</div>
      <a class="book__btn" href="https://balansity.ru/discipline" target="_blank" rel="noopener">Записаться на <span data-sel>{first}</span></a>
      <p class="book__note">Бесплатная отмена за 24 часа.</p>
    </div>
  </div>
</section>
'''

def footer(P):
    return f'''<footer class="foot">
  <div class="wrap foot__in">
    <p class="foot__logos">{svg('nen', 'foot__nen')}<span>×</span>{svg('balansity', 'foot__bal')}</p>
    <p class="foot__name"><img src="{P}assets/img/logo-light.svg?v={_ver('assets/img/logo-light.svg')}" width="720" height="139" alt="Наказариум"></p>
    <p class="foot__p">Курс НЭН и&nbsp;психологов «Балансити» о&nbsp;том, как наказывать детей без ремня, крика и&nbsp;стыда.</p>
    <p class="foot__p">Реклама. ООО «…», ИНН …, erid … (маркировку пришлет «Балансити»).</p>
  </div>
</footer>
'''

PLAY = '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.2Q6.5 4 8.37 5.15L17.63 10.85Q19.5 12 17.63 13.15L8.37 18.85Q6.5 20 6.5 17.8Z"/></svg>'
PAUSE = '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="4.5" width="4" height="15" rx="1.5"/><rect x="14" y="4.5" width="4" height="15" rx="1.5"/></svg>'
def mmss(s): s = int(round(s)); return f'{s // 60}:{s % 60:02d}'
def player(P, key, label):
    dur = MEDIA['durs'][key]
    peaks = ','.join(map(str, MEDIA['peaks'][key]))
    return f'''<div class="player" data-player data-key="{key}" data-dur="{dur}" data-peaks="{peaks}">
  <button class="player__btn" type="button" aria-label="Слушать" data-play>{PLAY}{PAUSE}</button>
  <div class="player__mid">
    <p class="player__meta"><span>{esc(label)}</span><span class="player__time"><span data-cur>0:00</span> из {mmss(dur)}</span></p>
    <canvas class="player__wave" data-wave role="slider" tabindex="0" aria-label="Перемотка" aria-valuemin="0" aria-valuemax="{int(dur)}" aria-valuenow="0"></canvas>
  </div>
  <button class="player__speed" type="button" data-speed aria-label="Скорость">1×</button>
  <audio preload="none" src="{P}assets/audio/{key}.mp3"></audio>
</div>
'''

def tabbar(P):
    return f'''<nav class="tabbar" aria-label="Разделы">
  <a class="tab" href="{P}prolog/#oglavlenie">{svg('book', 'tab__i')}<span>Главы</span></a>
  <button class="tab" type="button" data-listen>{svg('headphones', 'tab__i')}<span>Слушать</span></button>
  <a class="tab tab--bal" href="#zapis">{svg('balansity-mark', 'tab__i')}<span>Психолог</span></a>
</nav>
'''

OWL_RULES = ('В Наказариуме спрятаны {n} сов. Заметили сову — нажмите на нее, и счетчик прибавит единицу. '
             'Искать можно в любом порядке, браузер все запомнит. '
             'Победителя выберем рандомайзером среди всех, кто выложит грамоту в комментарии к посту о розыгрыше.')
GRAMOTA = 'Податель сего сыскал в Наказариуме всех {n} сов, ни единой не пропустив, и тем явил, что курс прочел от корки до корки.'

def owl_dialog():
    return f'''<div class="owld" data-owl-dialog hidden>
  <div class="owld__box" role="dialog" aria-modal="true" aria-labelledby="owld-h">
    <button type="button" class="owld__x" data-owl-close aria-label="Закрыть">×</button>
    <div data-owl-rules>
      <p class="owld__h" id="owld-h">Найдите всех сов</p>
      <p class="owld__p">{txt(OWL_RULES.format(n=OWL_TOTAL))}</p>
      <p class="owld__n">Найдено: <b data-owl-n>0</b> из {OWL_TOTAL}</p>
      <p class="owld__small">Найденные совы запоминаются в этом браузере.</p>
    </div>
    <div class="owld__gram" data-owl-gramota hidden>
      <p class="owld__title">Грамота искателя сов</p>
      <p class="styl">{txt(GRAMOTA.format(n=OWL_TOTAL), True)}</p>
      <p class="owld__code">Номер искателя: <b data-owl-code></b></p>
      <p class="owld__date" data-owl-date></p>
      <p class="owld__small">Сделайте скриншот и выложите его в комментарии к посту о розыгрыше.</p>
    </div>
  </div>
</div>
<div class="owlt" data-owl-toast role="status" aria-live="polite" hidden></div>
'''

def tail(P):
    return owl_dialog() + f'<script src="{P}assets/site.js?v={VER_JS}" defer></script>\n</body>\n</html>\n'

def tile(P, n, wide=False, cls=''):
    c = CH[n]
    toc = DATA['toc'][n - 1]
    return (f'<a class="tile{" tile--wide" if wide else ""} {cls}" href="{P}glava-{n}/">'
            f'<div class="tile__img">{picture(P, c["header"], sizes="(min-width:1200px) 864px, 100vw", anim=False)}</div>'
            f'<div class="tile__txt"><p class="tile__num">Глава {WORD[n]}</p><p class="tile__title">{txt(c["title"])}</p>'
            f'<p class="tile__desc">{txt(toc["desc"])}</p></div></a>')


def expert_html(paras):
    """Слово Натальи: крупно только первая фраза, как во вводной в макете; остальное обычным кеглем."""
    first = paras[0]
    m = re.search(r'(?<=[.!?…])\s+(?=[А-ЯA-Z«])', first)
    lead, rest = (first[:m.start()], first[m.end():]) if m and len(first) > 200 else (first, '')
    out = [f'<p class="ex ex--lead">{txt(lead)}</p>']
    if rest: out.append(f'<p class="ex">{txt(rest)}</p>')
    out += [f'<p class="ex">{txt(p)}</p>' for p in paras[1:]]
    return ''.join(out)

# ---------- тело главы ----------
class Body:
    def __init__(self, P, n):
        self.P, self.n, self.h = P, n, []
        self.sec_open = False
        self.wide_i = n % 3
        self.doc_i = n % 2

    def open_sec(self, cls='sec', h2=None, acc=None, extra=''):
        self.close_sec()
        self.h.append(f'<section class="{cls}"{extra}><div class="wrap">')
        if h2:
            self.h.append(f'<h2 class="h2">{with_acc(txt(h2), acc)}</h2>')
        self.sec_open = True

    def close_sec(self):
        if self.sec_open:
            self.h.append('</div></section>')
            self.sec_open = False

    def row(self, side, inner, cls=''):
        desk = ' side--desk' if any(f'/{n}.webp' in side for n in SPOT_DESK_ONLY) else ''
        side_html = f'<aside class="side{desk}">{side}</aside>' if side else '<div class="side side--empty"></div>'
        self.h.append(f'<div class="row {cls}">{side_html}<div class="txt">{inner}</div></div>')

    def full(self, name, cls='plate--full'):
        self.close_sec()
        self.h.append(f'<figure class="plate {cls}">{picture(self.P, name)}</figure>')

def fact_html(f):
    return f'<div class="fact"><p class="fact__num">{esc(f[1])}</p><p class="fact__cap">{txt(f[2])}</p></div>'

def side_img(P, name):
    return f'<div class="side-img">{picture(P, name, sizes="(min-width:1200px) 416px, (min-width:768px) 208px, 100vw")}</div>'

def styl_block(b, P):
    total = sum(len(plain(x)) for x in b['paras'])
    italic = total < 220
    title = b.get('title') or ''
    below = title.startswith('Из ')
    parts = []
    if title and not below: parts.append(f'<p class="doc__title">{txt(title, True)}</p>')
    for k, p in enumerate(b['paras']):
        s = plain(p)
        if b['t'] == 'statutes': s = f'{k + 1}. {s}'
        parts.append(f'<p class="styl{" styl--i" if italic else ""}">{txt(s, True)}</p>')
    if title and below: parts.append(f'<p class="doc__src">{txt(title, True)}</p>')
    return ''.join(parts)

def render_body(P, n):
    c = CH[n]
    bl = [dict(b, i=i) for i, b in enumerate(c['blocks'])]
    for (cn, name), before in MOVE_IMG.items():
        if cn != n: continue
        k = next(j for j, b in enumerate(bl) if b['t'] == 'img' and b['img'] == name)
        b = bl.pop(k)
        t = next(j for j, x in enumerate(bl) if x['i'] == before)
        bl.insert(t, b)
    fact = FACT[n]
    spots = {a: name for a, name in SPOTS.get(n, [])}
    h2s = H2ACC[n]; h2_i = 0
    out = Body(P, n)
    out.open_sec('sec sec--intro')
    pending = None
    first_p = True
    last_h2_index = max((j for j, b in enumerate(bl) if b['t'] == 'h2'), default=-1)
    j = 0
    while j < len(bl):
        b = bl[j]; t = b['t']
        if t == 'h2':
            final = n in FINAL_LEFT and j == last_h2_index
            out.open_sec('sec sec--final' if final else 'sec', b['html'], h2s[h2_i]); h2_i += 1
            j += 1; continue
        if t in ('p', 'ul', 'ol'):
            run = []
            k = j
            while k < len(bl) and bl[k]['t'] in ('p', 'ul', 'ol'):
                if k != j and (bl[k]['i'] in spots or bl[k]['i'] == fact[0]): break
                run.append(bl[k]); k += 1
            side = ''
            if pending: side = side_img(P, pending); pending = None
            elif n == 1 and j == 0 and c.get('epigraph'):
                side = f'<div class="epi"><p class="epi__t">{txt(c["epigraph"]["text"], True)}</p><p class="epi__src">{txt(c["epigraph"]["src"])}</p></div>'
            elif any(r['i'] == fact[0] for r in run): side = fact_html(fact)
            elif any(r['i'] in spots for r in run): side = spot(P, spots[next(r['i'] for r in run if r['i'] in spots)])
            inner = []
            for r in run:
                if r['t'] == 'p':
                    s = fix(r['html'])
                    cls = ''
                    if first_p and len(plain(s)) >= 200: cls = ' class="dropcap"'
                    if len(plain(s)) >= 200: first_p = False
                    inner.append(f'<p{cls}>{rich(s)}</p>')
                else:
                    tag = r['t']
                    items = ''.join(f'<li>{rich(x)}</li>' for x in r['items'])
                    inner.append(f'<{tag} class="list">{items}</{tag}>')
            out.row(side, ''.join(inner))
            j = k; continue
        if t == 'callout':
            h_ = re.sub(r'(обратиться[\s\xa0]+за[\s\xa0]+консультацией[\s\xa0]+к[\s\xa0]+психологу)', r'<a href="#zapis">\1</a>', b['html'], count=1)
            h_ = re.sub(r'(В[\s\xa0]+)(«Балансити»)', r'\1<a href="https://balansity.ru/discipline">\2</a>', h_, count=1)
            out.row('', f'<div class="bal-box">{svg("balansity", "bal-box__logo")}<p class="callout">{rich(h_)}</p></div>', 'row--callout')
            j += 1; continue
        if t == 'img':
            name = b['img']
            nxt = bl[j + 1] if j + 1 < len(bl) else None
            if (b['shape'] == 'square' or name in SIDE_IMG) and nxt and nxt['t'] in ('p', 'ul', 'ol'):
                pending = name; j += 1; continue
            if b['shape'] == 'square' and nxt and nxt['t'] == 'doc' and not nxt.get('img'):
                nxt['img'] = name; j += 1; continue
            if b['shape'] == 'square':
                out.h.append(f'<figure class="plate plate--square">{picture(P, name, sizes="(min-width:1200px) 640px, 100vw")}</figure>')
                j += 1; continue
            mode = IMG_MODE.get(name) or ['full', 'offset', 'inset'][out.wide_i % 3]
            out.wide_i += 1
            if mode == 'full':
                out.full(name); out.open_sec('sec sec--cont')
            else:
                out.h.append(f'<figure class="plate plate--{mode}">{picture(P, name, sizes="(min-width:1200px) 1312px, 100vw")}</figure>')
            j += 1; continue
        if t in ('doc', 'statutes', 'indulgence'):
            inner = styl_block(b, P)
            name = b.get('img')
            if not name:
                out.row('', f'<div class="doc__txt">{inner}</div>', 'row--styl')
            elif name in DOC_SIDE:  # стилизация сразу под заглавной гравюрой: текст отдельно, картинка уходит к следующему абзацу
                out.row('', f'<div class="doc__txt">{inner}</div>', 'row--styl')
                pending = name
            else:
                side = 'doc--left' if out.doc_i % 2 == 0 else 'doc--right'
                out.doc_i += 1
                out.h.append(f'<div class="doc {side}"><div class="doc__img">{picture(P, name, sizes="(min-width:1200px) 608px, (min-width:768px) 368px, 100vw")}</div>'
                             f'<div class="doc__txt">{inner}</div></div>')
            j += 1; continue
        if t == 'expert':
            out.open_sec('sec sec--expert')
            who = (f'<div class="who"><img class="who__img" src="{P}assets/img/natalia.webp" width="240" height="240" alt="Наталья Кисельникова" loading="lazy">'
                   f'<p class="who__name">{esc(b["name"])}</p><p class="who__role">{txt(b["role"])}</p></div>')
            inner = expert_html([natfix(plain(x)) for x in b['paras']])
            out.row(who, inner, 'row--expert')
            out.open_sec('sec sec--cont')
            j += 1; continue
        if t == 'defs':
            items = ''.join(f'<div class="def"><p class="def__term">{esc(x["term"])}</p><p>{rich(x["html"])}</p></div>' for x in b['items'])
            out.row('', f'<div class="box defs">{items}</div>')
            j += 1; continue
        if t == 'chronicle':
            items = []
            for it in b['items']:
                if it['k'] == 'entry':
                    items.append(f'<div class="chron__e"><p class="chron__y">{esc(it["year"])}</p><p class="styl">{txt("В лето " + it["old"] + "-е " + plain(it["html"]), True)}</p></div>')
                else:
                    items.append(f'<p class="chron__n">{rich(it["html"])}</p>')
            out.row(side_img(P, b['img']), f'<h3 class="chron__h">{txt(b["title"], True)}</h3>{"".join(items)}', 'row--chron')
            j += 1; continue
        if t == 'copy':
            text = plain(b['text'] if b.get('text') else b['html'])
            out.row('', f'''<div class="box share" data-share-box>
  <p class="share__t" data-share-text>{txt(text)}</p>
  <div class="share__btns">
    <button class="btn" type="button" data-share>Отправить в чат</button>
    <a class="btn" data-share-alt href="https://t.me/share/url?url={SITE_URL}&amp;text={html.escape(text)}" target="_blank" rel="noopener">Отправить в Telegram</a>
    <a class="btn btn--ghost" data-share-alt href="https://wa.me/?text={html.escape(text)}" target="_blank" rel="noopener">В WhatsApp</a>
  </div>
</div>''')
            j += 1; continue
        if t == 'log':
            rows = []
            for it in b['items']:
                rep = f'<p class="log__r">{rich(it["reply"])}</p>' if it.get('reply') else ''
                rows.append(f'<div class="log__row"><span class="log__t">{esc(it["time"])}</span><div class="log__x"><p>{rich(it["html"])}</p>{rep}</div></div>')
            out.row('', f'<div class="log">{"".join(rows)}</div>')
            j += 1; continue
        if t == 'quiz':
            tasks = []
            for k, task in enumerate(b['tasks']):
                why = QUIZ_WHY.get((n, k), {})
                opts = ''.join(f'<button type="button" class="quiz__opt" data-k="{o["k"]}" aria-expanded="false"><span class="quiz__k">{o["k"]}</span>'
                               f'<span class="quiz__body"><span>{rich(o["html"])}</span><span class="quiz__why" hidden>{why_html(why.get(o["k"], ""))}</span></span></button>' for o in task['opts'])
                tasks.append(f'<div class="quiz__task" data-right="{task["right"]}"><p class="quiz__q">{k + 1}. {txt(task["q"])}</p>{opts}</div>')
            out.row('', f'<div class="quiz" data-quiz>{"".join(tasks)}</div>')
            j += 1; continue
        raise ValueError(t)
    out.close_sec()
    return ''.join(out.h)

# ---------- страница главы ----------
def chapter_page(n):
    P = '../'
    c = CH[n]
    title = f'Глава {n}. {c["title"]} · Наказариум'
    h = [head(P, title, c['desc'], 'page page--chapter'), topbar(P, f'Глава {n}'), '<main>']
    h.append(f'''<section class="hero"><div class="wrap">
  <p class="kicker">Глава {WORD[n]}</p>
  <h1 class="h1">{with_acc(txt(c["title"]), H1ACC[n])}</h1>
  <p class="hero__sub">{txt(c["sub"], True)}</p>
</div></section>''')
    h.append(f'<figure class="plate plate--full plate--head">{picture(P, c["header"], eager=True)}</figure>')
    h.append(render_body(P, n))
    h.append(booking(c['bal']))
    if n < 9:
        h.append(f'<section class="sec sec--next" aria-label="Следующая глава"><div class="wrap"><p class="owl-left" data-owl-left hidden></p>{tile(P, n + 1, wide=True)}</div></section>')
    h.append('</main>')
    h.append(footer(P))
    h.append(player(P, f'glava-{n}', 'Аудиоверсия главы'))
    h.append(tabbar(P))
    h.append(tail(P))
    return '\n'.join(h)

# ---------- пролог (тексты из макета в Фигме) ----------
PROLOG = {
    'h1': 'Почему НЭН, издание, которое против ремня, решило научить вас наказывать детей',
    'h1acc': ['НЭН', 'наказывать детей'],
    'epi': 'Наказанье коренье имеет горько, а плод сладок.',
    'epi_src': '«Пчела», сборник изречений, XIV век',
    'note': 'Не пугайтесь. В XIV веке «наказанье» значило «учение», и эта фраза — древнерусский перевод греческого изречения о том, что учиться трудно, зато потом хорошо. Как слово, которое значило «учить», стало означать «пороть», мы расскажем в первой главе.',
    'scene': ['Пятница, семь вечера, супермаркет у дома. Ваш четырехлетний сын лежит на полу между кассой и стойкой с жвачкой и требует киндер. Киндер должен быть с бегемотом, потому что с бегемотом — это другое. Очередь вздыхает так слаженно, будто репетировала, и вокруг вас сам собой собирается консилиум. Пенсионерка с тележкой советует ремень («Мы своих пороли, и ничего, все людьми выросли»). Девушка в льняном комбинезоне шепчет, что надо назвать его чувства. Охранник ничего не советует, но смотрит так, что у вас начинает чесаться совесть.',
              'Вы делаете все по книжке: садитесь на корточки, ловите взгляд и говорите: «Ты злишься, потому что очень хочешь шоколадку». Сын с вами полностью согласен. Да, злится. Да, очень хочет. Через двадцать минут вы выходите из магазина с киндером, второй шоколадкой «для сестры» (сестры у него, между прочим, нет) и смутным ощущением, что вас только что развели на переговорах. Остроумный ответ пенсионерке вы сочините в три часа ночи, а вот что пошло не так, не поймете и тогда.'],
    'gram': 'Аще чадо твое возляжет посреди торгового ряда и возопиет о сладости заморской, не бий его, ниже покупай ему сладость ту. Но стой при нем яко столп, глаголи кротко и жди, доколе вопль его не утихнет. Сие есть наказание, а прочее — суета.',
    'gram_src': 'Из Наказной грамоты родителю, лета 7535-го',
    'h2a': 'Между ремнем и вседозволенностью', 'h2a_acc': 'ремнем',
    'fact': ('61%', 'россиян в детстве наказывали физически'),
    'a': ['Если вы узнали себя, значит, вы типичный современный родитель. В детстве вас, скорее всего, наказывали физически (по опросу «Михайлов и партнеры. Аналитика», так было с 61% россиян). Вы поклялись, что своих детей пальцем не тронете, прочитали три книжки про мягкое родительство и теперь не очень понимаете, почему главный в вашей семье — человек ростом с табуретку.',
          'Мягкое родительство пришло к нам как противоядие от ремня, и идея у него прекрасная: уважать ребенка, говорить о чувствах, не бить и не унижать. Но пока эта идея путешествовала по соцсетям, у нее где-то по дороге отвалилась вторая половина — границы. Мягкость превратилась во вседозволенность, а родители — в обслуживающий персонал с функцией валидации эмоций (круглосуточно, без выходных, отпуск не предусмотрен).'],
    'b': ['Теперь маятник качнулся обратно. В тиктоке завирусилось FAFO-воспитание, что на русский переводится примерно как «твори фигню — узнаешь, что будет». Американский опрос, который пересказывала New York Post, показал, что из молодых родителей-зумеров (а их, как утверждают авторы опроса, первыми растили «мягко») так же воспитывают своих детей только треть. В родительских чатах снова звучит «нас пороли, и мы выросли нормальными». Около 60% россиян, по тому же опросу «Михайлов и партнеры», считают физическое наказание допустимым «в определенных ситуациях».',
          'Проблема, между прочим, старше миллениалов лет на пятьдесят. В 1937 году Антон Макаренко в лекциях для родителей описал «авторитет доброты»: мама и папа все разрешают, боятся любого конфликта, готовы на что угодно ради мира в семье, и очень скоро дети начинают ими командовать. Макаренко назвал этот вид авторитета самым неумным. Мягкое родительство без границ придумали вовсе не миллениалы, им просто достался более симпатичный ребрендинг.'],
    'b_out': 'Так мы и оказались между двумя лагерями. В одном предлагают ремень, в другом — назвать чувства ребенка, пока он кусает вас за ногу. Оба лагеря уверены, что третьего не дано, а этот курс как раз про третье.',
    'h2b': 'Бить нельзя. А что можно?', 'h2b_acc': 'А что можно?',
    'c': ['НЭН давно и громко против физических наказаний. В 2018 году мы объявили об этом официально, в 2021-м запустили спецпроект «Хватит бить детей». Под каждым нашим текстом про шлепки собирается одна и та же очередь комментаторов (подозреваем, та самая, что вздыхала у кассы) с аргументом «меня отец порол, и я вырос человеком». Наша позиция за эти годы не сдвинулась ни на сантиметр: бить детей нельзя. Кричать на них, стыдить и неделями молчать в ответ на проступок тоже нельзя.',
          'Но у любого родителя, который с этим согласен, рано или поздно появляется следующий вопрос: «Хорошо, бить нельзя. А что можно?» Что делать, когда ребенок в пятый раз за вечер швыряет тарелку, лупит сестру или врет про домашку? Понимать его чувства прекрасно, но тарелки от понимания целее не становятся.',
          'Отсюда и название, которое наверняка кого-нибудь возмутит. Мы назвали курс «Как правильно наказывать детей» не ради скандала (ну, не только ради него). Слово «наказание» долго означало совсем не порку. В словаре древнерусского языка «наказание» — это обучение, воспитание, наставление, а Даль в XIX веке помечал «ученье или наука, обученье» как старое значение этого слова. Наказать значило научить. Со временем значение «кара» вытеснило первое, и мы собираемся вернуть слову его старый смысл.'],
    'thesis': 'Наказание не равно насилию.',
    'thesis_p': 'Наказание в нашем смысле — это то, что помогает ребенку понять правило и в следующий раз поступить иначе. Все, что просто причиняет боль, страх или стыд, наказанием мы не считаем и будем повторять это в каждой главе (можете проверять!).',
    'about': 'Курс Наказариум мы сделали вместе с психологами «Балансити» и главным методологом сервиса Натальей Кисельниковой. Мы собрали больше 70 источников: от Домостроя и словаря Даля до метаанализов, в которых участвовали больше 160 тысяч детей. Нам было важно, чтобы за каждым советом стояли исследования и ни один из них не держался на аргументе «нас так растили». Там, где ученые спорят между собой, мы покажем спор.',
    'final': 'Ложиться на пол в супермаркете ребенок после курса, скорее всего, не перестанет (по крайней мере, сразу). Но в следующий раз вы сядете рядом на корточки, спокойно скажете, что киндера сегодня не будет, и подождете (минуты четыре, хотя по ощущениям — примерно до конца XIV века). А потом он встанет, отряхнет колени и спросит, можно ли ему самому приложить карту к терминалу.',
    'bal': ['Что делать именно с вашим ребенком, подскажет детский психолог',
            'На первой встрече в «Балансити» расскажите, что у вас идет не по книжке, и вместе решите, как с этим быть.'],
    'toc': 'Оглавление сея книги, в ней же писано, како чад наказывати',
}

def prolog_page():
    P = '../'
    pr = PROLOG
    expert = next(b for b in CH[0]['blocks'] if b['t'] == 'expert')
    h1 = txt(pr['h1'])
    for a in pr['h1acc']: h1 = with_acc(h1, a)
    ex = expert_html([natfix(plain(x)) for x in expert['paras']])
    who = (f'<div class="who"><img class="who__img" src="{P}assets/img/natalia.webp" width="240" height="240" alt="Наталья Кисельникова" loading="lazy">'
           f'<p class="who__name">{esc(expert["name"])}</p><p class="who__role">{txt(expert["role"])}</p></div>')
    tiles = ''.join(tile(P, n, wide=n in (1, 9), cls=f'tile--n{n}') for n in range(1, 10))
    gram = txt(pr['gram'], True)
    body = f'''<section class="hero hero--prolog"><div class="wrap">
  <h1 class="h1">{h1}</h1>
  <div class="row row--hero">
    <aside class="side"><div class="epi"><p class="epi__t">{txt(pr["epi"], True)}</p><p class="epi__src">{txt(pr["epi_src"])}</p></div></aside>
    <div class="txt"><p class="note">{txt(pr["note"])}</p></div>
  </div>
</div></section>
<figure class="plate plate--full plate--head">{picture(P, 'pro-ryad', eager=True)}</figure>
<section class="sec sec--intro"><div class="wrap">
  <div class="row"><div class="side side--empty"></div><div class="txt"><p class="dropcap">{txt(pr["scene"][0])}</p><p>{txt(pr["scene"][1])}</p></div></div>
  <div class="doc doc--left"><div class="doc__img">{picture(P, 'pro-stolpA', sizes="(min-width:1200px) 608px, (min-width:768px) 368px, 100vw")}</div>
    <div class="doc__txt"><p class="styl styl--i">{gram}</p><p class="doc__src">{txt(pr["gram_src"], True)}</p></div></div>
</div></section>
<section class="sec"><div class="wrap">
  <h2 class="h2">{with_acc(txt(pr["h2a"]), pr["h2a_acc"])}</h2>
  <div class="row"><aside class="side">{fact_html(("", pr["fact"][0], pr["fact"][1]))}</aside><div class="txt">{"".join(f"<p>{txt(p)}</p>" for p in pr["a"])}</div></div>
  <figure class="plate plate--offset">{picture(P, 'pro-tabur', sizes="(min-width:1200px) 864px, 100vw")}</figure>
  <div class="row"><div class="side side--empty"></div><div class="txt">{"".join(f"<p>{txt(p)}</p>" for p in pr["b"])}<p class="lead">{txt(pr["b_out"])}</p></div></div>
</div></section>
<section class="sec sec--belt"><div class="wrap">
  <div class="belt-phone">{spot(P, 'pro-spot-remen')}</div>
  <h2 class="h2">{with_acc(txt(pr["h2b"]), pr["h2b_acc"])}</h2>
  <div class="row"><aside class="side side--belt">{spot(P, 'pro-spot-remen')}</aside><div class="txt">{"".join(f"<p>{txt(p)}</p>" for p in pr["c"])}</div></div>
</div></section>
<section class="thesis"><div class="wrap"><p class="thesis__h">{txt(pr["thesis"])}</p><p class="thesis__p">{txt(pr["thesis_p"])}</p></div></section>
<section class="sec sec--cont"><div class="wrap"><div class="row"><div class="side side--empty"></div><div class="txt"><p>{txt(pr["about"])}</p></div></div></div></section>
<section class="sec sec--expert"><div class="wrap"><div class="row row--expert"><aside class="side">{who}</aside><div class="txt">{ex}</div></div></div></section>
<section class="sec"><div class="wrap">
  <div class="doc doc--left doc--final"><div class="doc__img">{picture(P, 'pro-stolpB', sizes="(min-width:1200px) 608px, (min-width:768px) 368px, 100vw")}</div>
    <div class="doc__txt"><p class="lead">{txt(pr["final"])}</p></div></div>
</div></section>
{booking(pr["bal"])}
<section class="sec sec--toc" id="oglavlenie"><div class="wrap">
  <h2 class="h2 h2--i">{txt(pr["toc"], True)}</h2>
  <p class="owl-left" data-owl-left hidden></p>
  <div class="tiles">{tiles}</div>
</div></section>'''
    return '\n'.join([head(P, 'Пролог · Наказариум', 'Почему НЭН, издание, которое против ремня, решило научить вас наказывать детей.', 'page page--prolog'),
                      topbar(P, 'Пролог'), '<main>', body, '</main>', footer(P), player(P, 'prolog', 'Аудиоверсия пролога'), tabbar(P), tail(P)])

# ---------- главная (30.11: текст согласован с Анастасией в чате, второй вариант лида) ----------
HOME = {
    'title': 'Наказариум',
    'sub': 'Как правильно наказывать детей',
    'joint': 'Совместный курс НЭН и психологического сервиса «Балансити»',
    'lead': 'Ребенок лежит на полу у кассы и требует киндер? Нет, это нормально. Ненормально, когда у взрослого на этот случай всего два варианта: ремень или киндер. Мы нашли третий и еще несколько.',
    'lead2': 'Все они про наказание, только в старом смысле слова: когда-то «наказать» значило «научить». Вы будете наказывать так, чтобы ребенок понимал, что натворил, и в следующий раз поступал иначе. А сами перестанете чувствовать себя то надзирателем, то заложником.',
    'learn': 'Чему вы научитесь',
    'learn_big': 'Ремень останется на штанах, а ребенок — в рамках', 'learn_acc': 'в рамках',
    'items': [
        ('Говорить «нет» один раз', 'И не сдавать его на пятой минуте нытья. Поначалу скандалов станет больше, и мы объясним, почему это хороший знак (честно).'),
        ('Наказывать так, чтобы ребенок понимал за что', 'Вместо «лишу телефона до конца жизни» вы выберете последствие, которое связано с проступком и которое вам по силам выполнить. И помиритесь в тот же вечер.'),
        ('Останавливаться за секунду до крика', 'Крик, угрозы и молчание «пока не извинишься» действуют на ребенка почти как ремень. Разберемся почему и что делать, когда очень хочется заорать.'),
        ('Хвалить и критиковать так, чтобы ребенок слышал', '«Умничка» и «ты что, считать не умеешь?» одинаково мало чему учат. После хорошего замечания ребенку хочется не спорить, а попробовать еще раз.'),
    ],
    'frame': ('Вы все равно иногда будете срываться.', 'Нет, это нормально.', 'Мы покажем, как потом извиниться и помириться, не посыпая голову пеплом до пенсии.'),
    'uncle': 'А еще за праздничным столом обязательно найдется родственник, который скажет: «Меня пороли, и я вырос нормальным». Теперь вам будет что ему ответить, причем сразу, а не в три часа ночи. Для семейного чата есть готовая шпаргалка.',
    'who_h': 'Кто сделал курс',
    'who_lead': 'Наказариум — совместный курс НЭН и психологического сервиса «Балансити».',
    'nen': 'НЭН («Нет, это нормально») десять лет пишет для родителей: про сон, истерики, школу, подростков и все, о чем неловко спросить даже в родительском чате. Против ремня мы выступаем с 2018 года, а в 2021-м запустили спецпроект «Хватит бить детей». И под каждым таким текстом нас спрашивали: «Хорошо, бить нельзя. А что можно?» Наказариум — ответ на этот вопрос.',
    'audio': 'Аудиоверсию курса читает издатель НЭН Анастасия Хачатурова. Каждую главу можно слушать в наушниках, пока везете ребенка в сад или стоите в очереди к той самой кассе.',
    'bal': 'Психологи «Балансити» работают с детьми от рождения до 18 лет и с их родителями: помогают, когда ребенок не слушается, конфликтует, замкнулся или не хочет в школу, а сами родители выгорели и винят себя. В команду берут одного кандидата из пятидесяти.',
    'nat': 'Наталья Кисельникова, кандидат психологических наук и главный методолог «Балансити», вместе с нами отбирала исследования для курса, вычитала каждую главу и в каждой оставила свой комментарий.',
    'bridge': 'Мы объясняем, как устроено наказание, а как применить это к вашим утренним сборам, мультикам и урокам, можно разобрать на консультации.',
    'hunt_seo': 'Розыгрыш «Найди всех сов»',
    'hunt_h': 'Пора всем узнать, какой должна быть сова',
    'hunt_acc': 'какой должна быть сова',
    'hunt_p': [
        'Мы спрятали в Наказариуме 50 сов. Найдите всех, и вы участвуете в розыгрыше.',
        'Есть одна зеленая сова, которая годами воспитывает взрослых людей. Сначала она мило напоминает о себе, потом давит на чувство вины, а потом пишет, что напоминания, видимо, не помогают, и больше она беспокоить, конечно, не будет. Кстати, в четвертой главе мы объясняем, почему так нельзя с детьми.',
        'Наши совы никого не стыдят. Они сидят в гравюрах и ждут, пока их заметят, а если не заметите, обижаться не станут (ну, разве что одна).',
    ],
    'hunt_rules_h': 'Как участвовать',
    'hunt_rules': [
        'Нашли сову — нажмите на нее. Она отметится кружком, а счетчик с совой прибавит единицу.',
        'Ищите в любом порядке и в сколько угодно заходов: браузер запомнит, сколько сов вы уже нашли.',
        'Победителя выберем рандомайзером среди всех, кто выложит грамоту в комментарии к посту о розыгрыше.',
    ],
    'start': 'С чего начать',
    'pro_desc': 'О супермаркете, ремне и о том, почему мы рискнули так назвать курс.',
    'bar': ('Совместный курс НЭН и «Балансити» о наказании, которое учит', 'Курс НЭН и «Балансити»'),
}

def float_bar(P, href):
    """Плавающая строка вместо россыпи кнопок: название, одна строка о курсе, одна кнопка.
    На телефоне строка короче. Прячется, пока на экране запись к психологу."""
    hb = HOME['bar']
    return f'''<div class="fbar" data-fbar>
  <div class="fbar__in">
    <p class="fbar__txt"><span class="fbar__name"><img src="{P}assets/img/logo-light.svg?v={_ver('assets/img/logo-light.svg')}" width="720" height="139" alt="Наказариум"></span><span class="fbar__line fbar__line--desk">{txt(hb[0])}</span><span class="fbar__line fbar__line--mob">{txt(hb[1])}</span></p>
    <a class="fbar__btn" href="{href}">Начать курс</a>
  </div>
</div>
'''

def home_page():
    P = ''
    hm = HOME
    items = ''.join(f'<div class="learn__i"><h3 class="learn__h">{txt(h)}</h3><p>{txt(p)}</p></div>' for h, p in hm['items'])
    fr = hm['frame']
    pro = CH[0]
    body = f'''<section class="home-top">
  <p class="home-top__logos" aria-label="НЭН и «Балансити»">{svg('nen', 'home-top__nen')}<span aria-hidden="true">×</span>{svg('balansity', 'home-top__bal')}</p>
  <h1 class="home-top__h1"><img src="{P}assets/img/logo.svg?v={_ver('assets/img/logo.svg')}" width="720" height="139" alt="{esc(hm["title"])}"></h1>
  <p class="home-top__sub">{with_acc(txt(hm["sub"]), 'наказывать')}</p>
</section>
<figure class="plate plate--full plate--head cover">{picture(P, 'cover', alt='Мама с крыльями сидит с ремнем на коленях, рядом мальчик пишет пером в книге, над ними летит сова с половником', eager=True)}</figure>
<section class="sec sec--home-lead"><div class="wrap">
  <div class="row row--home">
    <aside class="side"><p class="joint__t">{txt(hm["joint"])}</p></aside>
    <div class="txt"><p class="lead">{txt(hm["lead"])}</p><p>{txt(hm["lead2"])}</p></div>
  </div>
</div></section>
<section class="sec sec--learn"><div class="wrap">
  <h2 class="h2-seo">{txt(hm["learn"])}</h2>
  <p class="h2 h2--play">{with_acc(txt(hm["learn_big"]), hm["learn_acc"])}</p>
  <div class="learn">{items}</div>
  <div class="slip"><p class="slip__h">{txt(fr[0])} <span class="acc">{txt(fr[1])}</span></p><p class="slip__p">{txt(fr[2])}</p></div>
  <p class="lead uncle">{txt(hm["uncle"])}</p>
</div></section>
<figure class="plate plate--full plate--sep">{picture(P, 'ch9-sboy')}</figure>
<section class="sec sec--who"><div class="wrap">
  <h2 class="h2-seo">{txt(hm["who_h"])}</h2>
  <div class="row"><div class="side side--empty"></div><div class="txt">
    <p class="lead">{txt(hm["who_lead"])}</p><p>{txt(hm["nen"])}</p>
    <div class="nat nat--nen"><img class="nat__img nat__img--round" src="{P}assets/img/anastasia.webp?v={_imgver('anastasia')}" width="240" height="240" alt="Анастасия Хачатурова" loading="lazy"><p>{txt(hm["audio"])}</p></div>
    <p>{txt(hm["bal"])}</p>
    <div class="nat"><img class="nat__img" src="{P}assets/img/natalia.webp" width="240" height="240" alt="Наталья Кисельникова" loading="lazy"><p>{txt(hm["nat"])}</p></div>
    <p>{txt(hm["bridge"])}</p>
  </div></div>
</div></section>
{booking(PROLOG["bal"], P)}
<section class="hunt" id="sovy" aria-labelledby="hunt-h"><div class="wrap hunt__in">
  <div class="hunt__main">
    <h2 class="hunt__seo" id="hunt-h">{txt(hm["hunt_seo"])}</h2>
    <p class="hunt__h">{with_acc(txt(hm["hunt_h"]), hm["hunt_acc"])}</p>
    {"".join(f'<p class="hunt__p{" hunt__p--lead" if k == 0 else ""}">{txt(x)}</p>' for k, x in enumerate(hm["hunt_p"]))}
  </div>
  <div class="hunt__side">
    <p class="hunt__count">{svg('owl', 'hunt__owl')}<span>Найдено <b data-owl-n>0</b> из {OWL_TOTAL}</span></p>
    <p class="hunt__rh">{txt(hm["hunt_rules_h"])}</p>
    <ol class="hunt__rules">{"".join(f'<li>{txt(x)}</li>' for x in hm["hunt_rules"])}</ol>
  </div>
</div></section>
<section class="sec sec--start"><div class="wrap">
  <h2 class="h2-seo">{txt(hm["start"])}</h2>
  <a class="tile tile--wide tile--pro" href="{P}prolog/">
    <div class="tile__img">{picture(P, pro["header"], sizes="(min-width:1200px) 864px, 100vw", anim=False)}</div>
    <div class="tile__txt"><p class="tile__num">Пролог</p><p class="tile__title">{txt(PROLOG["h1"])}</p><p class="tile__desc">{txt(hm["pro_desc"])}</p></div>
  </a>
</div></section>'''
    return '\n'.join([head(P, 'Наказариум · Как правильно наказывать детей',
                           'Совместный курс НЭН и психологического сервиса «Балансити» о том, как наказывать детей, чтобы они учились, а не боялись.', 'page page--home'),
                      '<main>', body, '</main>', footer(P), float_bar(P, f'{P}prolog/'), tail(P)])

if __name__ == '__main__':
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(home_page())
    os.makedirs(os.path.join(ROOT, 'prolog'), exist_ok=True)
    open(os.path.join(ROOT, 'prolog', 'index.html'), 'w', encoding='utf-8').write(prolog_page())
    for n in range(1, 10):
        d = os.path.join(ROOT, f'glava-{n}'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(chapter_page(n))
    print('собрано: главная, пролог и 9 глав')
