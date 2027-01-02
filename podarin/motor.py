"""Motor de vídeos de Podarín.
Uso:  python motor.py <episodio> <voz.(mp4|mov|m4a|mp3|wav)> <salida.mp4|hoja.png> [--cortes "0,2.1,..."] [--musica 0.1]
  - Saca solo los cortes de cada frase a partir de los silencios de la voz.
  - Mueve la boca, la cabeza y las manos con el audio.
  - Si la salida es .png hace una hoja de control (2 fotogramas por frase).
"""
import sys, os, math, random, subprocess, importlib, argparse, json
import numpy as np, cv2
from multiprocessing import Process
from PIL import Image, ImageDraw, ImageFont
import podarin as Q
from podarin import suave, sale, rebote, mezcla
W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__)); F8, F7 = (os.path.join(HERE, "fuentes", f"Poppins-{w}.ttf") for w in (800, 700))

# ---------------------------------------------------------------- audio
def leer(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).copy(); return x / (np.abs(x).max() + 1e-6) * .89
def energia(x, paso=.01):
    n = int(SR * paso); m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
def tramos(x, minsil=.14):
    e = energia(x); um = max(.012, np.percentile(e, 95) * .07); v = e > um; segs = []; a = None; c = 0
    for i, b in enumerate(v):
        if b: a = i if a is None else a; c = 0
        elif a is not None:
            c += 1
            if c * .01 >= minsil: segs.append((a * .01, (i - c + 1) * .01)); a = None
    if a is not None: segs.append((a * .01, len(v) * .01))
    return [s for s in segs if s[1] - s[0] > .05]
def peso(t): return sum(len(w) + 1.5 for w in t.split()) + 4 * sum(t.count(c) for c in ",;:…") + 6
def alinear(frases, segs):
    """reparte los tramos de voz entre las frases (programación dinámica)"""
    n, K = len(segs), len(frases); assert n >= K, f"La voz tiene {n} tramos y el guion {K} frases: pasa --cortes a mano"
    w = np.array([peso(f) for f in frases]); tot = segs[-1][1] - segs[0][0]; w = w / w.sum() * tot; D = np.full((K + 1, n + 1), 1e9); B = np.zeros((K + 1, n + 1), int); D[0, 0] = 0
    for k in range(1, K + 1):
        for j in range(k, n + 1):
            for i in range(k - 1, j):
                fin = segs[j][0] if j < n else segs[-1][1]; d = fin - segs[i][0]; hueco = (segs[j][0] - segs[j - 1][1]) if j < n else .6
                c = D[k - 1, i] + ((d - w[k - 1]) / w[k - 1] ** .5) ** 2 - .9 * min(hueco, .6)
                if c < D[k, j]: D[k, j] = c; B[k, j] = i
    j = n; out = []
    for k in range(K, 0, -1): i = B[k, j]; out.append((segs[i][0], segs[j - 1][1])); j = i
    return out[::-1]
