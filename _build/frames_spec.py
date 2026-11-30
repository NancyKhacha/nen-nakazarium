"""Какие кадры живых деталей ставить (см. frames.py).
key — короткое имя детали; правка Codex: «Иллюстрации/Кадры/правки/<гравюра>_<key>_v1.png»;
box — рамка детали в процентах картинки (с ней совмещается правка и в ней ищется разница);
desc — что меняется в кадре (уходит в задание Codex, Иллюстрации/Кадры/задания.py);
kind — как кадр вспыхивает (site.css): hold — держится ~четверть цикла (наклонился, повернул голову),
blink — коротко (моргнул), ring — дважды подряд (колокольчик звякнул);
dur — длина цикла в секундах, delay — сдвиг, чтобы детали на одной странице не срабатывали разом.
Сов не трогаем: их ищут в розыгрыше."""

def F(key, box, desc, kind='hold', dur=6, delay=0, file=None, pad=0.35, keep=()):
    return dict(key=key, box=box, desc=desc, kind=kind, dur=dur, delay=delay, file=file, pad=pad, keep=list(keep))
# 30.11: Анастасия — «слишком много одинаковой анимации с ушами». В гл. 3, 4, 8, 9 уши заменены
# (слезы ремня, взгляд Молчанки, глаза кота, пляшущая лягушка). Правки «_c» — крупным планом (Иллюстрации/Кадры/крупно.py).
# kind: seqa/seqb — два кадра подряд (слезы текут), alt — кадр через раз (пляска).

EAR = ("the big human ear standing on two thin bird legs: the ear TILTS clearly to one side, about 15-20 degrees, "
       "bending where it meets the legs, as if listening; the legs stay where they are")

