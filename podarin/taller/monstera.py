"""La monstera en 3D: joven (hojas lisas), adulta (con agujeros) y trepadora. Mismo uso que modelo.py:
python monstera.py <carpeta_salida> [escala_px] [muestras] [pieza1,pieza2,...]"""
import math, random, os, sys, json
import numpy as np
import modelo as O          # primero: carga Blender
from mathutils import Vector
from modelo import bpy, lin, mat, orient, sphere, lathe

def mat_hoja():
    """material con color por vértice y recorte suave: se ve solo donde D > 0"""
    m = mat(rough=.42, coat=.28, attr="Col", sss=.10); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "D"; g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = 0
    nt.links.new(a.outputs["Fac"], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); return m
def hoja(L, W, M, m, rota=False, curl=.55, fold=.10, base="2F8A3C", tip="63BE52", nerv="A4DC7C", nx=150, ny=190, sem=0):
    """hoja de monstera: crece en +Y desde el peciolo y mira a +Z. rota = con cortes y agujeros"""
    r = random.Random(sem); ys = np.linspace(-.27, 1.0, ny); xs = np.linspace(-.5 * W / L - .01, .5 * W / L + .01, nx); X, Y = np.meshgrid(xs, ys); A = np.abs(X); hw = .5 * W / L
    t = np.clip((Y + .26) / 1.26, 1e-6, 1); w = hw * np.sin(np.pi * t ** .60) ** .64 * np.sqrt(1 - np.clip(1 - t / .16, 0, 1) ** 2); w = np.where(t >= 1, 0, w); D = w - A
    D = np.minimum(D, np.where(Y < 0, (A + .50 * Y) * .9, 9))
    lad = np.where(X < 0, -1, 1); vn = np.array([-.16, .0, .17, .34, .50, .65, .80]); pend = lambda a: .22 * a + .42 * a * a
    fase = Y - pend(A); dv = np.min(np.abs(fase[..., None] - vn), -1)
    if rota:
        ce = (vn[:-1] + vn[1:]) / 2
        for s in (-1, 1):
            for j, c in enumerate(ce):
                if j == 0: continue
                c = c + r.uniform(-.008, .008); x0 = w * (.46 + .05 * (j % 2) + r.uniform(-.03, .03)); q = np.clip((A - x0) / np.maximum(w - x0, 1e-3), 0, 1); h = .020 * np.sqrt(q) * (1 + .5 * q) + .050 * np.clip((q - .55) / .45, 0, 1) ** 3; d = np.where((lad == s) & (A > x0 * .98), np.abs(fase - c) - h, 9); D = np.minimum(D, d)
                if j < 5: cx = .235 * hw * (1 if j < 4 else .8); e = np.sqrt(((A - cx) / (.125 * hw)) ** 2 + ((fase - c) / .030) ** 2) - 1; D = np.minimum(D, np.where(lad == s, e * .030, 9))
    b, ti, ve = (np.array(lin(c)[:3]) for c in (base, tip, nerv)); u = np.clip(Y, 0, 1); col = b + (ti - b) * ((.25 + .55 * u) * (.55 + .45 * A / hw))[..., None]
    k = np.clip(1 - A / (.020 * (1.25 - u)), 0, 1); k = np.maximum(k, .75 * np.clip(1 - dv / .0085, 0, 1) * np.clip(1 - A / np.maximum(w, 1e-3), .15, 1)); col = col + (ve - col) * np.minimum(1, k)[..., None]
    col *= (1 - .18 * np.clip(1 - D / .02, 0, 1))[..., None]
    an = curl * Y; yy = np.sin(an) / curl; zz = -(1 - np.cos(an)) / curl * np.sign(np.maximum(Y, -1)) + fold * A ** 1.15 - .9 * np.maximum(0, A - .30) ** 2 - .010 * np.exp(-(dv / .03) ** 2) - .014 * np.clip(1 - A / .03, 0, 1)
    V = np.stack([X * L, yy * L, zz * L], -1).reshape(-1, 3); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); dd = D.ravel(); F = np.stack([i, i + 1, i + nx + 1, i + nx], 1); F = F[np.max(dd[F], 1) > -.01]
    o = O.mesh(V, F, m, col.reshape(-1, 3)); at = o.data.attributes.new("D", "FLOAT", "POINT"); at.data.foreach_set("value", dd.astype(np.float32)); o.matrix_world = M; return o
def tubo(pts, r0, r1, m):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = 14
    for i, (q, p) in enumerate(zip(sp.points, pts)): q.co = (*p, 1); q.radius = r0 + (r1 - r0) * i / (len(pts) - 1)
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
def maceta(color="8A63C9"):
    m = mat(color, rough=.22, coat=.9, mottled=.05); pr = [(0, -1.25), (.60, -1.25), (.70, -1.22)] + [(.72 + .22 * t ** .8, -1.2 + .95 * t) for t in np.linspace(0, 1, 10)] + [(1.02, -.24), (1.05, -.18), (1.05, -.02), (1.01, .04), (.94, .04), (.90, -.02), (.88, -.2)]
    lathe(pr, m); sphere((0, 0, -.12), .92, mat("4A2E1E", rough=.95, bump=.9, bscale=14), (1, 1, .16))
