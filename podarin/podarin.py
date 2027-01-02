"""Marioneta de Podarín: monta las piezas renderizadas y lo dibuja en cualquier pose.
No necesita Blender: solo numpy, opencv y pillow."""
import os, json, math
import numpy as np, cv2
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ.get("PODARIN_PIEZAS", os.path.join(HERE, "piezas"))
META = json.load(open(os.path.join(DIR, "piezas.json"))); _c = {}
COS = math.cos(META["_"]["elev"])

def mezcla(a, b, t): return a + (b - a) * t
def suave(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def sale(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def rebote(x): x = min(1., max(0., x)); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2

def sprite(n):
    """(niveles [(img premultiplicada, escala)], origen, px/unidad)"""
    if n not in _c:
        im = cv2.imread(os.path.join(DIR, n + ".png"), cv2.IMREAD_UNCHANGED); m = META[n]
        a = im[:, :, 3:4].astype(np.float32) / 255; rgb = im[:, :, :3] * a
        im = np.dstack([rgb, im[:, :, 3:4]]).round().astype(np.uint8); lv = [(im, 1.)]
        while min(lv[-1][0].shape[:2]) > 40 and len(lv) < 4:
            p = lv[-1][0]; lv.append((cv2.resize(p, (max(1, p.shape[1] // 2), max(1, p.shape[0] // 2)), interpolation=cv2.INTER_AREA), 0))
            lv[-1] = (lv[-1][0], lv[-1][0].shape[1] / im.shape[1])
        _c[n] = (lv, (m["ox"], m["oy"]), m.get("S", META["_"]["S"]))
    return _c[n]

def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
def E(a, b=None): return np.diag([a, a if b is None else b, 1.]).astype(float)
def G(deg): a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def cizalla(k): return np.array([[1, k, 0], [0, 1, 0], [0, 0, 1]], float)
BASE = np.diag([1., -1., 1.])           # unidades (y hacia arriba) -> píxeles (y hacia abajo)
def lienzo(x, y, k): return T(x, y) @ E(k) @ BASE
def P(M, x, y): v = M @ np.array([x, y, 1.]); return v[0], v[1]
def esc(M): return math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))

def compon(dst, roi, x0, y0, alfa=1.):
    h, w = roi.shape[:2]; d = dst[y0:y0 + h, x0:x0 + w]
    if alfa < .999: roi = (roi.astype(np.float32) * alfa).astype(np.uint8)
    a = 255 - roi[:, :, 3:4].astype(np.uint16)
    d[:] = np.minimum(255, roi[:, :, :3] + (d * a + 127) // 255).astype(np.uint8)

def pega(dst, n, M, alfa=1., mascara=None, tinte=None, sombra=None):
    """dibuja la pieza n con M (unidades locales -> píxeles)"""
    if alfa <= .004: return
    lv, (ox, oy), S = sprite(n); k = esc(M) / S
    im, f = lv[0]
    for q in lv:
        if q[1] >= k * .99: im, f = q
    A = M @ np.array([[1 / S / f, 0, -ox / S], [0, -1 / S / f, oy / S], [0, 0, 1]])
    h, w = im.shape[:2]; c = A @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.]])
    x0, y0 = max(0, int(c[0].min()) - 1), max(0, int(c[1].min()) - 1); x1, y1 = min(dst.shape[1], int(c[0].max()) + 2), min(dst.shape[0], int(c[1].max()) + 2)
    if x1 <= x0 or y1 <= y0: return
    A = T(-x0, -y0) @ A
    r = cv2.warpAffine(im, A[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if mascara is not None: r = (r * (mascara(x0, y0, x1, y1)[:, :, None].astype(np.float32) / 255)).astype(np.uint8)
    if sombra is not None: # convierte la pieza en su sombra
        al = cv2.GaussianBlur(r[:, :, 3], (0, 0), max(.5, sombra)); r = np.zeros_like(r); r[:, :, 3] = al
    if tinte is not None: r[:, :, :3] = np.clip(r[:, :, :3] * np.array(tinte, np.float32), 0, r[:, :, 3:4]).astype(np.uint8)
    compon(dst, r, x0, y0, alfa)

def poli(dst, pts, col, grosor=None, cerrado=True):
    q = (np.array(pts) * 16).round().astype(np.int32).reshape(-1, 1, 2)
    if grosor is None: cv2.fillPoly(dst, [q], col, cv2.LINE_AA, 4)
    else: cv2.polylines(dst, [q], cerrado, col, max(1, int(round(grosor))), cv2.LINE_AA, 4)

def manguera(dst, pts, r, osc=(34, 92, 44), med=(66, 158, 84), luz=(150, 226, 168)):
    """tubo con volumen (brazos y piernas). Colores BGR"""
    pts = np.array(pts, float); n = 9
    for k in range(n):
        u = k / (n - 1); c = [mezcla(o, m, u / .55) if u < .55 else mezcla(m, l, (u - .55) / .45) for o, m, l in zip(osc, med, luz)]
        poli(dst, pts + np.array([-.34, -.34]) * r * u, tuple(int(v) for v in c), 2 * r * (1 - u) ** .62 + (1 if u < 1 else 0), False)

def bezier(a, b, c, d, n=22):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.array, (a, b, c, d)); return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d

def elipse_sombra(dst, x, y, rx, ry, a):
    x0, y0, x1, y1 = [int(v) for v in (max(0, x - rx * 1.6), max(0, y - ry * 1.9), min(dst.shape[1], x + rx * 1.6), min(dst.shape[0], y + ry * 1.9))]
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
    m = 1 - a * np.exp(-d * 1.5)[:, :, None]; r = dst[y0:y1, x0:x1]; r[:] = (r * m).astype(np.uint8)

# ------------------------------------------------------------------ postura
NEUTRO = dict(x=540., y=1640., k=170., giro=0., cara=0., cab=0., bote=0., aplasta=0., abre=0., ancho=.5, sonrisa=.5,
              ceja_i=0., ceja_d=0., ang_i=0., ang_d=0., parp=0., risa=0., mira_x=0., mira_y=0., pelo_mec=0., brote_mec=0., bigote=0.,
              mi_x=-1.95, mi_y=.35, mi_a=150., md_x=1.95, md_y=.35, md_a=-150., pie=0.)
RC = 1.47
def _cara(x, yaw):
    a = math.asin(max(-1, min(1, x / RC))); return RC * math.sin(a + yaw), max(.25, math.cos(a + yaw) / max(.3, math.cos(a)))

def dibuja_ojo(dst, M, p, mx, my, lado):
    """M: local del ojo (radio .5) -> píxeles"""
    k = esc(M); pega(dst, "parpado", M @ T(0, -.03) @ E(1.03), .30, sombra=k * .05); pega(dst, "ojo", M)
    def masc(x0, y0, x1, y1):
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); q = [P(M, .462 * math.cos(a), .522 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
        poli(m, np.array(q) - [x0, y0], 255); return m
    I = M @ T(mx * .17, my * .17 - .01) @ E(1.08 * (1 - .12 * abs(mx)), 1.08 * (1 - .12 * abs(my)))
    pega(dst, "iris", I, mascara=masc)
    for dx, dy, r in ((-.10, .12, .085), (.09, -.10, .04)):
        q = [P(I, dx + r * math.cos(a), dy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]; poli(dst, q, (255, 255, 255))
    def tapa(arriba, c):
        if c <= .01: return
        xs = np.linspace(-.62, .62, 25); lim = mezcla(.56, -.50, c); arco = (.5 - lim) * .28 * (1 - 1.1 * c)
        if arriba: ys = lim + arco * (1 - (xs / .5) ** 2) * (1 if c < .9 else 0); q = [(x, y) for x, y in zip(xs, ys)] + [(.7, .8), (-.7, .8)]
        else: ys = mezcla(-.56, -.02, c) + .16 * c * (1 - (xs / .5) ** 2) * 2; q = [(x, y) for x, y in zip(xs, ys)] + [(.7, -.8), (-.7, -.8)]
        borde = [P(M, x, y) for x, y in list(zip(xs, ys)) if (x / .51) ** 2 + (y / .57) ** 2 < 1]
        def mk(x0, y0, x1, y1): m = np.zeros((y1 - y0, x1 - x0), np.uint8); poli(m, np.array([P(M, *v) for v in q]) - [x0, y0], 255); return m
        pega(dst, "parpado", M, mascara=mk)
        if len(borde) > 2: poli(dst, borde, (22, 42, 92) if arriba else (34, 66, 140), k * .035, False)
    tapa(False, p[1]); tapa(True, p[0])

def dibuja_boca(dst, M, o, w, s):
    k = esc(M); o = max(0., o); W = mezcla(.24, .52, w) * (1 - .12 * o); xs = np.linspace(-1, 1, 33)
    sup = s * .16 * xs ** 2 - .02; base = s * .16 - .02
    if o < .07:
        q = [P(M, x * W, y) for x, y in zip(xs, sup)]; poli(dst, np.array(q) + [0, k * .03], (60, 110, 205), k * .05, False); poli(dst, q, (18, 30, 72), k * .05, False); return
    pr = mezcla(.10, .62, o); inf = sup - pr * np.maximum(0, 1 - np.abs(xs) ** mezcla(3.2, 2.3, 1 - w)) ** .62
    cont = [(x * W, y) for x, y in zip(xs, sup)] + [(x * W, y) for x, y in zip(xs[::-1], inf[::-1])]
    c = np.array([P(M, *v) for v in cont]); pad = k * .12
    x0, y0 = max(0, int(c[:, 0].min() - pad)), max(0, int(c[:, 1].min() - pad)); x1, y1 = min(dst.shape[1], int(c[:, 0].max() + pad)), min(dst.shape[0], int(c[:, 1].max() + pad))
    if x1 - x0 < 3 or y1 - y0 < 3: return
    poli(dst, c + [0, k * .035], (70, 122, 214), k * .075); poli(dst, c, (36, 66, 150), k * .07)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); q = c - [x0, y0]; poli(m, q, 255)
    r = np.zeros((y1 - y0, x1 - x0, 3), np.uint8); g = np.linspace(0, 1, y1 - y0)[:, None, None]; r[:] = (np.array([22, 14, 58]) * (1 - g) + np.array([52, 34, 128]) * g)
    L = [P(M, .30 * W * 2 * math.cos(a), inf.min() + .02 + pr * .30 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    poli(r, np.array(L) - [x0, y0], (98, 92, 226)); poli(r, (np.array(L) - np.array(L).mean(0)) * [.6, .45] + np.array(L).mean(0) - [x0 + 0, y0 + k * .03], (128, 124, 242))
    dh = min(.13, pr * .36); D = [P(M, x * W * .86, y + .03) for x, y in zip(xs, sup)] + [P(M, x * W * .82, y - dh * (1 - .35 * abs(x) ** 3)) for x, y in zip(xs[::-1], sup[::-1])]
    poli(r, np.array(D) - [x0, y0], (240, 250, 255))
    som = cv2.GaussianBlur(m, (0, 0), k * .035).astype(np.float32)[:, :, None] / 255; som = np.clip(som * 1.6 - .6, .25, 1); r = r * som
    a = m[:, :, None].astype(np.float32) / 255; d = dst[y0:y1, x0:x1]; d[:] = (r * a + d * (1 - a)).astype(np.uint8)

def podarin(dst, e, pelo="redondo", mano_i="abierta", mano_d="tij_c", delante=True, sombra=True, pelo2=None, mez=0., cara=True):
    """dibuja a Podarín con la postura e (dict como NEUTRO)"""
    e = {**NEUTRO, **e}; k = e["k"]; X, Y = e["x"], e["y"]
    if sombra: elipse_sombra(dst, X, Y + k * .02, k * 1.55 * (1 - e["bote"] * .12), k * .30, .50 * (1 - min(.6, e["bote"] * .3)))
    sq = e["aplasta"]; L0 = lienzo(X, Y - e["bote"] * k, k)
    C = L0 @ T(0, 1.12 - sq * .25) @ G(e["giro"]) @ E(1 + sq * .10, 1 - sq * .14)
    for s in (-1, 1):       # piernas y botas
        lev = max(0, e["pie"] * s) * .28; B = L0 @ T(.60 * s, lev - .02) @ E(s * .92, .92)
        manguera(dst, bezier(P(C, .52 * s, .12), P(C, .55 * s, -.15), P(B, 0, 1.15), P(B, 0, .86)), k * .135)
        pega(dst, "bota", B)
    def brazo(s, mx, my, ma, pieza):
        S = np.array(P(C, 1.36 * s, 1.30)); H = C @ T(mx, my) @ G(ma) ; h = np.array(P(H, 0, 0)); d = np.array(P(H, 0, -1)) - h; dist = np.linalg.norm(h - S)
        out = np.array(P(C, 1.36 * s + 1.0 * s, 1.22)) - S
        pts = bezier(S, S + out * min(.75, .30 + dist / k * .22), h + d * min(.75, .25 + dist / k * .25), h); manguera(dst, pts, k * .115)
        pega(dst, "mano_" + pieza, H @ E((1 if s < 0 else -1) * .98 * (1 if not pieza.startswith("tij") else s * -1), .98))
    if not delante: brazo(-1, e["mi_x"], e["mi_y"], e["mi_a"], mano_i); brazo(1, e["md_x"], e["md_y"], e["md_a"], mano_d)
    pega(dst, "maceta", C)
    # pelo y brote, con balanceo
    HP = C @ T(0, 2.45) @ cizalla(e["pelo_mec"]) @ G(-e["cab"]) @ T(0, -2.45) @ T(math.sin(e["cara"]) * .10, 0)
    pega(dst, "maceta", C @ T(0, -.10), .28, sombra=k * .10, mascara=lambda x0, y0, x1, y1: _franja(C, x0, y0, x1, y1))
    alto = {"melena": 5.28, "redondo": 4.95, "cresta": 5.75}
    BR = lambda n: pega(dst, "brote", HP @ T(.05, alto[n] * .985) @ G(-e["brote_mec"]) @ E(.95))
    BR(pelo2 if pelo2 and mez > .5 else pelo)
    pega(dst, "pelo_" + pelo, HP, 1.)
    if pelo2 and mez > 0: pega(dst, "pelo_" + pelo2, HP, mez)
    if cara:
        yaw = e["cara"]; sh = math.sin(e["cab"] * .01) * 0
        # ojos
        for s, nm in ((-1, "i"), (1, "d")):
            x, f = _cara(.50 * s, yaw); dibuja_ojo(dst, C @ T(x, 1.72) @ E(.98 * f, .98), (e["parp"], e["risa"]), e["mira_x"], e["mira_y"], s)
        # boca, bigote y nariz
        x, f = _cara(0, yaw); dibuja_boca(dst, C @ T(x, .74) @ E(f, 1), e["abre"], e["ancho"], e["sonrisa"])
        for paso in (0, 1):
            for s in (-1, 1):
                x, f = _cara(.03 * s, yaw); f *= (1 - .35 * s * math.sin(yaw)); M = C @ T(x, 1.10) @ E(s * f, 1) @ G(-4 - e["abre"] * 9 + e["bigote"] + e["sonrisa"] * 7) @ E(.92)
                if paso == 0: pega(dst, "bigote", M @ T(.0, -.07), .34, sombra=k * .05)
                else: pega(dst, "bigote", M)
        x, f = _cara(0, yaw); x += math.sin(yaw) * .14; pega(dst, "nariz", C @ T(x, 1.20), .30, sombra=k * .05); pega(dst, "nariz", C @ T(x, 1.25) @ E(1.08))
        for s, nm in ((-1, "i"), (1, "d")):
            x, f = _cara(.52 * s, yaw); M = C @ T(x, 2.37 + e["ceja_" + nm] * .22) @ E(s * f, 1) @ G(6 + e["ang_" + nm])
            pega(dst, "ceja", M @ T(0, -.06), .30, sombra=k * .04); pega(dst, "ceja", M)
    if delante: brazo(-1, e["mi_x"], e["mi_y"], e["mi_a"], mano_i); brazo(1, e["md_x"], e["md_y"], e["md_a"], mano_d)
    return C

def _franja(C, x0, y0, x1, y1):
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); q = [P(C, x, 2.44 - .24 * math.sqrt(max(0, 1 - (x / 1.75) ** 2))) for x in np.linspace(-1.75, 1.75, 30)] + [P(C, x, 2.16 - .24 * math.sqrt(max(0, 1 - (x / 1.75) ** 2))) for x in np.linspace(1.75, -1.75, 30)]
    poli(m, np.array(q) - [x0, y0], 255); return m
