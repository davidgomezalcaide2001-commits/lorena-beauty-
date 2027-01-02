"""Episodio 2 · Tu monstera no tiene agujeros (va dirigido a quien la tiene en casa)
Fuentes: Penn State Extension, "Monstera as a Houseplant" (hojas jóvenes enteras; los agujeros llegan al madurar) ·
NYBG Mertz Library y Homes & Gardens (las hojas ya abiertas no se agujerean) · Univ. Wisconsin Extension (con poca luz no salen) ·
RHS, "How to grow Swiss cheese plants" (si trepa, hojas más grandes y con más agujeros) ·
Muir 2013, American Naturalist 181(2):273 (hipótesis: la hoja abarca más y capta la luz suelta de la selva con más regularidad)."""
import math, random
import numpy as np, cv2
import podarin as Q, motor as M
from podarin import suave, sale, rebote, mezcla, T, E, G, P
from ep01_el_jefe import ojitos, brillo, hojas_volando, cartel, guardar
CUENTA = "@saviasecreta"; FONDO = "dia"
PISTA = "Monstera, agujeros, cachitos, alpinista, cuñado."
PX = 292.; IZQ = dict(x=770., y=1640., k=132.)      # la monstera a la izquierda, Podarín a la derecha
TU = dict(corte=True, cx=770, cy=1180, zoom=1.62)     # primer plano hablándole a quien mira

