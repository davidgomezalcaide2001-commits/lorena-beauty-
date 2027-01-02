"""Episodio 1 · Tu planta tiene un jefe (la punta frena a los brotes de abajo)
Fuentes: Mason et al. 2014, PNAS 111(16):6092 (azúcar y 2,5 h en guisante) · UC ANR, pinzado de la albahaca."""
import math, random
import numpy as np, cv2
import podarin as Q, motor as M
from podarin import suave, sale, rebote, mezcla, T, E, G, P
CUENTA = "@saviasecreta"; FONDO = "dia"
PX, PY, PK = 285., 1440., 150.       # planta: centro, nivel de tierra y escala
CORTE = 3.72                          # altura del corte
IZQ = dict(x=752., y=1640., k=136.)   # Podarín cuando comparte plano con la planta
def tij(dx=0, dy=0, a=62):            # mano izquierda con las cuchillas justo en la línea de corte
    b = math.radians(a); k = IZQ["k"]; return dict(mi_x=(PX + 1.42 * k * math.sin(b) + dx - IZQ["x"]) / k, mi_y=(IZQ["y"] - (PY - CORTE * PK * Q.COS + 1.42 * k * math.cos(b) + dy)) / k - 1.12, mi_a=a)

GUION = [
 dict(t="¡Ozú, illo! ¡Tu planta tiene un jefe!", voz="¡Ozú, illo! ¡Tu planta tiene un jefe!", hi=["jefe"], sub=dict(y=372, tam=124), pose=[
   (0, dict(corte=True, x=540, y=1640, k=170, cx=540, cy=1190, zoom=1.42, mi_x=-1.75, mi_y=2.1, mi_a=8, mano_i="senala", mano_d="tij_c", ceja_i=.9, ceja_d=-.2, ang_d=-14, cara=.12, giro=-5, parp=.12, sonrisa=.3)),
   (.55, dict(cx=540, cy=1170, zoom=1.55, mi_x=-1.6, mi_y=2.4, mi_a=4, ceja_i=1, ceja_d=1, cara=-.05, giro=3, sonrisa=.6))]),
 dict(t="Y como no le cortes la cabeza, ramas… ¡ni mijita!", voz="Y como no le corte la cabesa, rama... ¡ni mijita!", hi=["cortes", "cabeza", "mijita"], sub=dict(y=372, tam=112), pose=[
   (0, dict(corte=True, cx=540, cy=1110, zoom=1.12, md_x=2.0, md_y=2.2, md_a=-18, mano_i="abierta", ang_i=-20, ang_d=-20, ceja_i=-.5, ceja_d=-.5, parp=.28, cara=.14, giro=4, mira_x=.5, mira_y=.4)),
   (.42, dict(md_x=1.75, md_y=2.5, md_a=4, mano_d="tij_a", ang_i=-22, ang_d=-22, ceja_i=-.6, ceja_d=-.6, parp=.3, giro=-3, cara=-.05)),
   (.50, dict(limpia=False, mano_d="tij_c")),
   ("ramas", dict(mi_x=-2.0, mi_y=1.5, mi_a=55, md_x=2.0, md_y=1.5, md_a=-50, ceja_i=.8, ceja_d=.8, cara=0, sonrisa=.2, giro=2))]),
 dict(t="Soy Podarín, y me pelo yo solo, ¡que el barbero está carísimo!", voz="Soy Podarín, y me pelo yo solo, ¡que er barbero está carísimo!", hi=["podarín", "pelo", "carísimo"], sub=dict(y=345, tam=112), pose=[
   (0, dict(corte=True, x=540, y=1490, k=143, cx=540, cy=960, zoom=1., md_x=1.35, md_y=3.5, md_a=35, mano_d="tij_a", ceja_i=.8, ceja_d=.8, mira_x=.5, mira_y=.9, giro=-3, sonrisa=.9)),
   (.14, dict(limpia=False, mano_d="tij_c", pelo="redondo", giro=3)),
   (.36, dict(md_x=2.0, md_y=.6, md_a=-140, mi_x=-2.0, mi_y=2.2, mi_a=22, mano_i="abierta", salta=True, risa=.55, ceja_i=1, ceja_d=1, sonrisa=1)),
   (.62, dict(mi_x=-1.9, mi_y=2.3, mi_a=-8, risa=0, ceja_i=.5, ceja_d=.5, sonrisa=1, cara=.05))]),
 dict(t="El jefe es la punta: ¡ahí arriba, con más cara que espalda!", voz="Er jefe e la punta: ¡ahí arriba, con má cara que esparda!", hi=["jefe", "punta", "cara", "espalda"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, **IZQ, cx=540, cy=960, zoom=1., mi_x=-2.0, mi_y=3.3, mi_a=40, mano_i="senala", cara=-.32, mira_x=-.9, mira_y=.8, ceja_i=.6, ceja_d=.6, giro=3)),
   (.45, dict(cx=500, cy=930, zoom=1.14, mi_x=-2.15, mi_y=3.5, mi_a=48, cara=-.1, ceja_i=-.2, ceja_d=.9, ang_i=-10, parp=.2, giro=-2, sonrisa=.3))]),
 dict(t="Se pone hasta arriba de azúcar, y los brotes de abajo… ¡a dos velas!", voz="Se pone hasta arriba de asúca, y lo brote de abajo... ¡a do vela!", hi=["arriba", "azúcar", "velas"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=520, cy=975, zoom=1.04, mi_x=-2.0, mi_y=1.7, mi_a=40, mano_i="abierta", cara=-.28, mira_x=-.8, mira_y=.7, ang_i=-14, ang_d=-14, ceja_i=-.2, ceja_d=-.2)),
   (.52, dict(cx=450, cy=1040, zoom=1.24, mi_x=-2.0, mi_y=1.0, mi_a=80, cara=-.25, mira_x=-.9, mira_y=-.2, ang_i=16, ang_d=16, ceja_i=.5, ceja_d=.5, sonrisa=.05, giro=4))]),
 dict(t="Pero cortas la punta… ¡chas! ¡A la calle, sinvergüenza!", voz="Pero corta la punta... ¡chas! ¡A la calle, sinvergüensa!", hi=["cortas", "chas", "calle"], sub=dict(y=372, tam=118), pose=[
   (0, dict(corte=True, cx=520, cy=960, zoom=1.03, **tij(60, 30), mano_i="tij_a", cara=-.25, mira_x=-.8, mira_y=.9, ang_i=-20, ang_d=-20, ceja_i=-.4, ceja_d=-.4, parp=.3, sonrisa=.9)),
   (.50, dict(cx=470, cy=900, zoom=1.18, **tij(), mano_i="tij_a", cara=-.25, mira_x=-.8, mira_y=.9, ang_i=-22, ang_d=-22, ceja_i=-.5, ceja_d=-.5, parp=.32, sonrisa=1)),
   ("chas", dict(limpia=False, mano_i="tij_c", parp=0, ceja_i=1, ceja_d=1, ang_i=0, ang_d=0)),
   ("calle", dict(mi_x=-2.1, mi_y=2.6, mi_a=75, mano_i="senala", cara=-.3, mira_x=-.9, mira_y=.5, ang_i=-16, ang_d=-16, sonrisa=.9, giro=5))]),
 dict(t="El azúcar se reparte, ¡y los de abajo se despiertan como si empezara la Feria!", voz="El asúca se reparte, ¡y lo de abajo se despiertan como si empesara la Feria!", hi=["reparte", "despiertan", "feria"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=450, cy=1060, zoom=1.22, mi_x=-2.0, mi_y=1.8, mi_a=50, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.3, ceja_i=.6, ceja_d=.6, sonrisa=.7)),
   ("despiertan", dict(mi_x=-1.9, mi_y=2.6, mi_a=15, md_x=1.9, md_y=2.6, md_a=-15, mano_d="abierta", salta=True, cara=-.2, mira_x=-.7, ceja_i=1, ceja_d=1, sonrisa=1, cx=510, cy=1000, zoom=1.08))]),
 dict(t="En guisantes se vio en dos horas y media. ¡Mi cuñado tarda más en levantarse!", voz="En guisante se vio en do hora y media. ¡Mi cuñao tarda má en levantarse!", pausa=.55, hi=["dos", "horas", "media", "cuñado"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=540, cy=960, zoom=1., mi_x=-1.9, mi_y=2.3, mi_a=30, mano_i="senala", mano_d="tij_c", cara=-.15, mira_x=-.6, mira_y=.9, ceja_i=.4, ceja_d=.4)),
   ("dos", dict(mi_x=-1.75, mi_y=1.55, mi_a=-12, md_x=1.8, md_y=1.5, md_a=14, mano_i="abierta", mano_d="abierta", ceja_i=1.1, ceja_d=1.1, mira_y=.2, cara=.05, sonrisa=.1)),
   ("mi", dict(corte=True, cx=752, cy=1200, zoom=1.72, mi_x=-1.5, mi_y=1.5, mi_a=-18, mano_i="abierta", parp=.45, ceja_i=-.3, ceja_d=1, ang_d=-10, mira_x=.75, cara=.18, sonrisa=-.2, giro=-5)),
   ("levantarse", dict(limpia=False, mira_x=0, cara=0, parp=.5, ceja_i=-.2, ceja_d=-.2, ang_d=0))]),
 dict(t="Por eso tu albahaca está larga y flaca, como un galgo a dieta: ¡nunca le has cortado la punta!", voz="Por eso tu arbahaca está larga y flaca, como un gargo a dieta: ¡nunca le has cortao la punta!", hi=["larga", "flaca", "galgo", "nunca"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=540, cy=960, zoom=1., mi_x=-2.0, mi_y=1.6, mi_a=45, mano_i="abierta", mano_d="tij_c", cara=-.3, mira_x=-.8, mira_y=.9, ang_i=14, ang_d=14, ceja_i=.5, ceja_d=.5, sonrisa=.0, giro=3)),
   ("nunca", dict(corte=True, cx=752, cy=1180, zoom=1.62, mi_x=-1.55, mi_y=1.75, mi_a=-6, mano_i="senala", cara=0, ang_i=-18, ang_d=10, ceja_i=-.4, ceja_d=.9, parp=.15, sonrisa=.2, giro=-5))]),
 dict(t="Corta justo encima de un par de hojas, y salen dos ramas. ¡Dos por uno, como en el súper!", voz="Corta justo ensima de un par de hoja, y salen do rama. ¡Do por uno, como en er súper!", hi=["encima", "hojas", "dos", "uno"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=420, cy=900, zoom=1.32, **tij(80, 40), mano_i="tij_a", cara=-.3, mira_x=-.9, mira_y=.8, ceja_i=.3, ceja_d=.3)),
   (.22, dict(cx=400, cy=890, zoom=1.42, **tij(), mano_i="tij_a", cara=-.3, mira_x=-.9, mira_y=.8)),
   ("y", dict(limpia=False, mano_i="tij_c")),
   ("salen", dict(cx=480, cy=930, zoom=1.15, mi_x=-1.9, mi_y=2.0, mi_a=30, mano_i="abierta", cara=-.25, mira_x=-.8, mira_y=.8, ceja_i=1, ceja_d=1, sonrisa=1)),
   ("por", dict(mi_x=-1.9, mi_y=2.0, mi_a=8, mano_i="pulgar", risa=.5, cara=0, ceja_i=.9, ceja_d=.9, sonrisa=1, salta=True, giro=-4))]),
 dict(t="Así que no la maltratas: estás despidiendo al jefe. ¡Y sin finiquito ni ná!", voz="Así que no la martrata: está despidiendo al jefe. ¡Y sin finiquito ni ná!", pausa=.6, hi=["despidiendo", "jefe", "finiquito"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, cx=540, cy=960, zoom=1., mi_x=-2.0, mi_y=1.4, mi_a=50, md_x=2.0, md_y=1.4, md_a=-50, mano_i="abierta", mano_d="abierta", ang_i=12, ang_d=12, ceja_i=.6, ceja_d=.6, cara=.02)),
   ("estás", dict(mi_x=-2.0, mi_y=2.2, mi_a=70, mano_i="senala", cara=-.25, mira_x=-.8, mira_y=-.3, ang_i=-14, ang_d=-14, ceja_i=.1, ceja_d=.7, risa=.25, sonrisa=1, giro=3)),
   ("sin", dict(mi_x=-1.6, mi_y=1.7, mi_a=-10, md_x=1.6, md_y=1.7, md_a=10, mano_i="abierta", mano_d="abierta", risa=.7, sonrisa=1, ceja_i=1, ceja_d=1, salta=True, giro=-3))]),
 dict(t="Guarda este vídeo y sígueme para más cosas que no sabías, ¡miarma!", voz="Guarda este vídeo y sígueme pa má cosa que no sabía, ¡miarma!", hi=["guarda", "sígueme"], sub=dict(y=345, tam=108), pose=[
   (0, dict(corte=True, x=540, y=1480, k=143, cx=540, cy=960, zoom=1., mi_x=-1.9, mi_y=2.2, mi_a=12, mano_i="pulgar", mano_d="tij_c", md_x=1.9, md_y=1.2, md_a=-35, salta=True, ceja_i=.9, ceja_d=.9, sonrisa=1, risa=.3)),
   (.42, dict(mi_x=-1.75, mi_y=1.7, mi_a=-10, mano_i="senala", cara=0, ceja_i=.9, ceja_d=.3, sonrisa=1)),
   (.97, dict(mi_x=-1.9, mi_y=2.2, mi_a=12, mano_i="pulgar", risa=.8, sonrisa=1, ceja_i=.8, ceja_d=.8, salta=True))]),
]

