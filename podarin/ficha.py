"""Lámina del personaje y portada del episodio. Uso: python ficha.py <carpeta>"""
import sys, os, numpy as np, cv2, podarin as Q, motor as M
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
import ep01_el_jefe as EP
def base(z=1., cy=960):
    d = np.zeros((1920, 1080, 3), np.uint8); c = M.Camara(dict(cx=540, cy=cy, zoom=z)); M.fondo(d, c, "dia"); return d, c
def txt(d, t, y, s, am=()):
    ps = t.split(); L = [M.palabra(p, s, (255, 214, 64) if p in am else (255, 255, 255)) for p in ps]; sp = s * .3; x = 540 - (sum(l for _, l in L) + sp * (len(L) - 1)) / 2
    for im, l in L: M.pega_img(d, im, x + l / 2, y); x += l + sp
# lámina: 6 caras
P = [("Te lo explico", dict(abre=.75, ancho=.6, sonrisa=.9, cara=.15, ceja_i=.8, ceja_d=.8, mi_x=-1.85, mi_y=2.1, mi_a=14, giro=-3), "redondo", "senala", "tij_c"),
     ("Sin podar", dict(sonrisa=.5, mira_y=.9, mira_x=.2, ceja_i=.7, ceja_d=.7, abre=.0), "melena", "abierta", "tij_c"),
     ("¡Chas!", dict(ang_i=-20, ang_d=-20, ceja_i=-.4, ceja_d=-.4, parp=.3, sonrisa=1, abre=.35, ancho=.9, md_x=1.95, md_y=2.0, md_a=-12, giro=4), "redondo", "puno", "tij_a"),
     ("¿Qué has hecho?", dict(ang_i=20, ang_d=20, ceja_i=.8, ceja_d=.8, sonrisa=-.6, abre=.3, ancho=.2, mi_x=-1.6, mi_y=1.9, mi_a=-15, md_x=1.6, md_y=1.9, md_a=15), "redondo", "abierta", "abierta"),
     ("Bien hecho", dict(risa=.9, sonrisa=1, abre=.5, ancho=.9, mi_x=-1.9, mi_y=2.0, mi_a=10, ceja_i=.8, ceja_d=.8, giro=-4), "redondo", "pulgar", "tij_c"),
     ("Día de cresta", dict(ceja_i=1, ceja_d=-.1, ang_d=-14, parp=.3, sonrisa=.8, cara=-.15, giro=3), "cresta", "pulgar", "tij_c")]
im = []
for n, e, p, a, b in P:
    d, _ = base(); Q.podarin(d, dict(x=540, y=1560, k=176, **e), p, a, b); txt(d, n, 1740, 96); im.append(cv2.resize(d[330:1860], (720, 1020), interpolation=cv2.INTER_AREA))
cv2.imwrite(out + "/podarin_personaje.jpg", np.vstack([np.hstack(im[:3]), np.hstack(im[3:])]), [1, 93])
# portada
d, c = base(1.0); txt(d, "Tu planta", 330, 150); txt(d, "tiene un JEFE", 500, 134, ("JEFE",))
L = Q.lienzo(300, 1440, 190); Q.elipse_sombra(d, 300, 1440 + 1.22 * 150, 150, 30, .45); EP.planta(d, c, 1.0, yemas=0.)
Q.podarin(d, dict(x=745, y=1640, k=146, cara=-.25, mira_x=-.8, mira_y=.6, ang_i=-16, ceja_i=-.1, ceja_d=1, parp=.12, mi_x=-1.95, mi_y=2.3, mi_a=35, abre=.3, ancho=.8, sonrisa=.9, giro=3), "redondo", "senala", "tij_c")
cv2.imwrite(out + "/portada_ep01.jpg", d, [1, 93])