GUION = [
 dict(t="¿Tu monstera no tiene agujeros? ¡Pues esto va por ti!", hi=["monstera", "agujeros", "ti"], sub=dict(y=372, tam=112), pose=[
   (0, dict(corte=True, **IZQ, cx=540, cy=1010, zoom=1.04, mi_x=-1.9, mi_y=2.3, mi_a=52, mano_i="senala", mano_d="tij_c", cara=-.28, mira_x=-.8, mira_y=.5, ceja_i=.9, ceja_d=.3, sonrisa=.4, giro=4)),
   ("pues", dict(TU, mi_x=-1.5, mi_y=1.9, mi_a=-10, mano_i="senala", cara=0, ceja_i=.2, ceja_d=1, sonrisa=.9, giro=-4, parp=.12))]),
 dict(t="No está enferma, no la mires así: ¡está en la edad del pavo!", hi=["enferma", "edad", "pavo"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, cx=420, cy=1130, zoom=1.28, mi_x=-1.8, mi_y=1.4, mi_a=40, mano_i="abierta", cara=-.3, mira_x=-.9, mira_y=.2, ceja_i=.5, ceja_d=.5)),
   ("está", dict(limpia=False)),
   ("edad", dict(cx=300, cy=1270, zoom=1.72, mi_x=-1.8, mi_y=1.7, mi_a=25, cara=-.3, mira_x=-.9, mira_y=.1, ceja_i=-.3, ceja_d=.8, sonrisa=.8))]),
 dict(t="Soy Podarín. Me arreglo un poco… ¡y te lo cuento!", hi=["podarín", "arreglo", "cuento"], sub=dict(y=345, tam=112), pose=[
   (0, dict(corte=True, x=540, y=1490, k=143, cx=540, cy=960, zoom=1., mi_x=-1.9, mi_y=2.2, mi_a=12, mano_i="abierta", mano_d="tij_c", md_x=1.8, md_y=1.4, md_a=-30, ceja_i=.8, ceja_d=.8, sonrisa=1, giro=3)),
   ("arreglo", dict(md_x=1.35, md_y=3.5, md_a=35, mano_d="tij_a", ceja_i=.3, ceja_d=.3, mira_x=.5, mira_y=.9, giro=-3, sonrisa=.9)),
   ("poco", dict(limpia=False, mano_d="tij_c", pelo="redondo", giro=3)),
   ("cuento", dict(md_x=2.0, md_y=.9, md_a=-60, mi_x=-2.0, mi_y=2.3, mi_a=18, mano_i="abierta", salta=True, risa=.5, ceja_i=1, ceja_d=1, sonrisa=1))]),
 dict(t="Tu monstera, de joven, saca las hojas lisas, sin un solo agujero.", hi=["joven", "lisas", "agujero"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, **IZQ, cx=540, cy=980, zoom=1., mi_x=-2.0, mi_y=2.9, mi_a=46, mano_i="senala", cara=-.3, mira_x=-.9, mira_y=.6, ceja_i=.6, ceja_d=.6, giro=3)),
   ("lisas", dict(cx=430, cy=1030, zoom=1.24, mi_x=-2.0, mi_y=2.3, mi_a=40, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.5, ceja_i=.9, ceja_d=.9))]),
 dict(t="Y la hoja que nace lisa, lisa se queda. ¡Como la calva de mi cuñado!", pausa=.6, hi=["lisa", "calva", "cuñado"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, cx=540, cy=1000, zoom=1.04, mi_x=-2.0, mi_y=2.0, mi_a=60, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.5, ceja_i=.4, ceja_d=.4)),
   ("como", dict(cx=440, cy=1030, zoom=1.2, mi_x=-1.9, mi_y=2.1, mi_a=62, mano_i="senala", cara=-.2, mira_x=-.9, mira_y=.4, risa=.6, sonrisa=1, ceja_i=.9, ceja_d=.9, giro=-4, salta=True))]),
 dict(t="Los agujeros le salen al hacerse mayor, y solo en las hojas nuevas.", hi=["agujeros", "mayor", "hojas", "nuevas"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, cx=540, cy=970, zoom=1., mi_x=-1.9, mi_y=2.0, mi_a=45, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.6, ceja_i=.5, ceja_d=.5)),
   ("mayor", dict(mi_x=-2.0, mi_y=3.1, mi_a=35, mano_i="senala", cara=-.25, mira_x=-.9, mira_y=.9, ceja_i=1, ceja_d=1, sonrisa=1, salta=True, cx=500, cy=950, zoom=1.08))]),
 dict(t="¿Y para qué los quiere? En su selva, el sol llega abajo a cachitos.", hi=["selva", "sol", "cachitos"], sub=dict(y=372, tam=108), pose=[
   (0, dict(corte=True, cx=770, cy=1180, zoom=1.5, mi_x=-1.5, mi_y=1.7, mi_a=-20, mano_i="abierta", cara=.05, ceja_i=1, ceja_d=-.2, mira_x=.4, mira_y=.8, sonrisa=.2, giro=5)),
   ("en", dict(corte=True, cx=540, cy=960, zoom=1., mi_x=-1.9, mi_y=3.0, mi_a=20, mano_i="senala", cara=-.1, mira_x=-.4, mira_y=1, ceja_i=.8, ceja_d=.8))]),
 dict(t="Se cree que, con agujeros, la hoja abarca más y se le escapan menos. ¡Es una red de pescar sol!", hi=["abarca", "escapan", "red", "sol"], sub=dict(y=372, tam=104), pose=[
   (0, dict(corte=True, cx=500, cy=990, zoom=1.08, mi_x=-1.9, mi_y=2.1, mi_a=50, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.6, ceja_i=.5, ceja_d=.5)),
   ("es", dict(mi_x=-1.9, mi_y=2.5, mi_a=15, md_x=1.9, md_y=2.5, md_a=-15, mano_i="abierta", mano_d="abierta", salta=True, risa=.4, sonrisa=1, ceja_i=1, ceja_d=1, cara=-.1))]),
 dict(t="¿Quieres agujeros? Ponla cerca de la ventana, ¡que la tienes en el rincón de pensar!", hi=["agujeros", "cerca", "ventana", "rincón", "pensar"], sub=dict(y=372, tam=104), pose=[
   (0, dict(TU, mi_x=-1.5, mi_y=1.8, mi_a=-8, mano_i="senala", mano_d="tij_c", cara=0, ceja_i=.3, ceja_d=1, sonrisa=.8, giro=-4)),
   ("ponla", dict(corte=True, cx=540, cy=980, zoom=1., mi_x=-2.0, mi_y=2.4, mi_a=60, mano_i="pulgar", cara=-.22, mira_x=-.7, mira_y=.5, ceja_i=.7, ceja_d=.7, sonrisa=1)),
   ("que", dict(corte=True, cx=470, cy=1040, zoom=1.16, mi_x=-1.9, mi_y=1.5, mi_a=60, mano_i="abierta", cara=.05, parp=.42, ceja_i=-.3, ceja_d=.9, sonrisa=-.2, giro=-5, ang_i=-8))]),
 dict(t="Y dale un palo para trepar: si se cree alpinista, ¡saca hojas más grandes y con más agujeros!", hi=["palo", "trepar", "alpinista", "grandes", "agujeros"], sub=dict(y=345, tam=98), pose=[
   (0, dict(corte=True, cx=540, cy=980, zoom=1., mi_x=-2.0, mi_y=2.2, mi_a=50, mano_i="abierta", cara=-.28, mira_x=-.9, mira_y=.4, ceja_i=.5, ceja_d=.5)),
   ("trepar", dict(mi_x=-1.9, mi_y=3.3, mi_a=25, mano_i="senala", cara=-.25, mira_x=-.8, mira_y=1, ceja_i=1, ceja_d=1, sonrisa=.9)),
   ("saca", dict(mi_x=-2.0, mi_y=2.5, mi_a=20, md_x=2.0, md_y=2.5, md_a=-20, mano_i="abierta", mano_d="abierta", salta=True, cara=-.15, mira_x=-.7, mira_y=.8, ceja_i=1, ceja_d=1, sonrisa=1))]),
 dict(t="Pero no se los hagas tú con la tijera, ¡que te veo venir!", pausa=.5, hi=["tú", "tijera", "veo"], sub=dict(y=372, tam=110), pose=[
   (0, dict(corte=True, cx=500, cy=1010, zoom=1.08, mi_x=-2.0, mi_y=2.0, mi_a=5, mano_i="abierta", mano_d="tij_c", cara=-.28, mira_x=-.9, mira_y=.5, ceja_i=-.4, ceja_d=-.4, ang_i=-14, ang_d=-14, sonrisa=-.2)),
   ("que", dict(TU, mi_x=-1.15, mi_y=1.95, mi_a=6, mano_i="senala", cara=0, parp=.5, ceja_i=-.5, ceja_d=.4, ang_i=-16, ang_d=-10, sonrisa=.3, giro=-5, zoom=1.72))]),
 dict(t="Guarda este vídeo y sígueme para más cosas que no sabías.", hi=["guarda", "sígueme"], sub=dict(y=345, tam=108), pose=[
   (0, dict(corte=True, x=540, y=1480, k=143, cx=540, cy=960, zoom=1., mi_x=-1.9, mi_y=2.2, mi_a=12, mano_i="pulgar", mano_d="tij_c", md_x=1.9, md_y=1.2, md_a=-35, salta=True, ceja_i=.9, ceja_d=.9, sonrisa=1, risa=.3)),
   (.42, dict(mi_x=-1.75, mi_y=1.7, mi_a=-10, mano_i="senala", cara=0, ceja_i=.9, ceja_d=.3, sonrisa=1)),
   (.97, dict(mi_x=-1.9, mi_y=2.2, mi_a=12, mano_i="pulgar", risa=.8, sonrisa=1, ceja_i=.8, ceja_d=.8, salta=True))]),
]