FRAMES = {
    # обложка на первом экране главной (сова с ложкой — из розыгрыша, ее не трогаем)
    # 30.11: утвержденная обложка без ленты и картуша; пряжка перерисована от нее крупным планом
    'cover': [F('buckle', [44.5, 71.5, 50, 79], "the buckle face opens its eyes and glances sideways", dur=6, file='cover_buckle_c.png', pad=0.15),
              F('dog', [2, 86, 13, 99], "the dog with a fish tail sleeping at the bottom left: it OPENS ONE EYE and peeks at the viewer; the head, ears and paws stay exactly where they are", dur=7, delay=-3)],
    # пролог (в торговом ряду уже моргает глаз стражника)
    'pro-ryad': [F('jug', [70, 79, 81, 97], "the jug walking on bird legs: it LIFTS ONE LEG as if taking a step; the jug body stays in place", dur=7)],
    'pro-tabur': [F('cat-eye', [69, 44.5, 80.5, 53], "the small striped cat sleeping curled up on the round stool: it OPENS ONE EYE and peeks at the viewer with a sly look", dur=7),
                  F('fan', [57, 6, 79, 40], "the feather fan swings (fanning the boy)", kind='alt', dur=1.4, file='pro-tabur_fan_c.png')],
    # 30.11: нога перерисована крупным планом, плотной штриховкой (первая вышла светлой, «полупрозрачной»)
    'pro-stolpA': [F('kick', [36, 58, 56, 86], "the child kicks his leg higher", dur=5, file='pro-stolpA_kick2b_c.png', pad=0.15)],
    'pro-stolpB': [F('eye', [38, 29, 49, 41], "the guard whose head is one huge eye in a helmet: the big eye CLOSES (the eyelid comes down, a blink)", kind='blink', dur=4)],
    # глава 1
    'ch1-kompot': [F('cat', [81, 76, 100, 97], "the striped cat at the bottom right: it STICKS OUT ITS TONGUE and licks the spilled compote, eyes half closed with pleasure", dur=6)],
    'ch1-slovo': [F('eye', [41, 84, 57, 97], "the big eye among the tree roots at the bottom: the eye CLOSES (the eyelid comes down, a blink)", kind='blink', dur=4.4)],
    'ch1-rozgi': [F('teapot', [1, 70, 15, 93], "the teapot walking on legs at the bottom left: its LID POPS UP a little and a small puff of steam comes out", dur=5)],
    'ch1-kovsh': [F('imp', [63, 12, 74, 34], "the hairy creature on the shelf turns its head and grins", dur=6, file='ch1-kovsh_imp_c.png')],
    # глава 2
    'ch2-mayatnik': [F('cat', [13, 78, 31, 95], "the striped cat walking on the floor: it TURNS ITS HEAD toward the viewer and its tail curls up higher", dur=6)],
    'ch2-povest': [F('pendulum', [42, 3, 60, 46], "the belt pendulum swings", kind='alt', dur=2.6, file='ch2-povest_pendulum_c.png')],
    'ch2-galereya': [F('heart', [11, 55, 20, 70], "the hugged heart beats", kind='ring', dur=3.2, file='ch2-galereya_heart_c.png')],
    'ch2-seriya': [F('box', [49, 34, 58, 50], "the box head's lid flips open", dur=6, file='ch2-seriya_box_c.png')],
    'ch2-pravila': [F('clock', [30, 26, 43, 42], "the clock with a face that the mother holds: its EYES LOOK UP AND TO THE SIDE (the pupils move), its mouth opens a little wider", dur=5)],
    # глава 3
    'ch3-sud': [F('tears1', [42.5, 47, 51.5, 63], "tears roll lower", kind='seqa', dur=2.4, file='ch3-sud_tears1_c.png'),
                F('tears2', [42.5, 47, 51.5, 66], "tears drip onto the belt", kind='seqb', dur=2.4, file='ch3-sud_tears2_c.png')],
    'ch3-chelobitnaya': [F('cat', [0, 65, 18, 86], "the fat cat lying at the bottom left: it OPENS ITS EYES WIDE and raises its eyebrows, surprised", dur=6)],
    'ch3-vesy': [F('cat', [7, 1, 21, 15], "the cat lying on top of the scale beam: its TAIL hangs down and SWINGS to the other side, its head turns toward the viewer", dur=6)],
    'ch3-svidetel': [F('buckle', [79, 64.5, 86.5, 74.5], "the belt buckle with a face lying on the table: the face ROLLS ITS EYES upward and frowns", dur=5)],
    'ch3-prigovor': [F('cat', [8, 65, 29, 84], "the cat lying in the doorway: it YAWNS widely, mouth open, eyes closed", dur=6)],
    # глава 4
    'ch4-fiziolog': [F('beast', [37, 10, 57, 30], "the furry sleepy creature in the top middle: it OPENS ITS EYES (the half-closed sleepy eyes are now open and looking at the viewer)", dur=6)],
    'ch4-krik': [F('hedgehog', [76, 10, 97, 31], "the small spiky creature in the oven opening: its SPIKES BRISTLE out further and its mouth opens wider, eyes bigger", dur=5)],
    'ch4-buka': [F('eyes', [64, 10, 75, 19.5], "the Buka monster's two big round googly eyes: the PUPILS LOOK DOWN AND TO THE LEFT at the mother", dur=5, file='ch4-buka_eyes_v2.png')],
    'ch4-molchanka': [F('eyes', [42, 22, 60, 35], "the big white silent creature: its half-closed sleepy eyes SLOWLY LOOK TO THE SIDE (the pupils move), eyelids a little lower", dur=7)],
    'ch4-uslovnaya': [F('peacock', [25, 22, 39, 36], "the peacock's head: it CLOSES ONE EYE (a wink)", kind='blink', dur=5)],
    'ch4-priruchit': [F('eyes', [57, 23, 72, 38], "Molchanka's eyes soften, kind", dur=6, file='ch4-priruchit_eyes_c.png')],
    # глава 5 (в башне еще идут часы)
    'ch5-bashnya': [F('cat', [73, 24, 88, 38], "the cat lying on the roof at the right: it YAWNS and stretches one front paw forward", dur=7),
                    # 30.11: вместо стрелок сова вылетает из дверцы; часовая стрелка остается поверх крыла
                    F('fly', [44, 24, 58, 42], "the owl flies out of its door", dur=5, delay=-2, file='ch5-bashnya_fly_c.png')],  # сова впереди стрелки: она вылетает из дверцы в циферблате
    'ch5-koleso': [F('face', [35, 31, 52, 57], "the woman's face in the center of the wheel: she ROLLS HER EYES UP even more and puffs her cheeks, exasperated", dur=6)],
    'ch5-zhitie': [F('imp', [65, 29, 87, 57], "the imp spreads its wings", dur=5, file='ch5-zhitie_imp_c.png')],
    'ch5-stena': [F('cat', [0, 0, 25, 17], "the cat lying on top of the wall: it LIFTS ITS HEAD and looks down at the boy, its tail curls", dur=6)],
    'ch5-final': [F('imp', [79, 42, 95, 64], "the furry imp with big ears standing in the doorway, seen from the back: it TURNS ITS HEAD and looks over its shoulder at the viewer", dur=6)],
    # глава 6
    'ch6-pravda': [F('cat', [83, 54.5, 94.5, 71.5], "the fat cat sitting under the scales: it LICKS ITS LIPS, tongue out, eyes squinting with pleasure", dur=6)],
    'ch6-eva': [F('hedgehog', [40, 85.5, 53.5, 96.5], "the hedgehog at the bottom: it LIFTS ITS NOSE up and sniffs, its spikes rise a little", dur=5)],
    'ch6-taimaut': [F('teddy', [80, 26, 97, 58], "the teddy bear waves its paw", dur=6, delay=-2, file='ch6-taimaut_teddy_c.png', pad=0.15)],
    'ch6-gramota': [F('cat', [40, 70, 54, 83], "the spotted cat sitting at the bottom: it LICKS ITS LIPS with the tip of its tongue, still looking up", dur=6)],
    'ch6-lego': [F('cat', [83, 50, 97, 66], "the thin cat sitting at the right: its EARS go back flat and its eyes narrow, annoyed", dur=6)],
    # глава 7
    'ch7-povest': [F('cat', [80, 61, 99, 82], "the cat lying on the woodpile at the right: it YAWNS widely, mouth open", dur=6)],
    'ch7-stud': [F('bell-left', [84.2, 70.3, 87.8, 74.8], "the small bell hanging under the arch on the snail's shell: the bell SWINGS to the left, tilted about 20 degrees on its ring, as if ringing", kind='ring', dur=5)],
    'ch7-tri': [F('cat', [71.5, 81, 82.5, 94], "the striped cat sleeping curled up on the floor of the right panel: it LIFTS ITS HEAD and opens its eyes", dur=7, file='ch7-tri_cat_v2.png')],
    'ch7-okno': [F('grandpa', [32, 31, 48, 47], "the old man with a white beard leaning out of the window: he WINKS (one eye closed) and smiles a little wider", kind='blink', dur=5)],
    # глава 8
    'ch8-onfim': [F('cat', [50, 58, 68, 81], "the fluffy cat sitting at the bottom: it YAWNS widely, mouth open, eyes closed", dur=7)],
    'ch8-gromko': [F('cat', [32, 65, 46, 84], "the scared cat looks sideways at the trumpeters", dur=5, file='ch8-gromko_cat_c.png', pad=0.1)],
    'ch8-penicillin': [F('fluff', [71, 52, 85, 73], "the round fluffy creature with a cat face: it SQUINTS ITS EYES and smiles wider, pleased", dur=6)],
    'ch8-poklon': [F('cat', [75, 53, 100, 64], "the cat lying on the bench with its tongue out: it PULLS ITS TONGUE IN and opens its eyes, looking at the boy", dur=6)],
    # глава 9
    'ch9-sboy': [F('frog', [76, 74, 92, 100], "the frog dances a jig", kind='alt', dur=1.2, file='ch9-sboy_frog_c.png')],
    'ch9-bak': [F('cat', [6, 58, 21, 82], "the striped cat blinks", kind='blink', dur=4.6, file='ch9-bak_cat_c.png')],
    'ch9-izvinenie': [F('cat', [60, 79.5, 78, 94], "the spotted cat sleeping curled up on the floor: it OPENS ONE EYE and looks at the mother and child", dur=7)],
    'ch9-indulgencia': [F('cat', [23, 73, 48, 97], "the cat at the bottom reaching up with a paw toward the dangling cord: its paw reaches HIGHER, almost touching the cord", dur=5)],
}