def boca(x, N):
    """apertura y anchura de la boca por fotograma, a partir del espectro"""
    ab, an = np.zeros(N), np.full(N, .5); win = int(SR * .04); w = np.hanning(win); f = np.fft.rfftfreq(win, 1 / SR); ref = np.percentile(energia(x), 93)
    bd = lambda p, a, b: p[(f >= a) & (f < b)].sum() + 1e-9
    for i in range(N):
        c = int((i / FPS + .012) * SR); s = x[max(0, c - win // 2):c + win // 2]
        if len(s) < win: continue
        p = np.abs(np.fft.rfft(s * w)) ** 2; e = math.sqrt((s ** 2).mean()) / ref
        lo, mi, hi, si = bd(p, 180, 480), bd(p, 520, 1150), bd(p, 1700, 3000), bd(p, 4500, 10000); tv = lo + mi + hi
        ab[i] = 0 if e < .07 else min(1, e ** .6) * (.28 + .85 * mi / tv) * (.45 if si > tv * .8 else 1)
        an[i] = np.clip(.38 + 1.5 * hi / tv - .25 * (lo / tv) + (.25 if si > tv * .8 else 0), .05, .95)
    k = np.array([.22, .56, .22]); return np.convolve(ab, k, "same"), np.convolve(an, np.ones(3) / 3, "same")

rs = np.random.RandomState(3)
def _env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def paso_banda(x, a, b):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= np.exp(-((np.log(np.maximum(f, 1)) - math.log(math.sqrt(a * b))) / (math.log(b / a) / 1.6)) ** 2); return np.fft.irfft(X, len(x))
def fx(n):
    if n == "chas":
        o = np.zeros(int(SR * .34))
        for t0, g in ((0, .55), (.105, 1.)):
            m = int(SR * .09); s = paso_banda(rs.randn(m), 3200, 9500) * _env(m, .001, .014) * 9 + np.sin(2 * np.pi * 4300 * np.arange(m) / SR) * _env(m, .0005, .03) * .25; i = int(t0 * SR); o[i:i + m] += s * g
        return o * .55
    if n == "pop": m = int(SR * .14); t = np.arange(m) / SR; return np.sin(2 * np.pi * (320 * t + 900 * t ** 2 * 3)) * _env(m, .002, .035) * .6
    if n == "viento": m = int(SR * .42); t = np.linspace(0, 1, m); return paso_banda(rs.randn(m), 500, 2600) * np.sin(np.pi * t) ** 2 * .75
    if n == "boing": m = int(SR * .45); t = np.arange(m) / SR; return np.sin(2 * np.pi * (190 * t + 22 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 7) / 9 * 2)) * _env(m, .003, .13) * .5
    if n == "brillo":
        o = np.zeros(int(SR * 1.0))
        for i, h in enumerate((1318, 1568, 2093, 2637)): m = int(SR * .6); t = np.arange(m) / SR; k = int(i * .07 * SR); o[k:k + m] += (np.sin(2 * np.pi * h * t) + .3 * np.sin(4 * np.pi * h * t)) * _env(m, .002, .16)
        return o * .22
    if n == "golpe": m = int(SR * .25); t = np.arange(m) / SR; return np.sin(2 * np.pi * (70 * t + 14 * (1 - np.exp(-t * 30)))) * _env(m, .002, .07) * .8
    if n == "redoble":   # ba dum tss
        o = np.zeros(int(SR * 1.3))
        for t0, h in ((0, 150), (.13, 105)): k = int(SR * .2); t = np.arange(k) / SR; i = int(t0 * SR); o[i:i + k] += (np.sin(2 * np.pi * (h * t + 6 * (1 - np.exp(-t * 40)))) + paso_banda(rs.randn(k), 300, 2500) * 1.2) * _env(k, .001, .05)
        k = int(SR * .95); i = int(.30 * SR); o[i:i + k] += paso_banda(rs.randn(k), 4500, 14000) * _env(k, .001, .20) * 3.2; return o * .55
    if n == "tic": m = int(SR * .04); return paso_banda(rs.randn(m), 1800, 5000) * _env(m, .0005, .006) * 4
    raise KeyError(n)
def musica(dur):
    """ukelele y bajo sencillos, compuestos aquí: sin derechos de nadie"""
    def cuerda(h, d=.9, br=.5):
        n = int(SR * d); p = int(SR / h); b = rs.uniform(-1, 1, p); b = np.convolve(b, [br / 2, 1 - br, br / 2], "same"); o = np.zeros(n); o[:p] = b
        for i in range(p, n, p): q = o[i - p:i]; m = min(p, n - i); o[i:i + m] = (.5 * (q + np.roll(q, 1)) * .992)[:m]
        return o * np.exp(-np.arange(n) / SR * 2.6)
    neg = 60 / 104; AC = [(261.6, 329.6, 392, 523.3), (220, 261.6, 329.6, 440), (174.6 * 2, 440, 523.3, 261.6), (196 * 2, 246.9, 293.7, 493.9)]; BJ = (130.8, 110, 87.3 * 1, 98)
    o = np.zeros(int(SR * (dur + 2))); c = 0; t = 0
    while t < dur:
        ac = AC[c % 4]; b = cuerda(BJ[c % 4], 1.2, .8) * .8
        for k in (0, 2): i = int((t + k * neg) * SR); o[i:i + len(b)] += b[:max(0, len(o) - i)]
        for k, g in ((0, .5), (1, .85), (1.5, .45), (2.5, .5), (3, .85), (3.5, .45)):
            for j, h in enumerate(ac if k % 1 == 0 else ac[::-1]):
                s = cuerda(h, .7) * g * .42; i = int((t + k * neg + j * .011) * SR); m = min(len(s), len(o) - i)
                if m > 0: o[i:i + m] += s[:m]
        t += 4 * neg; c += 1
    o = o[:int(SR * dur)]; return o / (np.abs(o).max() + 1e-6)

# ---------------------------------------------------------------- texto
_fc = {}
def fuente(s, p=F8): return _fc.setdefault((s, p), ImageFont.truetype(p, s))
def a_bgra(im): a = np.array(im).astype(np.uint16); a[:, :, :3] = a[:, :, :3] * a[:, :, 3:] // 255; return a[:, :, [2, 1, 0, 3]].astype(np.uint8)
def pega_img(dst, im, cx, cy, k=1., alfa=1., giro=0.):
    if alfa <= .01 or k <= .01: return
    h, w = im.shape[:2]; M = Q.T(cx, cy) @ Q.G(giro) @ Q.E(k) @ Q.T(-w / 2, -h / 2); c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.]])
    x0, y0 = max(0, int(c[0].min())), max(0, int(c[1].min())); x1, y1 = min(W, int(c[0].max()) + 1), min(H, int(c[1].max()) + 1)
    if x1 > x0 and y1 > y0: Q.compon(dst, cv2.warpAffine(im, (Q.T(-x0, -y0) @ M)[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR), x0, y0, alfa)
_pal = {}
def palabra(tx, s, col):
    k = (tx, s, col)
    if k not in _pal:
        f = fuente(s); b = f.getbbox(tx, stroke_width=s // 7); p = 18; im = Image.new("RGBA", (b[2] - b[0] + 2 * p, int(s * 1.55) + 2 * p), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = (p - b[0], p)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((o[0], o[1] + 7), tx, font=f, fill=(6, 30, 18, 190), stroke_width=s // 7, stroke_fill=(6, 30, 18, 190))
        im = Image.alpha_composite(sh, im); d = ImageDraw.Draw(im); d.text(o, tx, font=f, fill=col + (255,), stroke_width=s // 7, stroke_fill=(14, 56, 34, 255)); _pal[k] = (a_bgra(im), f.getlength(tx))
    return _pal[k]
def etiqueta(tx, s=46, fondo=(255, 205, 74), col=(20, 56, 34), logo=False):
    k = ("et", tx, s, fondo, logo)
    if k not in _pal:
        f = fuente(s, F7); h = int(s * 1.9); x = h if logo else int(s * .8); im = Image.new("RGBA", (int(f.getlength(tx)) + x + int(s * .8), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, im.width - 1, h - 1], radius=h // 2, fill=fondo if len(fondo) == 4 else fondo + (255,)); d.text((x, h / 2), tx, font=f, fill=col + (255,), anchor="lm")
        if logo:
            q = h - 12; l = Image.open(os.path.join(HERE, "piezas", "logo.png")).convert("RGBA").resize((q, q), Image.LANCZOS); m = Image.new("L", (q * 3, q * 3)); ImageDraw.Draw(m).ellipse([0, 0, q * 3 - 1, q * 3 - 1], fill=255); l.putalpha(m.resize((q, q), Image.LANCZOS)); im.alpha_composite(l, (6, 6))
        _pal[k] = a_bgra(im)
    return _pal[k]

class Subtitulos:
    """grupos cortos de palabras; la que se está diciendo da un salto y las clave van en amarillo"""
    def __init__(s, guion, tiempos, x, exacto=None):
        e = energia(x); voz = np.cumsum(np.where(e > np.percentile(e, 95) * .07, 1., .08)); s.g = []
        for nf, (fr, (a, b)) in enumerate(zip(guion, tiempos)):
            ps = fr["t"].split(); w = np.array([len(p.strip("¡!¿?.,:;…")) + 1.8 + (2.5 if p[-1] in ",:;…" else 0) for p in ps]); cu = np.concatenate([[0], np.cumsum(w)]) / w.sum(); ia, ib = int(a * 100), min(len(voz) - 1, int(b * 100))
            tt = [(ia + np.searchsorted(voz[ia:ib + 1], voz[ia] + c * (voz[ib] - voz[ia]))) / 100 for c in cu]
            if exacto and exacto[nf]["palabras"]: w = exacto[nf]["palabras"]; tt = [q[0] for q in w] + [w[-1][1]]
            cl = {c.lower() for c in fr.get("hi", [])}; gr, n = [], 0
            for i, p in enumerate(ps):
                if gr and (n + len(p) > 17 or len(gr) >= 4 or ps[i - 1][-1] in ".,:;…!?"): s.g.append(gr); gr, n = [], 0
                gr.append((p, tt[i], tt[i + 1], p.lower().strip("¡!¿?.,:;…") in cl)); n += len(p) + 1
            if gr: s.g.append(gr)
        s.fin = [g[0][1] for g in s.g[1:]] + [s.g[-1][-1][2] + .5]
    def pinta(s, dst, t, y=330, tam=104):
        for g, f in zip(s.g, s.fin):
            if g[0][1] - .06 <= t < min(f - .06, g[-1][2] + .9): break
        else: return
        lin, cur, an = [], [], 0; z = tam
        while max(fuente(z).getlength(p[0]) for p in g) > 900: z -= 6
        sp = z * .30
        for p in g:
            l = palabra(p[0], z, (255, 255, 255))[1]
            if cur and an + sp + l > 930: lin.append((cur, an)); cur, an = [], 0
            cur.append((p, l)); an += l + (sp if len(cur) > 1 else 0)
        lin.append((cur, an)); y0 = y - (len(lin) - 1) * z * .60
        for j, (ps, an) in enumerate(lin):
            x = W / 2 - an / 2
            for (tx, a, b, cl), l in ps:
                k = rebote((t - a + .06) / .22)
                if t >= a - .06: pega_img(dst, palabra(tx, z, (255, 214, 64) if cl else (255, 255, 255))[0], x + l / 2, y0 + j * z * 1.2, max(.01, mezcla(.55, 1, k)) * (1.06 if a <= t < b else 1), min(1, (t - a + .06) / .08))
                x += l + sp

# ---------------------------------------------------------------- actuación
SUELTO = ("x", "y", "k", "giro", "cara", "cab", "aplasta", "sonrisa", "ceja_i", "ceja_d", "ang_i", "ang_d", "parp", "risa", "mira_x", "mira_y", "mi_x", "mi_y", "mi_a", "md_x", "md_y", "md_a", "bigote", "cx", "cy", "zoom")
def actuar(ep, tiempos, x, N, palabra_en):
    """calcula la postura de cada fotograma con muelles"""
    ab, an = boca(x, N); e = energia(x); ref = np.percentile(e, 93); rnd = random.Random(11); obj = {**Q.NEUTRO, "cx": 540., "cy": 960., "zoom": 1.}; v = dict.fromkeys(SUELTO, 0.); cur = dict(obj); man = ["abierta", "tij_c"]; pelo = ["melena", None, 0]; out = []; golpes = []
    ev = []
    for i, (fr, (a, b)) in enumerate(zip(ep.GUION, tiempos)):
        for f, d in fr["pose"]:   # f: fracción de la frase (0..1) o la palabra exacta que dispara el gesto
            ev.append((palabra_en(i, f) if isinstance(f, str) else a - .10 + f * (b - a) if f > 0 else a - .12, d, i))
    ev.sort(key=lambda z: z[0]); pi = 0; parpadeo = .9; salto = -9; em = 0; sb, vb, sh, vh = 0, 0, 0, 0
    for n in range(N):
        t = n / FPS; corte = False
        while pi < len(ev) and ev[pi][0] <= t + 1e-6 or (n == 0 and pi == 0):
            d = dict(ev[pi][1]); pi += 1
            if d.pop("limpia", True): obj = {**Q.NEUTRO, "cx": obj["cx"], "cy": obj["cy"], "zoom": obj["zoom"], "x": obj["x"], "y": obj["y"], "k": obj["k"]}
            if "mano_i" in d: man[0] = d.pop("mano_i")
            if "mano_d" in d: man[1] = d.pop("mano_d")
            if "pelo" in d: pelo = [pelo[0], d.pop("pelo"), t]
            if d.pop("salta", False): salto = t
            corte = d.pop("corte", False) or n == 0; obj.update(d)
            if corte: cur.update({k: float(obj[k]) for k in ("cx", "cy", "zoom", "x", "y", "k")}); v.update(dict.fromkeys(("cx", "cy", "zoom", "x", "y", "k"), 0.))
        px = cur["x"]
        for k in SUELTO:
            cam = k in ("cx", "cy", "zoom"); w = 2 * math.pi * (1.1 if cam else 2.6 if k[0] in "mxyk" and k not in ("mira_x", "mira_y") else 3.4); z = 1. if cam or k in ("parp", "risa") else .62
            for _ in range(4): v[k] += (w * w * (obj[k] - cur[k]) - 2 * z * w * v[k]) / FPS / 4; cur[k] += v[k] / FPS / 4
        el = float(e[min(len(e) - 1, int(t * 100))]) / ref if t * 100 < len(e) else 0; em += (min(1, el) - em) * .35
        p = dict(cur); p["abre"] = float(ab[n]); p["ancho"] = float(an[n])
        p["giro"] += 1.3 * math.sin(t * 1.9) + .8 * math.sin(t * 3.1 + 1); p["cara"] += .05 * math.sin(t * 1.3 + 2) + .04 * math.sin(t * 2.3); p["aplasta"] += .10 * math.sin(t * 3.6) - .32 * (em - .4); p["cab"] += 2 * math.sin(t * 2.1)
        for k in ("ceja_i", "ceja_d"): p[k] += .55 * (em - .35)
        for k, s in (("mi_y", 1), ("md_y", 1)): p[k] += .16 * (em - .4) + .05 * math.sin(t * 2.6 + (k == "mi_y"))
        p["mi_a"] += 5 * math.sin(t * 5.1) * em; p["md_a"] += 5 * math.sin(t * 4.7 + 1) * em; p["bigote"] += 6 * (em - .4)
        u = t - parpadeo
        if u > .26: parpadeo = t + rnd.choice([1.3, 2.1, 2.8, 3.4, .35])
        elif u > 0: p["parp"] = max(p["parp"], math.sin(math.pi * u / .26) ** .7)
        u = (t - salto) / .55
        if 0 <= u < 1.35: p["bote"] = max(0, math.sin(math.pi * min(1, u)) * .75); p["aplasta"] += -.5 * math.sin(math.pi * min(1, u)) + (.9 * math.sin(math.pi * (u - 1) / .35) if u > 1 else 0)
        ac = -(cur["x"] - px) * .010 + math.radians(p["giro"]) * -.5
        vh += ((ac * .8 - sh) * 260 - 11 * vh) / FPS; sh += vh / FPS; vb += ((ac * 90 - 14 * (em - .4) * math.sin(t * 9) - sb) * 200 - 8 * vb) / FPS; sb += vb / FPS
        p["pelo_mec"] = float(np.clip(sh, -.16, .16)); p["brote_mec"] = float(np.clip(sb, -22, 22))
        mz = suave((t - pelo[2]) / .16) if pelo[1] else 0
        if mz >= 1: pelo = [pelo[1], None, 0]; mz = 0
        out.append((p, tuple(man), (pelo[0], pelo[1], mz)))
    return out

class Camara:
    def __init__(s, p): s.cx, s.cy, s.z = p["cx"], p["cy"], p["zoom"]
    def p(s, x, y): return (x - s.cx) * s.z + W / 2, (y - s.cy) * s.z + H / 2
    def M(s, x, y, k): a, b = s.p(x, y); return Q.lienzo(a, b, k * s.z)
_bg = {}
def fondo(dst, cam, n):
    if n not in _bg: im = cv2.imread(os.path.join(Q.DIR, f"fondo_{n}.png")); _bg[n] = im if im.shape[1] == 1240 else cv2.resize(im, (1240, 2140))
    im = _bg[n]; z = 1 + (cam.z - 1) * .62; M = Q.T(W / 2 - (cam.cx - 540) * .55 * z, H / 2 - (cam.cy - 960) * .62 * z) @ Q.E(z) @ Q.T(-620, -1070)
    cv2.warpAffine(im, M[:2], (W, H), dst, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE)

class Ctx: pass
def preparar(mod, voz, cortes=None):
    ep = importlib.import_module(mod); x = leer(voz); fr = [g["t"] for g in ep.GUION]
    ex = json.load(open(voz + ".json")) if os.path.exists(voz + ".json") and not cortes else None
    if ex: ti = [(q["ini"], q["fin"]) for q in ex]
    elif cortes:
        c = cortes; sg = tramos(x); ti = []
        for a, b in zip(c[:-1], c[1:]): d = [s for s in sg if s[1] > a + .03 and s[0] < b - .03]; ti.append((max(a, d[0][0]), min(b, d[-1][1])) if d else (a, b))
    else: ti = alinear(fr, tramos(x))
    R = Ctx(); R.ep, R.x, R.ti = ep, x, ti; R.dur = ti[-1][1] + 1.5; R.N = int(R.dur * FPS); x = np.pad(x, (0, max(0, int((R.dur + .5) * SR) - len(x)))); R.x = x
    R.sub = Subtitulos(ep.GUION, ti, x, ex); R.sub_t = lambda *z: sub_t(R, *z); R.act = actuar(ep, ti, x, R.N, R.sub_t); ep.R = R; return R
def cuadro(R, n):
    t = n / FPS; i = 0
    while i + 1 < len(R.ti) and t >= R.ti[i + 1][0] - .12: i += 1
    a = R.ti[i][0] - .12 if i else 0; fin = R.ti[i + 1][0] - .12 if i + 1 < len(R.ti) else R.dur
    p, man, pelo = R.act[n]; cam = Camara(p); dst = np.zeros((H, W, 3), np.uint8); fondo(dst, cam, getattr(R.ep, "FONDO", "dia"))
    u = Ctx(); u.t, u.i, u.s, u.d, u.cam, u.p, u.voz = t, i, t - a, fin - a, cam, p, R.ti[i][1] - R.ti[i][0]; u.desde = lambda j: t - (R.ti[j][0] - .12)
    u.en = lambda j, pal, k=0: R.sub_t(j, pal, k)
    R.ep.detras(dst, u); X, Y = cam.p(p["x"], p["y"]); e = {**p, "x": X, "y": Y, "k": p["k"] * cam.z}
    if getattr(R.ep, "visible", lambda u: True)(u): Q.podarin(dst, e, pelo[0], man[0], man[1], pelo2=pelo[1], mez=pelo[2])
    R.ep.delante(dst, u)
    if i < len(R.ti) - 1: m = etiqueta(R.ep.CUENTA, 34, (10, 44, 28, 150), (255, 255, 255), True); pega_img(dst, m, 40 + m.shape[1] / 2, 178)
    R.sub.pinta(dst, t, **(R.ep.GUION[i].get("sub") or {})); return dst
def sub_t(R, j, pal, k=0):
    a = R.ti[j][0]; b = R.ti[j][1] + .01; c = [w[1] for g in R.sub.g for w in g if a - .01 <= w[1] <= b and w[0].lower().strip("¡!¿?.,:;…") == pal]; return c[k] if c else a
def mezcla_audio(R, vol):
    o = R.x[:int(R.dur * SR)].copy(); m = musica(R.dur)[:len(o)]; en = np.repeat(energia(R.x), SR // 100)[:len(o)]; en = np.convolve(en[::441], np.ones(25) / 25, "same").repeat(441)[:len(o)]; en = np.pad(en, (0, len(o) - len(en)), "edge"); ba = vol * (1 - .45 * np.minimum(1, en / (np.percentile(en, 90) + 1e-6))); m *= ba
    f = np.ones(len(o)); q = int(SR * .9); f[-q:] = np.linspace(1, 0, q); o += m * f
    for t, n, g in R.ep.sonidos(R):
        s = fx(n) * g; i = int(max(0, t) * SR); k = min(len(s), len(o) - i)
        if k > 0: o[i:i + k] += s[:k] * .5
    return np.tanh(o * 1.05) * .93
def tanda(mod, voz, cortes, a, b, sal):
    R = preparar(mod, voz, cortes);
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-threads", "1", "-pix_fmt", "yuv420p", sal], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(cuadro(R, n).tobytes())
    p.stdin.close(); assert p.wait() == 0
# el limitador trabaja a 4x para que no se cuelen picos entre muestras
FILTRO = "loudnorm=I=-14.5:TP=-2,lowpass=f=13500,aresample=176400,alimiter=limit=0.72:attack=2:release=60:level=false,aresample=44100"
def main():
    A = argparse.ArgumentParser(); A.add_argument("ep"); A.add_argument("voz"); A.add_argument("sal"); A.add_argument("--cortes"); A.add_argument("--musica", type=float, default=.11); A.add_argument("--en"); A = A.parse_args()
    co = [float(v) for v in A.cortes.split(",")] if A.cortes else None; R = preparar(A.ep, A.voz, co)
    print("duración", round(R.dur, 1), "s ·", R.N, "fotogramas"); [print(f"{a:6.2f}-{b:6.2f}  {g['t']}") for g, (a, b) in zip(R.ep.GUION, R.ti)]
    if A.sal.endswith(".png"):
        ts = [float(v) for v in A.en.split(",")] if A.en else [mezcla(a, b, f) for a, b in R.ti for f in (.35, .92)]
        im = [cv2.resize(cuadro(R, min(R.N - 1, int(t * FPS))), (360, 640), interpolation=cv2.INTER_AREA) for t in ts]; c = 8 if len(im) > 4 else len(im); im += [np.zeros_like(im[0])] * (-len(im) % c); cv2.imwrite(A.sal, np.vstack([np.hstack(im[i:i + c]) for i in range(0, len(im), c)])); return
    n = min(os.cpu_count() or 2, 4); lim = np.linspace(0, R.N, n + 1).astype(int); tm = [f"{A.sal}.{i}.mp4" for i in range(n)]; ps = [Process(target=tanda, args=(A.ep, A.voz, co, int(lim[i]), int(lim[i + 1]), tm[i])) for i in range(n)]
    [p.start() for p in ps]; import wave
    au = mezcla_audio(R, A.musica); wv = A.sal + ".wav"; w = wave.open(wv, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes()); w.close(); [p.join() for p in ps]; assert all(p.exitcode == 0 for p in ps)
    ls = A.sal + ".txt"; open(ls, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in tm))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", ls, "-i", wv, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-af", FILTRO, "-ar", "44100", "-shortest", "-movflags", "+faststart", A.sal], check=True); [os.remove(f) for f in tm + [wv, ls]]; print("hecho:", A.sal)
if __name__ == "__main__": main()