# ------------------------------------------------------------------ la monstera
MORADO = (92, 44, 70)
def cara(dst, L, t, h):
    """la cara va en la maceta. h: pavo | feliz | susto | triste"""
    B = L @ T(0, -.70); o = lambda *a: ojitos(dst, B @ T(0, .14), .30, .50, *a, pieza="parpado_m", tinte=None, raya=MORADO)
    if h == "pavo": o(.52, 0, .85 * math.sin(t * .9) if t % 5 < 3.4 else 0, .55 if t % 5 < 3.4 else 1.3); b = (.0, .35, -.7)
    elif h == "feliz": o(0, .45, .25 * math.sin(t * 1.7), .25); b = (.45, .6, 1.3)
    elif h == "susto": o(0, 0, -.7 + .12 * math.sin(t * 34), .3); b = (.7, .15, -1.1)
    else: o(.40, 0, .1 * math.sin(t), -.75); b = (.0, .45, -1.3)
    Q.dibuja_boca(dst, B @ T(0, -.25) @ E(.52), *b)
def monstera(dst, cam, t, tipo="joven", h="pavo", k=142., alto=1., nuevas=0., x=PX, sombra=True):
    y = 1632 - 1.24 * k; X, Y = cam.p(x, y); z = k * cam.z
    if sombra: Q.elipse_sombra(dst, X, Y + 1.24 * z, z * 1.05, z * .2, .45)
    L = Q.lienzo(X, Y, z); S = L @ Q.cizalla(.014 * math.sin(t * 1.6) + (.02 * math.sin(t * 38) if h == "susto" else 0)) @ E(mezcla(.8, 1, alto), alto)
    if nuevas > .02:
        for j, (a, px, py, e) in enumerate(((48, -.62, 2.50, .80), (-48, .62, 2.55, .80), (3, .02, 3.55, .90))):
            g = rebote(nuevas * 1.7 - j * .32)
            if g > .03: Q.pega(dst, "hoja_rota", S @ T(px * .6, py * .72) @ G(a + 2.5 * math.sin(t * 2 + j)) @ T(0, .95 * g) @ E(e * g * mezcla(.35, 1, suave(nuevas * 1.7 - j * .32)), e * g))
    Q.pega(dst, "mons_" + tipo, S); cara(dst, L, t, h); return S
