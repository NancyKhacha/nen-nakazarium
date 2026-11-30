"""Общее для кадров и правок гравюр (30.11).
align — совмещение правки Codex с оригиналом по кольцу вокруг детали и линейная подгонка тона;
recolor — цвет правки строго из палитры самой гравюры: яркость правки переводится в тот цвет,
который у гравюры при такой же яркости. Так уходят коричневый, розовый и желтый оттенки,
которые Codex добавляет к дорисованной детали (Анастасия, 30.11: «цвет более коричневый, чем у нас»)."""
import numpy as np, cv2


def align(A, E, box):
    H, W = A.shape[:2]
    x0, y0, x1, y1 = box
    m = int(max(x1 - x0, y1 - y0) * 1.2) + 40
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    ga = cv2.cvtColor(A[Y0:Y1, X0:X1].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    ge = cv2.cvtColor(E[Y0:Y1, X0:X1].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    win = cv2.createHanningWindow(ga.shape[::-1], cv2.CV_32F)
    (dx, dy), _ = cv2.phaseCorrelate(ga, ge, win)
    M = np.float32([[1, 0, -dx], [0, 1, -dy]])
    Es = cv2.warpAffine(E, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ring = np.zeros((H, W), bool); ring[Y0:Y1, X0:X1] = True; ring[y0:y1, x0:x1] = False
    for c in range(3):
        a, e = A[..., c][ring], Es[..., c][ring]
        k = np.std(a) / max(np.std(e), 1e-3); b = np.mean(a) - k * np.mean(e)
        Es[..., c] = Es[..., c] * k + b
    return np.clip(Es, 0, 255), (dx, dy)


def _lum(X):
    return X[..., 0] * .299 + X[..., 1] * .587 + X[..., 2] * .114


def recolor(A, E):
    """Цвет E по яркости из палитры A (медиана цвета гравюры на каждом уровне яркости)."""
    la = np.clip(_lum(A), 0, 255).astype(np.int32).ravel()
    lut = np.zeros((256, 3), np.float32); have = np.zeros(256, bool)
    flat = A.reshape(-1, 3)
    order = np.argsort(la, kind='stable'); ls = la[order]
    bounds = np.searchsorted(ls, np.arange(257))
    for v in range(256):
        a, b = bounds[v], bounds[v + 1]
        if b - a >= 20:
            lut[v] = np.median(flat[order[a:b]], axis=0); have[v] = True
    xs = np.nonzero(have)[0]
    for c in range(3): lut[:, c] = np.interp(np.arange(256), xs, lut[xs, c])
    le = np.clip(_lum(E), 0, 255)
    lo = np.floor(le).astype(np.int32); hi = np.minimum(lo + 1, 255); t = (le - lo)[..., None]
    return lut[lo] * (1 - t) + lut[hi] * t