def tallo(): return mat("7CC05A", rough=.42, sss=.15, coat=.2)
def planta(hs, rota, tinte={}):
    """hs: (x, y, z del peciolo, L, caída lateral, inclinación)"""
    st = tallo(); m = mat_hoja()
    for j, (x, y, z, L, dx, dz) in enumerate(hs):
        p = Vector((x, y, z)); b = Vector((.10 * x, .05 - .03 * j, -.1)); tubo([b, b.lerp(p, .45) + Vector((-.10 * x, 0, .28 * z)), p + Vector((-.06 * x, .05, .12)), p], .055, .036, st)
        hoja(L, L * 1.06, orient(p, (dx, -.30, dz), (dx * .25, -1, .42)), m, rota, sem=j, **tinte)
JOVEN = [(-.62, .25, 1.95, .98, -.55, -.35), (.60, .22, 2.05, 1.0, .55, -.30), (.0, .30, 2.45, .95, .05, .55), (-.95, .0, 1.05, .92, -.80, -.55), (.98, .0, 1.12, .92, .80, -.5), (.02, -.15, 1.55, .98, .04, -.9)]
ADULTA = [(.05, .45, 2.95, 1.65, .10, .75), (-.80, .30, 2.55, 1.6, -.80, .30), (.85, .28, 2.60, 1.6, .80, .26), (-1.0, .0, 1.35, 1.5, -.85, -.35), (1.05, .0, 1.40, 1.5, .85, -.32), (.02, -.25, 2.05, 1.6, .03, -.9)]
def joven(): maceta(); planta(JOVEN, False, dict(base="46A047", tip="86D466"))
def adulta(): maceta(); planta(ADULTA, True)
def trepa():
    maceta(); st = tallo(); m = mat_hoja(); tubo([(0, .25, -.1), (0, .25, 2), (0, .25, 4.75)], .17, .16, mat("7A5230", rough=.95, bump=1., bscale=22, mottled=.25)); tubo([(.05, .0, -.1), (.20, -.0, .9), (-.12, .0, 2.0), (.16, .0, 3.1), (.0, .02, 4.3)], .085, .06, st)
    for j, (s, z, L) in enumerate([(-1, .55, 1.45), (1, 1.05, 1.55), (-1, 1.75, 1.65), (1, 2.35, 1.70), (-1, 3.05, 1.75), (1, 3.60, 1.75), (0, 4.25, 1.55)]):
        p = Vector((.62 * s, -.10 - .03 * (6 - j), z + .55 + (.15 if not s else 0))); b = Vector((.05 * s, .0, z)); tubo([b, b.lerp(p, .5) + Vector((0, 0, .12)), p], .05, .036, st)
        hoja(L, L * 1.06, orient(p, (.95 * s + .02, -.32, -.22 if s else .9), (.2 * s, -1, .40)), m, True, sem=j)
def sola(rota): hoja(2.0, 2.12, orient((0, 0, 0), (0, -.12, 1), (0, -1, .10)), mat_hoja(), rota, curl=.35, sem=3, **({} if rota else dict(base="46A047", tip="86D466"))); tubo([(0, .25, -.9), (0, .12, -.45), (0, .03, 0)], .06, .045, tallo())
def parpado_m(): sphere((0, 0, 0), .54, mat("8A63C9", rough=.35, coat=.5), (.95, .62, 1.06), 64)
def caja(x, y, z, a, b, c, m, bis=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (a, b, c); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); md = o.modifiers.new("b", "BEVEL"); md.width = bis; md.segments = 4; return o
def ventana():
    bl = mat("F7EFDF", rough=.45, coat=.3); cr = mat("BFE6FF", rough=.1, coat=1, emit=.55)
    caja(0, .05, 1.5, 2.3, .04, 2.7, cr, .005)
    for x in (-1.2, 0, 1.2): caja(x, 0, 1.5, .20 if x else .11, .24 if x else .15, 3.0 if x else 2.7, bl)
    for z in (.10, 1.5, 2.90): caja(0, 0, z, 2.56 if z != 1.5 else 2.3, .20 if z != 1.5 else .13, .19 if z != 1.5 else .10, bl)
    caja(0, -.16, -.05, 2.95, .52, .14, bl)
PIEZAS = {"mons_joven": joven, "mons_adulta": adulta, "mons_trepa": trepa, "hoja_lisa": lambda: sola(False), "hoja_rota": lambda: sola(True), "parpado_m": parpado_m, "ventana": ventana}
CAJAS = {"mons_joven": (-2.1, 2.1, -1.5, 3.7), "mons_adulta": (-2.8, 2.8, -1.5, 4.8), "mons_trepa": (-2.8, 2.8, -1.5, 6.9), "hoja_lisa": (-1.2, 1.2, -1.1, 2.2), "hoja_rota": (-1.2, 1.2, -1.1, 2.2), "parpado_m": (-.7, .7, -.7, .7), "ventana": (-1.7, 1.7, -.4, 3.4)}
if __name__ == "__main__":
    mp = os.path.join(O.OUT, "piezas.json"); meta = json.load(open(mp)) if os.path.exists(mp) else {"_": {"S": O.S, "elev": O.ELEV}}
    for n, fn in PIEZAS.items():
        if O.ONLY and n not in O.ONLY: continue
        O.reset(); fn(); meta[n] = O.render(n, CAJAS[n]); print("PIEZA", n, meta[n], flush=True); json.dump(meta, open(mp, "w"), indent=1)