def luz(dst, mapa): np.copyto(dst, np.clip(dst.astype(np.float32) * mapa, 0, 255).astype(np.uint8))
def rayos(t, fuerza=1., base=.36):
    """la penumbra de la selva con el sol colándose a trocitos"""
    m = np.zeros((240, 135), np.float32)
    for j, (x0, x1, w) in enumerate(((18, 2, 7), (44, 26, 5), (66, 52, 9), (88, 78, 4), (112, 104, 7), (130, 126, 4))):
        a = (.62 + .38 * math.sin(t * 1.3 + j * 2.1)) * fuerza; d = 3 * math.sin(t * .5 + j); q = np.zeros_like(m); cv2.fillPoly(q, [np.int32([(x0 + d, -5), (x0 + w * .7 + d, -5), (x1 + w * 1.6 + d, 245), (x1 - w * .5 + d, 245)])], a); m = np.maximum(m, q)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.2), (M.W, M.H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    return np.array([.92, 1.0, .80], np.float32) * base + m * np.array([.62, .92, 1.0], np.float32)
def copas(dst, t):
    for j, (x, y, a, k) in enumerate(((-30, 40, 205, 260), (210, -90, 176, 250), (900, -80, 170, 260), (1120, 60, 140, 270), (560, -190, 184, 240))):
        Q.pega(dst, "hoja_rota", Q.lienzo(x, y, k) @ G(a + 2 * math.sin(t * .9 + j)), tinte=(.32, .42, .30))
def cuarto(dst, cam, claro):
    """una habitación: con ventana y sol, o el rincón oscuro"""
    c = lambda *p: [cam.p(*q) for q in p]
    if claro: Q.poli(dst, c((-900, -900), (2000, -900), (2000, 1500), (-900, 1500)), (196, 226, 246)); Q.poli(dst, c((-900, 1500), (2000, 1500), (2000, 2900), (-900, 2900)), (96, 142, 190)); Q.poli(dst, c((-900, 1470), (2000, 1470), (2000, 1506), (-900, 1506)), (232, 242, 250))
    else:
        e = 300; Q.poli(dst, c((-900, -900), (e, -900), (e, 1440), (-900, 1900)), (122, 108, 116)); Q.poli(dst, c((e, -900), (2200, -900), (2200, 2000), (e, 1440)), (92, 80, 88)); Q.poli(dst, c((e, 1440), (2200, 2000), (2200, 3200), (-900, 3200), (-900, 1900)), (66, 74, 96))
        for a, b in (((-900, 1900), (e, 1440)), ((e, 1440), (2200, 2000))): Q.poli(dst, c(a, b), (140, 128, 136), 20 * cam.z, False)
def bandera(dst, L, t, k):
    if k <= .02: return
    Q.poli(dst, [P(L, 0, 0), P(L, 0, 1.15 * k)], (220, 232, 240), Q.esc(L) * .06, False); n = 10
    a = [P(L, .8 * k * i / n, 1.12 * k + .05 * math.sin(t * 7 - i * .7) * i / n) for i in range(n + 1)]; b = [P(L, .8 * k * i / n, .62 * k + .05 * math.sin(t * 7 - i * .7) * i / n) for i in range(n + 1)]
    Q.poli(dst, a + b[::-1], (52, 64, 236)); m = P(L, .36 * k, .87 * k); Q.poli(dst, [(m[0] + Q.esc(L) * .13 * k * math.cos(x), m[1] + Q.esc(L) * .13 * k * math.sin(x)) for x in np.linspace(0, 6.28, 20)], (255, 255, 255))
def destello(dst, x, y, r, a):
    if a <= .02: return
    Q.poli(dst, [(x + (r if i % 2 == 0 else r * .16) * math.cos(i * math.pi / 4 + .2), y + (r if i % 2 == 0 else r * .16) * math.sin(i * math.pi / 4 + .2)) for i in range(8)], (255, 255, 255))

# ------------------------------------------------------------------ escenas
R = None
def detras(dst, u):
    i, s, t, cam = u.i, u.s, u.t, u.cam; en = lambda p, k=0: R.sub_t(i, p, k)
    if i == 0: monstera(dst, cam, t, h="pavo", alto=mezcla(.6, 1, rebote((s + .15) / .4)))
    if i == 1: monstera(dst, cam, t, h="susto" if t < en("no", 1) else "pavo")
    if i == 3: monstera(dst, cam, t, h="pavo" if t > en("joven") else "feliz")
    if i == 4:
        k = rebote(s / .5); cal = t > en("como") - .05; X, Y = cam.p(PX, 1470); L = Q.lienzo(X, Y, 262 * cam.z * k) @ G(3 * math.sin(t * 2.2)); Q.pega(dst, "hoja_lisa", L)
        if cal:
            g = rebote((t - en("como") + .05) / .3); B = L @ T(0, .62); ojitos(dst, B @ T(0, .16), .30, .46 * g, .38, 0, .5 * math.sin(t * 1.5), .1, tinte=(1.35, 1.85, .74))
            for e in (-1, 1): Q.pega(dst, "bigote", B @ T(.02 * e, -.20) @ E(.52 * g * e, .52 * g), tinte=(.45, .42, .9))
            a = abs(math.sin((t - en("calva")) * 4)) if t > en("calva") else 0; destello(dst, *P(L, -.22, 1.45), 75 * cam.z * a, a)
    if i == 5: g = suave((t - en("mayor") + .1) / 1.5); monstera(dst, cam, t, h="pavo" if g < .2 else "feliz", nuevas=g, k=132)
    if i == 7 or (i == 6 and t > en("en") - .001): luz(dst, rayos(t, 1, .30)); copas(dst, t)
    if i == 6 and t > en("en") - .001: monstera(dst, cam, t, "adulta", "feliz", k=124)
    if i == 7:
        k = mezcla(.80, 1.06, rebote((t - en("abarca")) / .5)); X, Y = cam.p(PX + 6, 1480); L = Q.lienzo(X, Y, 262 * cam.z * k) @ G(2 * math.sin(t * 1.4)); Q.pega(dst, "hoja_rota", L)
    if i == 8 and t > en("ponla") - .001:
        claro = t < en("que") - .001; cuarto(dst, cam, claro)
        if claro:
            k = rebote((t - en("ponla") + .1) / .4); X, Y = cam.p(430, 1120); Q.pega(dst, "ventana", Q.lienzo(X, Y, 215 * cam.z * k)); monstera(dst, cam, t, h="feliz")
        else: monstera(dst, cam, t, h="triste")
    if i == 9:
        g = rebote((t - en("trepar") + .1) / .7)
        if t < en("trepar") - .1: monstera(dst, cam, t, h="pavo")
        else:
            q = 1 + .07 * rebote((t - en("grandes")) / .35) if t > en("grandes") else 1; S = monstera(dst, cam, t, "trepa", "feliz", k=124 * q, alto=mezcla(.45, 1, g)); bandera(dst, S @ T(.0, 5.55), t, rebote((t - en("alpinista") + .05) / .35))
    if i == 10 and t < en("que") - .001: monstera(dst, cam, t, h="susto")
def delante(dst, u):
    i, s, t, cam = u.i, u.s, u.t, u.cam; en = lambda p, k=0: R.sub_t(i, p, k)
    if i == 1 and t > en("edad"):
        for j in range(3):
            f = (t * .5 + j / 3) % 1; x, y = cam.p(PX + 125 + 95 * f, 1590 - 190 * f); M.pega_img(dst, M.palabra("uf…", 72, (255, 255, 255))[0], x, y, .5 + .6 * f, math.sin(math.pi * f), 8)
    if i == 2:
        c = t - en("poco") - .06
        if c > 0: x, y = cam.p(540, 800); hojas_volando(dst, x, y, c, 34)
        k = (t - en("podarín") + .05) / .35; M.pega_img(dst, cartel("PODARÍN"), 540, 1590, rebote(k) if k > 0 else 0, 1, -2 + 1.5 * math.sin(t * 3))
    if i == 3:
        k = (t - en("agujero") + .15) / .3
        if k > 0: M.pega_img(dst, M.etiqueta("0 agujeros", 64), *cam.p(300, 905), rebote(k) * cam.z * .9, 1, -4)
    if i == 5:
        k = (t - en("nuevas") + .1) / .3
        if k > 0: M.pega_img(dst, M.etiqueta("hoja nueva", 54), *cam.p(300, 690), rebote(k) * cam.z, 1, -3)
    if i in (6, 7) and (i == 7 or t > en("en") - .001):
        if i == 6: luz(dst, rayos(t, .55, .74))
        if i == 6 and t > en("cachitos") - .1:
            for j in range(7): f = (t * .55 + j / 7) % 1; x, y = cam.p(90 + 140 * j - 60 * f, 560 + 900 * f); brillo(dst, x, y, 20, math.sin(math.pi * f))
        if i == 7:
            for j in range(11):
                r = random.Random(j); f = (t * .62 + j * .37) % 1; x0 = PX + r.uniform(-215, 215); y0 = r.uniform(1060, 1330) - abs(x0 - PX) * .35; x = x0 + 70 * (1 - min(1, f / .7)); y = 430 + (y0 - 430) * min(1, f / .7); X, Y = cam.p(x, y)
                if f < .7: brillo(dst, X, Y, 22 * cam.z, min(1, f * 9))
                else: g = (f - .7) / .3; brillo(dst, X, Y, (22 + 46 * g) * cam.z, (1 - g) * .8)
            k = (t - en("red") + .05) / .3
            if k > 0: M.pega_img(dst, M.etiqueta("red de sol", 62), *cam.p(300, 1560), rebote(k) * cam.z, 1, -4)
    if i == 8 and t > en("ponla") - .001:
        if t < en("que") - .001:
            m = np.zeros((240, 135), np.float32); q = [cam.p(*v) for v in ((300, 800), (700, 800), (620, 1700), (60, 1700))]; cv2.fillPoly(m, [np.int32([(a / 8, b / 8) for a, b in q])], .30 * suave((t - en("ponla")) / .4)); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5), (M.W, M.H))[:, :, None]; luz(dst, 1 + m * np.array([.5, .9, 1.1], np.float32))
        else:
            luz(dst, np.array([.86, .74, .72], np.float32)); k = (t - en("rincón") + .05) / .3
            if k > 0: M.pega_img(dst, cartel("RINCÓN DE PENSAR"), *cam.p(352, 850), rebote(k) * cam.z * .56, 1, -3)
    if i == 10 and t < en("que") - .001:
        k = sale((t - en("tú") + .1) / .5); ab = math.sin(t * 9) > 0; x, y = cam.p(mezcla(-420, -20, k), 1290 + 14 * math.sin(t * 6)); Q.pega(dst, "mano_tij_a" if ab else "mano_tij_c", Q.lienzo(x, y, 185 * cam.z) @ G(-62))
    if i == 11:
        k = (t - en("guarda") + .05) / .35; M.pega_img(dst, guardar(), 850, 700 + 10 * math.sin(t * 5), rebote(k) if k > 0 else 0, 1, 6 * math.sin(t * 5))
        k = (t - en("sígueme") + .05) / .35; M.pega_img(dst, M.etiqueta("Sígueme  " + CUENTA, 52, logo=True), 500, 1580, (rebote(k) if k > 0 else 0) * (1 + .02 * math.sin(t * 6)))