# ------------------------------------------------------------------ la planta
NOD = [(z * Q.COS) for z in (.75, 1.45, 2.15, 2.85, 3.5)]; VERDE = (1.35, 1.85, .74)
def ojitos(dst, L, sep, r, parp, risa, mx, my):
    for s in (-1, 1):
        O = L @ T(sep * s, 0) @ E(r); Q.pega(dst, "ojo", O)
        I = O @ T(mx * .17, my * .17) @ E(1.15)
        Q.pega(dst, "iris", I); q = [P(I, -.1 + .08 * math.cos(a), .12 + .08 * math.sin(a)) for a in np.linspace(0, 6.28, 14)]; Q.poli(dst, q, (255, 255, 255))
        for c, up in ((risa, False), (parp, True)):
            if c <= .02: continue
            lim = mezcla(.58, -.5, c) if up else mezcla(-.58, .15, c)
            def mk(x0, y0, x1, y1): m = np.zeros((y1 - y0, x1 - x0), np.uint8); xs = np.linspace(-.7, .7, 15); q = [P(O, x, lim + (.12 * (1 - (x / .6) ** 2) if not up else -.05 * (1 - (x / .6) ** 2))) for x in xs] + [P(O, .7, .9 if up else -.9), P(O, -.7, .9 if up else -.9)]; Q.poli(m, np.array(q) - [x0, y0], 255); return m
            Q.pega(dst, "parpado", O, mascara=mk, tinte=VERDE)
            b = [P(O, x, lim + (.12 * (1 - (x / .6) ** 2) if not up else -.05 * (1 - (x / .6) ** 2))) for x in np.linspace(-.44, .44, 11)]; Q.poli(dst, b, (28, 84, 40), Q.esc(O) * .06, False)
