"""Проверка ритма: где в главе картинки, цифры и виньетки и сколько знаков текста между ними.
Печатает разрывы длиннее LONG и слишком близкие соседства (меньше NEAR)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, '_build', 'content.json'), encoding='utf-8'))['chapters']
from plan import FACT, SPOTS
LONG, NEAR = 3600, 1100

def length(b):
    s = json.dumps(b, ensure_ascii=False)
    return len(re.sub(r'<[^>]+>', '', s)) - 40

def visuals(n):
    bl = C[n]['blocks']
    pos, ev = 0, [(0, 'гравюра ' + C[n]['header'])]
    fact = FACT[n][0]; spots = {a: i for a, i in SPOTS.get(n, [])}
    for i, b in enumerate(bl):
        t = b['t']
        if i == fact: ev.append((pos, f'цифра [{i}]'))
        if i in spots: ev.append((pos, f'виньетка {spots[i]} [{i}]'))
        if t == 'img' or (t in ('doc', 'statutes', 'indulgence', 'chronicle') and b.get('img')):
            ev.append((pos, f'{t} {b.get("img")} [{i}]'))
        if t == 'expert': ev.append((pos, f'Наталья [{i}]'))
        if t in ('defs', 'log', 'copy', 'quiz', 'doc') and not b.get('img'): ev.append((pos, f'блок {t} [{i}]'))
        pos += max(0, length(b)) if t not in ('img',) else 0
    ev.append((pos, 'конец'))
    return ev

if __name__ == '__main__':
    for n in range(1, 10):
        ev = visuals(n)
        out = []
        for (a, x), (b, y) in zip(ev, ev[1:]):
            gap = b - a
            flag = '  ДЛИННО' if gap > LONG else ('  тесно' if gap < NEAR and 'конец' not in y and 'блок' not in x + y else '')
            out.append(f'{x} → {gap} → {y}{flag}')
        print(f'== Глава {n}'); print('\n'.join('   ' + o for o in out))