def sonidos(R):
    a = [x[0] for x in R.ti]; e = R.sub_t; q = [(x - .34, "viento", .45) for x in a[1:]]
    return q + [(a[0], "pop", .8), (e(0, "pues"), "boing", .5), (e(1, "edad"), "boing", .6), (e(2, "podarín") - .05, "pop", .9), (e(2, "poco") - .12, "chas", 1.2), (e(3, "agujero") - .1, "pop", .9), (e(4, "como"), "pop", .8), (e(4, "calva"), "brillo", .8), (e(4, "cuñado") + .5, "redoble", .9),
        (e(5, "mayor"), "brillo", .9), (e(5, "nuevas"), "pop", .9), (e(6, "cachitos"), "brillo", .6), (e(7, "abarca"), "boing", .5), (e(7, "red"), "pop", .9), (e(8, "ponla"), "brillo", .7), (e(8, "que"), "golpe", 1.), (e(8, "rincón"), "pop", .8), (e(9, "trepar"), "boing", .6), (e(9, "alpinista"), "pop", .9), (e(9, "grandes"), "brillo", .7),
        (e(10, "tú"), "chas", .8), (e(10, "tijera") + .1, "chas", 1.), (e(10, "que"), "golpe", .9), (e(11, "guarda"), "pop", .9), (e(11, "sígueme"), "pop", .9)]