def jefe(dst, L, t, humor="chulo", corona=True):
    Q.pega(dst, "punta", L); B = L @ T(0, .52)
    if humor == "chulo": ojitos(dst, B @ T(0, .05), .135, .25, .42, 0, .55 * math.sin(t * 1.4), -.1); bo = (.0, .55, 1.3)
    elif humor == "susto": ojitos(dst, B @ T(0, .06), .14, .29, 0, 0, .2 * math.sin(t * 30), .1); bo = (.62, .05, -1.1)
    else: ojitos(dst, B @ T(0, .05), .135, .25, .25, 0, -.8, -.2); bo = (.0, .4, -1.)
    Q.dibuja_boca(dst, B @ T(0, -.13) @ E(.40), *bo)
    if corona: Q.pega(dst, "corona", L @ T(0, .80) @ G(4 * math.sin(t * 2.2)) @ E(.85))
def brillo(dst, x, y, r, a=1.):
    x0, y0, x1, y1 = int(max(0, x - 3 * r)), int(max(0, y - 3 * r)), int(min(M.W, x + 3 * r)), int(min(M.H, y + 3 * r))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - x, yy - y) / r; g = (np.exp(-(d * .9) ** 2) * .75 * a)[:, :, None]; n = (np.clip((1 - d) * r * .6, 0, 1) * a)[:, :, None]; z = np.clip((.55 - np.hypot(xx - x + r * .3, yy - y + r * .3) / r) * 3, 0, 1)[:, :, None] * a
    q = dst[y0:y1, x0:x1].astype(np.float32); q = q + (np.array([90, 215, 255]) - q) * g; q = q + (np.array([40, 180, 255]) - q) * n; q = q + (np.array([215, 250, 255]) - q) * z * .8; dst[y0:y1, x0:x1] = q.astype(np.uint8)
def planta(dst, cam, t, cortada=False, yemas=None, ramas=None, azucar=None, alto=1., ancho=1., humor="chulo", meneo=0., sombra=True):
    """yemas: 0 dormidas..1 despiertas · ramas: lista de 5 crecimientos · azucar: 'sube' | 'reparte'"""
    x, y = cam.p(PX, PY); k = PK * cam.z
    if sombra: Q.elipse_sombra(dst, x, y + 1.22 * k, k * 1.0, k * .2, .45)
    L = Q.lienzo(x, y, k); S = L @ Q.cizalla(.012 * math.sin(t * 1.7) + meneo) @ E(ancho, alto)
    if ramas:
        for i, g in enumerate(ramas):
            if g > .02 and i % 2: [Q.pega(dst, "rama", S @ T(.04 * s, NOD[i]) @ E(s * g * .92, g * .92)) for s in (-1, 1)]
    Q.pega(dst, "planta", S)
    if azucar:
        for j in range(16):
            f = (j / 16 + t * (.42 if azucar == "sube" else .36)) % 1; rn = random.Random(j); dx = rn.uniform(-.05, .05)
            if azucar == "sube": X, Yy, al = dx, .1 + f * 3.9, min(1, f * 8)
            else:
                nd = NOD[1 + j % 4]; lado = -1 if j % 8 < 4 else 1; u = min(1, f * 1.5); X = dx + (0 if u < .8 else (u - .8) / .2 * .30 * lado); Yy = .1 + min(1, u / .8) * (nd - .1) + (0 if u < .8 else (u - .8) * .7); al = min(1, f * 8) * (1 - suave((f - .68) / .12))
            if al > .02: q = P(S, X, Yy); brillo(dst, *q, .085 * k * (1 + .15 * math.sin(t * 9 + j)), al)
    if ramas:
        for i, g in enumerate(ramas):
            if g > .02 and not i % 2: [Q.pega(dst, "rama", S @ T(.04 * s, NOD[i]) @ E(s * g * .92, g * .92)) for s in (-1, 1)]
    if yemas is not None:
        for i in (1, 2, 3, 4):
            for s in (-1, 1):
                w = suave(yemas * 1.6 - (4 - i) * .15 - (.08 if s > 0 else 0)); hop = math.sin(math.pi * min(1, max(0, yemas * 1.6 - (4 - i) * .15))) * .12
                Y = S @ T(.24 * s, NOD[i] + .05 + hop) @ G(-12 * s * (1 - w)) @ E((1.40 + .25 * w) * (1 + (0 if w > .5 else .03 * math.sin(t * 2.2 + i))))
                Q.pega(dst, "yema", Y); c = Y @ T(0, .16)
                if w < .5:
                    for e in (-1, 1): Q.poli(dst, [P(c, .065 * e + .038 * math.cos(a), .01 + .03 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 9)], (36, 84, 40), k * .020, False)
                    Q.poli(dst, [P(c, .018 * math.cos(a), -.06 + .014 * math.sin(a)) for a in np.linspace(0, 6.28, 10)], (40, 84, 60))
                else: ojitos(dst, c @ T(0, .02), .065, .125, 0, .25, .3 * math.sin(t * 2 + i), .2); Q.dibuja_boca(dst, c @ T(0, -.055) @ E(.18), .5, .5, 1.)
        if yemas < .3:
            for j in range(4):
                f = (t * .45 + j / 4) % 1; i = 1 + j; s = 1 if j % 2 else -1; q = P(S, s * (.42 + .25 * f), NOD[i] + .25 + .55 * f); M.pega_img(dst, M.palabra("z", 60, (255, 255, 255))[0], *q, cam.z * (.45 + .5 * f), (1 - f) * min(1, f * 6) * (1 - yemas / .3), 12 * math.sin(f * 6))
    if not cortada: jefe(dst, S @ T(0, 3.95 * Q.COS) @ E(1.42 / max(.5, ancho), 1.42 / alto), t, humor)
    return S
def linea_corte(dst, cam, t, a):
    if a <= .01: return
    x, y = cam.p(PX, PY - CORTE * PK * Q.COS); w = 1.15 * PK * cam.z * a; n = 9
    for i in range(n):
        x0 = x - w + 2 * w * i / n; Q.poli(dst, [(x0, y), (x0 + w / n * 1.15, y)], (255, 255, 255), 9 * cam.z, False); Q.poli(dst, [(x0, y), (x0 + w / n * 1.15, y)], (48, 58, 235), 5.5 * cam.z, False)
def hojas_volando(dst, x, y, t, n=26, k=1., sem=1):
    r = random.Random(sem)
    for _ in range(n):
        a, v, w, z = r.uniform(-2.9, -.2), r.uniform(260, 820), r.uniform(-400, 400), r.uniform(.22, .42)
        px, py = x + math.cos(a) * v * t * (1 - .25 * t) + r.uniform(-60, 60), y + math.sin(a) * v * t + 700 * t * t
        if t < 1.5: Q.pega(dst, "bigote", Q.lienzo(px, py, 170 * k * z) @ G(r.uniform(0, 360) + w * t) @ E(1, abs(math.cos(t * 7 + w)) * .7 + .3), min(1, (1.5 - t) * 3))
def confeti_hojas(dst, t): hojas_volando(dst, 540, 900, t, 30, 1, 4)
def reloj(dst, x, y, r, a, k):
    if k <= .02: return
    r *= k; c = lambda R, q, cx=x, cy=y: Q.poli(dst, [(cx + R * math.cos(b), cy + R * math.sin(b)) for b in np.linspace(0, 6.2832, 72, endpoint=False)], q)
    Q.elipse_sombra(dst, x, y + r * .12, r * 1.15, r * 1.15, .35); c(r, (38, 120, 226)); c(r * .97, (64, 158, 250)); c(r * .84, (40, 96, 170)); c(r * .82, (236, 250, 255))
    u = a % 720; ang = math.radians(u * .5 - 90); q = [(x, y)] + [(x + r * .80 * math.cos(b), y + r * .80 * math.sin(b)) for b in np.linspace(math.radians(-90), ang, 40)]; Q.poli(dst, q, (150, 222, 255))
    for h in range(12): b = h * math.pi / 6; Q.poli(dst, [(x + r * .68 * math.cos(b), y + r * .68 * math.sin(b)), (x + r * .76 * math.cos(b), y + r * .76 * math.sin(b))], (52, 70, 60), r * (.055 if h % 3 == 0 else .03), False)
    for g, L, w, co in ((u / 2, .44, .085, (40, 62, 40)), (u * 6, .64, .055, (40, 62, 40))): b = math.radians(g - 90); Q.poli(dst, [(x, y), (x + r * L * math.cos(b), y + r * L * math.sin(b))], co, r * w, False)
    c(r * .075, (40, 50, 226))
def cartel(tx):
    k = ("cartel", tx)
    if k not in M._pal:
        from PIL import Image, ImageDraw
        f = M.fuente(92); w, h = int(f.getlength(tx)) + 130, 170; S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = random.Random(2)
        d.rounded_rectangle([0, 12 * S, w * S - 1, h * S - 1], 30 * S, fill=(92, 52, 24, 255)); d.rounded_rectangle([0, 0, w * S - 1, (h - 14) * S], 30 * S, fill=(196, 128, 70, 255)); d.rounded_rectangle([10 * S, 8 * S, (w - 10) * S, (h - 24) * S], 22 * S, fill=(214, 148, 86, 255))
        for _ in range(9): y = R.randint(22, h - 40) * S; x = R.randint(20, w - 150) * S; d.line([(x, y), (x + R.randint(60, 180) * S, y + R.randint(-3, 3) * S)], fill=(190, 122, 66, 255), width=3 * S)
        im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im); d.text((w / 2, h / 2 - 6), tx, font=f, fill=(255, 250, 232, 255), anchor="mm", stroke_width=7, stroke_fill=(84, 44, 18, 255)); M._pal[k] = M.a_bgra(im)
    return M._pal[k]
def guardar():
    if "guardar" not in M._pal:
        from PIL import Image, ImageDraw
        S = 4; im = Image.new("RGBA", (190 * S, 190 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([0, 8 * S, 188 * S, 189 * S], fill=(10, 50, 30, 90)); d.ellipse([2 * S, 0, 186 * S, 182 * S], fill=(255, 205, 74, 255)); d.polygon([(62 * S, 42 * S), (126 * S, 42 * S), (126 * S, 142 * S), (94 * S, 114 * S), (62 * S, 142 * S)], fill=(20, 62, 38, 255)); M._pal["guardar"] = M.a_bgra(im.resize((190, 190), Image.LANCZOS))
    return M._pal["guardar"]

# ------------------------------------------------------------------ escenas
def t_chas(R): return R.sub_t(5, "chas")
def t_corte9(R): return R.sub_t(9, "y")
def detras(dst, u):
    i, s, d, t, cam = u.i, u.s, u.d, u.t, u.cam; f = s / d
    if i == 3: planta(dst, cam, t, alto=mezcla(.3, 1, rebote(s / .45)))
    if i == 4: planta(dst, cam, t, yemas=0., azucar="sube")
    if i == 5:
        c = t - t_chas(R); planta(dst, cam, t, cortada=c > 0, yemas=0., humor="chulo" if t < R.sub_t(5, "la") else "susto", azucar="sube" if c < 0 else None, meneo=.02 * math.sin(c * 30) * math.exp(-c * 5) if c > 0 else 0)
    if i == 6: planta(dst, cam, t, cortada=True, yemas=suave((t - R.sub_t(6, "despiertan") + .15) / .9), azucar="reparte")
    if i == 7:
        g = suave((t - R.sub_t(7, "dos")) / .9); planta(dst, cam, t, cortada=True, yemas=1. if g < .25 else None, ramas=[0] + [g * v for v in (.45, .55, .65, .75)], azucar="reparte")
        k = rebote((s - .25) / .35) if t < R.sub_t(7, "mi") - .02 else 0; x, y = cam.p(300, 640); reloj(dst, x, y, 150 * cam.z, 150 * suave((s - .5) / max(.5, R.sub_t(7, "media") - R.ti[7][0] - .1)), k)
    if i == 8 and t < R.sub_t(8, "nunca"): planta(dst, cam, t, alto=mezcla(1, 1.20, rebote((t - R.sub_t(8, "larga")) / .4)), ancho=mezcla(1, .74, rebote((t - R.sub_t(8, "flaca")) / .4)))
    if i == 9:
        c = t - t_corte9(R); g = rebote((t - R.sub_t(9, "salen")) / .8); S = planta(dst, cam, t, cortada=c > 0, humor="chulo" if t < R.sub_t(9, "encima") else "susto", ramas=[0, 0, 0, 0, .9 * g] if g > 0 else None)
        if c < .1: linea_corte(dst, cam, t, sale((s - .5) / .4))
    if i == 10:
        g = rebote(s / .6); planta(dst, cam, t, cortada=True, ramas=[1.15 * g, 1.2 * g, 1.1 * g, 1.0 * g, .95 * g])
def delante(dst, u):
    i, s, d, t, cam = u.i, u.s, u.d, u.t, u.cam
    if i in (5, 9):
        c = t - (t_chas(R) if i == 5 else t_corte9(R))
        if 0 < c < 1.6:
            x, y = cam.p(PX - 190 * c, PY - 4.0 * PK * Q.COS - 420 * c + 1150 * c * c); jefe(dst, Q.lienzo(x, y, PK * 1.42 * cam.z) @ G(200 * c), t, "susto", False)
            x, y = cam.p(PX + 60 * c, PY - 4.8 * PK * Q.COS - 620 * c + 1150 * c * c); Q.pega(dst, "corona", Q.lienzo(x, y, PK * 1.42 * cam.z) @ G(-260 * c) @ E(.85))
            x, y = cam.p(PX, PY - CORTE * PK); hojas_volando(dst, x, y, c, 9, .7 * cam.z, 8)
    if i == 2:
        c = s - .12 - .14 * u.voz
        if c > 0: x, y = cam.p(540, 800); hojas_volando(dst, x, y, c, 34)
        k = (t - R.sub_t(2, "podarín") + .05) / .35; M.pega_img(dst, cartel("PODARÍN"), 540, 1590, rebote(k) if k > 0 else 0, 1, -2 + 1.5 * math.sin(t * 3))
    if i == 7:
        k = (t - R.sub_t(7, "dos") + .05) / .3
        if k > 0 and t < R.sub_t(7, "mi") - .02: M.pega_img(dst, M.etiqueta("2 h 30 min", 62), *cam.p(300, 845), rebote(k) * cam.z)
    if i == 10:
        c = t - R.sub_t(10, "despidiendo")
        if c > 0: n = c * 1.9; x = 330 - 230 * c; y = 1640 - abs(math.sin(math.pi * n)) * 80; L = Q.lienzo(*cam.p(x, y), 210) @ T(0, .16) @ G(-8 * math.sin(math.pi * 2 * n)); Q.elipse_sombra(dst, x, 1645, 60, 15, .4); jefe(dst, L, t, "triste", True)
        k = (t - R.sub_t(10, "finiquito") + .05) / .3
        if k > 0: M.pega_img(dst, M.etiqueta("FINIQUITO: 0 €", 64, (236, 62, 48), (255, 255, 255)), 440, 1560, rebote(k), 1, -5)
    if i == 9:
        k = (t - R.sub_t(9, "dos", 1) + .05) / .3
        if k > 0: M.pega_img(dst, M.etiqueta("2x1", 110, (236, 62, 48), (255, 255, 255)), *cam.p(300, 1180), rebote(k) * cam.z, 1, -10 + 3 * math.sin(t * 8))
    if i == 11:
        k = (t - R.sub_t(11, "guarda") + .05) / .35; M.pega_img(dst, guardar(), 850, 700 + 10 * math.sin(t * 5), rebote(k) if k > 0 else 0, 1, 6 * math.sin(t * 5))
        k = (t - R.sub_t(11, "sígueme") + .05) / .35; M.pega_img(dst, M.etiqueta("Sígueme  " + CUENTA, 52, logo=True), 500, 1580, (rebote(k) if k > 0 else 0) * (1 + .02 * math.sin(t * 6)))
def sonidos(R):
    a = [x[0] for x in R.ti]; d = [x[1] - x[0] for x in R.ti]; q = [(x - .22, "viento", .5) for x in a[1:]]
    q += [(a[0], "golpe", .8), (a[1] + .50 * d[1] - .2, "chas", .9), (a[2] + .14 * d[2] - .22, "chas", 1.), (a[2] + .36 * d[2] - .1, "boing", .5), (R.sub_t(2, "podarín") - .05, "pop", .9), (R.sub_t(3, "punta"), "brillo", .5),
          (t_chas(R) - .10, "chas", 1.3), (t_chas(R) + .75, "golpe", .6), (R.sub_t(6, "despiertan"), "brillo", .8), (R.sub_t(7, "dos"), "pop", .9), (R.sub_t(7, "levantarse") + .55, "redoble", .9), (R.sub_t(9, "dos", 1), "pop", .9), (R.sub_t(10, "finiquito") + .5, "redoble", .9), (R.sub_t(6, "despiertan"), "boing", .5), (R.sub_t(8, "larga"), "boing", .5), (t_corte9(R) - .1, "chas", 1.2),
          (R.sub_t(9, "salen"), "brillo", .8), (a[10], "brillo", .6), (R.sub_t(10, "despidiendo"), "boing", .5), (R.sub_t(11, "guarda"), "pop", .9), (R.sub_t(11, "sígueme"), "pop", .9)]
    q += [(a[7] + .5 + k * .18, "tic", .35) for k in range(int((R.sub_t(7, "media") - a[7]) / .2))]; return q
R = None
