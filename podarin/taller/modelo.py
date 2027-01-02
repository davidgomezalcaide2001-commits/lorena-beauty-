"""Podarín en 3D. Renderiza sus piezas con Blender (Cycles) a PNG con transparencia.
Solo hace falta ejecutarlo si se cambia el diseño del personaje.
Uso:  python modelo.py <carpeta_salida> [escala_px] [muestras] [pieza1,pieza2,...]
"""
import bpy, sys, math, random, json, os, time
import numpy as np
from mathutils import Vector, Matrix, Euler

OUT = os.path.abspath(sys.argv[1]); S = float(sys.argv[2]) if len(sys.argv) > 2 else 300
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 48
ONLY = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
os.makedirs(OUT, exist_ok=True)
ELEV = math.radians(9)
CW, CH = 9.0, 9.0          # lienzo en unidades
CZ = 3.2                   # altura del centro del lienzo

# ------------------------------------------------ utilidades
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; c = s.cycles
    c.device = "CPU"; c.samples = SAMPLES; c.use_denoising = True; c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4
    c.caustics_reflective = c.caustics_refractive = False
    s.render.film_transparent = True; s.render.use_persistent_data = True
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    s.render.resolution_x = int(CW * S); s.render.resolution_y = int(CH * S)
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    nt = w.node_tree; bgn = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].color = (.20, .17, .12, 1); cr.color_ramp.elements[1].color = (.62, .78, 1, 1)
    e = cr.color_ramp.elements.new(.5); e.color = (.75, .78, .72, 1)
    nt.links.new(cr.outputs[0], bgn.inputs[0]); bgn.inputs[1].default_value = .55
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = max(CW, CH)
    d = 20; cam.location = (0, -d * math.cos(ELEV), CZ + d * math.sin(ELEV)); cam.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    area((-5, -6, 9), (0, 0, 2.5), 900, 3.5, (1, .93, .82))      # principal, cálida
    area((6, -5, 4), (0, 0, 2.5), 230, 5, (.78, .88, 1))          # relleno, fría
    area((4.5, 5, 7), (0, 0, 3), 800, 2.5, (1, .95, .75))        # contra
    area((-5, 5, 4), (0, 0, 2.5), 260, 2.5, (.75, 1, .8))

def area(loc, tgt, en, size, col):
    l = bpy.data.lights.new("a", "AREA"); l.energy = en; l.size = size; l.color = col
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)

def mat(col=None, rough=.5, sss=0, coat=0, metal=0, trans=0, bump=0, bscale=30, attr=None, mottled=0, emit=0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if col: b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .15
    b.inputs["Transmission Weight"].default_value = trans
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1, .5, .25); b.inputs["Subsurface Scale"].default_value = .15
    if emit and col: b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = emit
    if attr:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = attr; nt.links.new(a.outputs[0], b.inputs["Base Color"])
    if bump or mottled:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 5
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
            nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        if mottled and col:
            n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.2; n2.inputs["Detail"].default_value = 6
            nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
            cr = nt.nodes.new("ShaderNodeValToRGB"); c = lin(col)
            cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[1].position = .7
            cr.color_ramp.elements[0].color = tuple(x * (1 - mottled) for x in c[:3]) + (1,)
            cr.color_ramp.elements[1].color = tuple(min(1, x * (1 + mottled) + .01) for x in c[:3]) + (1,)
            nt.links.new(n2.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    return m

def mesh(v, f, m, cols=None, smooth=True, name="o"):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update()
    if cols is not None:
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        buf = np.ones((len(v), 4), np.float32); buf[:, :3] = cols; ca.data.foreach_set("color", buf.ravel())
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o

def lathe(prof, m, seg=128, sub=0):
    v, f = [], []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        for j in range(n - 1):
            a, b = i * n + j, ((i + 1) % seg) * n + j
            f.append((a, b, b + 1, a + 1))
    o = mesh(v, f, m)
    if sub: md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = sub
    return o

def sphere(loc, r, m, sc=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.scale = sc; bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    return o

def blob(chains, m, voxel=.022, it=10):
    """une cápsulas [(p0,p1,r0,r1),...] en un solo volumen suave"""
    obs = []
    for p0, p1, r0, r1 in chains:
        p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; n = max(1, int(L / (min(r0, r1) * .22)))
        for i in range(n + 1):
            t = i / n
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r0 + (r1 - r0) * t, location=p0.lerp(p1, t)); obs.append(bpy.context.object)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = voxel; md.use_smooth_shade = True
    md = o.modifiers.new("s", "SMOOTH"); md.factor = .5; md.iterations = it
    o.data.materials.clear(); o.data.materials.append(m)
    return o

def leaf(L, W, nu=40, nv=17, curl=.3, fold=.25, wave=0., base="5FB04A", tip="8FD860", vein="3C7F38", shape="ovate", veins=6, rnd=None):
    """hoja: crece en +Y, cara hacia +Z"""
    b, t, ve = (np.array(lin(c)[:3]) for c in (base, tip, vein)); v, c, f = [], [], []
    for i in range(nu + 1):
        u = i / nu
        if shape == "ovate": w = math.sin(math.pi * u ** .8) ** .85
        elif shape == "bigote": w = (math.sin(math.pi * min(1, u * .93 + .07) ** .62)) ** .9
        else: w = math.sin(math.pi * u ** .65) ** .7
        w = max(w, .0) * W / 2 + (.012 * W if u < .04 else 0)
        ang = curl * u; y = L * (math.sin(ang) / curl if curl else u); z0 = -L * ((1 - math.cos(ang)) / curl if curl else 0)
        for j in range(nv):
            s = 2 * j / (nv - 1) - 1
            x = s * w; z = z0 + abs(s) ** 1.3 * w * fold + wave * math.sin(u * 14 + s * 2) * abs(s) ** 2 * W * .08
            d = abs(s) * w / (W / 2 + 1e-9)
            col = b + (t - b) * (.25 + .75 * u) * (.6 + .4 * abs(s))
            k = max(0, 1 - (d / .07)) * (1 - u * .6)
            ph = (u * veins - abs(s) * .75) % 1.0; k = max(k, .55 * max(0, 1 - min(ph, 1 - ph) / .09) * (1 - abs(s) ** 3)) if veins else k
            col = col + (ve - col) * min(1, k); z -= .012 * W * k * 1.5
            v.append((x, y, z)); c.append(col)
    for i in range(nu):
        for j in range(nv - 1):
            a = i * nv + j; f.append((a, a + 1, a + nv + 1, a + nv))
    return np.array(v), f, np.array(c)

LEAFM = {}
def leafmat(key="a", rough=.38, coat=.25):
    return mat(rough=rough, coat=coat, attr="Col", sss=.12)

def big_leaf(L, W, M, m, thick=.03, **k):
    v, f, c = leaf(L, W, **k); o = mesh(v, f, m, c); o.matrix_world = M
    md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = thick; md.offset = 0
    md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = 1
    return o

def orient(pos, fwd, nrm):
    """matriz con +Y=fwd y +Z≈nrm"""
    y = Vector(fwd).normalized(); z = Vector(nrm); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    return Matrix(((x.x, y.x, z.x, pos[0]), (x.y, y.y, z.y, pos[1]), (x.z, y.z, z.z, pos[2]), (0, 0, 0, 1)))

# ------------------------------------------------ piezas del personaje
POT_H = 2.75
def pot_r(z):  # radio del cuerpo de la maceta (barrigona)
    u = z / 2.3; return .98 + .50 * math.sin(min(1, u) * math.pi * .62) ** 1.1
def pot():
    m = mat("C9612F", rough=.55, sss=.05, coat=.08, bump=.16, bscale=45, mottled=.12)
    pr = [(0, .0), (.80, .0), (.90, .015), (.965, .06)]
    pr += [(pot_r(z), z) for z in np.linspace(.12, 2.22, 30)]
    R = pot_r(2.22)
    pr += [(R + .02, 2.27), (R + .10, 2.30), (R + .165, 2.36), (R + .185, 2.45), (R + .185, 2.60), (R + .165, 2.69), (R + .10, 2.745), (R + .02, 2.75), (R - .06, 2.72), (R - .09, 2.62), (R - .10, 2.3)]
    lathe(pr, m)
    so = mat("4A2E1E", rough=.95, bump=.9, bscale=14); sphere((0, 0, 2.5), R - .1, so, (1, 1, .22))

def hair(kind):
    rnd = random.Random(7); core = mat("1E4A22", rough=.9); m = mat(rough=.42, coat=.2, attr="Col", sss=.1)
    V, F, C = [], [], []; cen = Vector((0, 0, 3.55)); nb = 0
    greens = ["3F8F3A", "4FA544", "62B84C", "78C957", "8FD765", "37803A"]
    def rad(d):
        bump = .06 * math.sin(5 * d.x + 1) * math.sin(5 * d.y + 2) * math.sin(5 * d.z) + .05 * math.sin(9 * d.x + 2 * d.z) * math.cos(8 * d.z + d.y)
        if kind == "melena":
            r = 1.72 + .20 * math.sin(4.3 * math.atan2(d.z, d.x) + .6) + .12 * math.sin(7 * math.atan2(d.z, d.x)) + 2 * bump
            if d.z < -.1: r *= 1 - .18 * (-d.z)
            return r * Vector((1.10 * d.x, .9 * d.y, 1.0 * d.z)).length
        if kind == "cresta":
            a = math.atan2(d.x, max(d.z, 1e-3)) if d.z > 0 else 9
            return 1.28 + 1.25 * math.exp(-(a / .30) ** 2) + bump * .7
        return 1.50 * (1 + bump * .8)   # redondo
    N = 3000
    for layer, (n, k, dark) in enumerate([(1200, .86, .55), (N, 1.0, 1.0)]):
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; a = i * 2.399963; r0 = math.sqrt(1 - z * z); d = Vector((r0 * math.cos(a), r0 * math.sin(a), z))
            if d.y > .55 or d.z < -.80: continue
            p = cen + d * rad(d) * k
            if p.z < 2.62 and math.hypot(p.x, p.y) < 1.5: p.z = max(p.z, 2.60 + rnd.random() * .15)
            L = rnd.uniform(.26, .40); W = L * rnd.uniform(.52, .66)
            tang = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.7, .8))); tang = (tang - d * tang.dot(d)).normalized()
            fwd = (tang * 1.0 + d * rnd.uniform(.35, 1.0)).normalized()
            g = rnd.choice(greens); g2 = rnd.choice(greens[2:5])
            v, f, c = leaf(L, W, nu=6, nv=5, curl=rnd.uniform(.3, .9), fold=.3, base=g, tip=g2, vein="2E6B2E", veins=0)
            Mx = orient(p - fwd * L * .35, fwd, d + Vector((rnd.gauss(0, .25), rnd.gauss(0, .25), rnd.gauss(0, .25))))
            R = np.array(Mx); v = v @ R[:3, :3].T + R[:3, 3]
            V.append(v); C.append(c * dark * rnd.uniform(.85, 1.12)); F += [tuple(x + nb for x in q) for q in f]; nb += len(v)
    if kind == "melena":  # ramitas rebeldes
        for a, L in [(25, .95), (60, .8), (118, .9), (150, 1.0), (172, .7), (5, .75), (88, .55)]:
            a = math.radians(a); d = Vector((math.cos(a), -.25, math.sin(a))).normalized(); b = cen + d * 1.55
            for k in range(7):
                t = k / 6; q = b + d * L * t + Vector((0, 0, -.10 * t * t))
                for sg in (-1, 1):
                    side = Vector((-d.z, 0, d.x)) * sg; fw = (d * .7 + side).normalized() if k < 6 else d
                    v, f, c = leaf(.34 * (1 - .35 * t), .19 * (1 - .3 * t), nu=6, nv=5, curl=.5, fold=.25, base="62B84C", tip="A6E673", vein="2E6B2E", veins=0)
                    Mx = orient(q, fw, (0, -1, .5)); R = np.array(Mx); v = v @ R[:3, :3].T + R[:3, 3]
                    V.append(v); C.append(c); F += [tuple(x + nb for x in e) for e in f]; nb += len(v)
    o = mesh(np.concatenate(V), F, m, np.concatenate(C))
    sphere((0, 0, 3.78), 1.05 if kind == "cresta" else 1.15, core, (1, .9, .95))

def sprout():   # el brote del logo: dos hojas y gota dorada. Base en (0,0,0)
    st = mat("8ED66B", rough=.4, sss=.15, coat=.2); m = leafmat()
    blob([((0, 0, -.35), (0, 0, .5), .055, .05)], st, .015, 4)
    for s, b, t in ((-1, "5DB653", "7CCB6B"), (1, "7ECD62", "A2E27C")):
        big_leaf(.95, .56, orient((0, -.02, .42), (s * .88, -.05, .48), (-s * .35, -1, .45)), m, curl=.35, fold=.18, base=b, tip=t, vein="3C8B40", veins=5)
    gold = mat("FFB92E", rough=.12, coat=1, sss=.25, emit=.18)
    v = []; prof = []
    for i in range(41):
        u = i / 40; th = math.pi * u; r = .235 * math.sin(th) * (math.sin(th / 2)) ** 1.1 * 1.25; z = -.30 * math.cos(th)
        prof.append((max(r, 0), -z))
    o = lathe(prof, gold, 64); o.location = (0, -.12, 1.0)

def eye():      # globo ocular, centro en (0,0,0), radio .5
    sphere((0, 0, 0), .5, mat("FFFDF6", rough=.12, coat=1, sss=.1), (.94, .55, 1.06), 64)
def lid():
    sphere((0, 0, 0), .54, mat("BE5729", rough=.55, sss=.05, bump=.12, bscale=45), (.95, .62, 1.06), 64)
def iris():
    n = 96; V, F, C = [(0, -.02, 0)], [], [(0, 0, 0)]; rings = 24
    for k in range(1, rings + 1):
        r = k / rings
        for i in range(n):
            a = 2 * math.pi * i / n; V.append((.27 * r * math.cos(a), -.02 + .05 * r * r, .27 * r * math.sin(a)))
            if r < .50: c = np.array(lin("120B08")[:3])
            else:
                u = (r - .5) / .5; c = np.array(lin("8A4E16")[:3]) * (1 - u) + np.array(lin("C98324")[:3]) * u
                c = c * (1 + .25 * math.sin(i * 11 * 2 * math.pi / n * 3) * .6) * (1.25 - .25 * math.sin(a)) ; c = c * (.35 if r > .90 else 1)
            C.append(np.clip(c, 0, 1))
    for i in range(n): F.append((0, 1 + i, 1 + (i + 1) % n))
    for k in range(rings - 1):
        for i in range(n): a = 1 + k * n + i; b = 1 + k * n + (i + 1) % n; F.append((a, a + n, b + n, b))
    mesh(V, F, mat(rough=.25, coat=.6, attr="Col"), C)

def nose():
    sphere((0, 0, 0), .2, mat("D9532B", rough=.3, sss=.15, coat=.6), (1.12, .8, .95))

# ------------------------------------------------ la planta del "jefe", corona y decorado
NODOS = [.75, 1.45, 2.15, 2.85, 3.5]
ALB = dict(base="3F9A3A", tip="7FCB55", vein="2C7331", veins=5)
def maceta_peq(color="2F8F93"):
    m = mat(color, rough=.18, coat=1, mottled=.06); k = .62
    pr = [(0, -1.25), (.52, -1.25), (.60, -1.22)] + [(.62 + .26 * t, -1.2 + .95 * t) for t in np.linspace(0, 1, 10)] + [(.96, -.24), (.99, -.18), (.99, -.02), (.95, .04), (.88, .04), (.84, -.02), (.82, -.2)]
    lathe(pr, m); sphere((0, 0, -.12), .85, mat("4A2E1E", rough=.95, bump=.9, bscale=14), (1, 1, .16))
def planta():
    maceta_peq(); st = mat("6DB54C", rough=.45, sss=.15, coat=.1); m = leafmat()
    blob([((0, 0, -.1), (.02, 0, 1.5), .075, .065), ((.02, 0, 1.5), (-.02, 0, 2.8), .065, .058), ((-.02, 0, 2.8), (0, 0, 3.98), .058, .05)], st, .016, 4)
    for i, z in enumerate(NODOS):
        L = .78 - i * .05
        for s in (-1, 1):
            yy = -.28 if i % 2 else .12
            big_leaf(L, L * .62, orient((.03 * s, -.02, z), (s, yy, .18), (-s * .15, -.55, 1)), m, curl=.75, fold=.10, thick=.02, **ALB)
def punta():
    st = mat("6DB54C", rough=.45, sss=.15, coat=.1); m = leafmat()
    blob([((0, 0, -.12), (0, 0, .35), .052, .06)], st, .016, 4)
    for a, L, e in ((200, .72, .25), (-20, .72, .25), (150, .6, .75), (30, .6, .75), (90, .55, 1.1)):
        a = math.radians(a); big_leaf(L, L * .6, orient((0, .06, .32), (math.cos(a), .25, e), (-math.cos(a) * .6, -1, .5)), m, curl=.45, fold=.12, thick=.02, **ALB)
    sphere((0, -.12, .52), .34, mat("9ADB6A", rough=.35, sss=.25, coat=.4), (1, .9, 1.02), 64)
def yema():
    sphere((0, -.05, .15), .17, mat("A9E277", rough=.35, sss=.25, coat=.4), (.95, .9, 1.05)); m = leafmat()
    for s in (-1, 1): big_leaf(.26, .15, orient((.05 * s, .02, .05), (s * .8, 0, .6), (-s * .5, -1, .5)), m, curl=.4, fold=.1, thick=.02, **ALB)
def rama():
    st = mat("79C155", rough=.45, sss=.15, coat=.1); m = leafmat()
    P = [Vector((0, 0, 0)), Vector((.42, -.05, .28)), Vector((.68, -.08, .72)), Vector((.76, -.08, 1.1))]
    blob([(P[i], P[i + 1], .05 - i * .006, .045 - i * .006) for i in range(3)], st, .014, 4)
    for p, L, ds in ((P[1], .70, ((1, -.3, .0), (-.35, -.3, .9))), (P[2], .64, ((1, -.2, .35), (-.9, -.2, .35))), (P[3], .52, ((.9, -.1, .8), (-.8, -.1, .8), (.05, -.2, 1)))):
        for d in ds: big_leaf(L, L * .64, orient(p, d, (-d[0] * .3, -.8, .8)), m, curl=.6, fold=.1, thick=.02, **ALB)
def corona():
    g = mat("FFC233", rough=.16, metal=.55, coat=1, emit=.08); n = 5; V, F = [], []; seg = 160
    for i in range(seg):
        a = 2 * math.pi * i / seg; k = abs(((i * n / seg) % 1) - .5) * 2; z = .12 + .26 * k ** 1.1; r = .30 + .05 * (z / .38)
        V += [(r * math.cos(a), r * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), z)]
    for i in range(seg): a, b = 2 * i, 2 * ((i + 1) % seg); F.append((a, b, b + 1, a + 1))
    o = mesh(V, F, g); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = .05; md.offset = 0; md = o.modifiers.new("b", "BEVEL"); md.width = .012; md.segments = 3
    bpy.ops.mesh.primitive_torus_add(major_radius=.30, minor_radius=.04, location=(0, 0, .02), major_segments=64, minor_segments=16); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(g)
    for i in range(n):
        a = 2 * math.pi * (i) / n; sphere((.36 * math.cos(a), .36 * math.sin(a), .42), .052, mat(["E8402F", "3E9BE0"][i % 2], rough=.1, coat=1, emit=.1))

def moustache(): # media: hoja derecha, nace en (0,0,0) y va hacia +X
    big_leaf(1.12, .56, orient((0, 0, 0), (1, .28, -.16), (.1, -1, .25)), leafmat(), thick=.07, curl=-.55, fold=.16, shape="bigote", base="4FA544", tip="92DB68", vein="2F7433", veins=6)
def brow():
    big_leaf(.80, .30, orient((-.40, 0, 0), (1, 0, .0), (0, -1, .35)), leafmat(), thick=.07, curl=.0, fold=.12, shape="bigote", base="A9DF6A", tip="DDF7A0", vein="6FAE45", veins=5)

def glove(pose):
    m = mat("FFF3DA", rough=.75, sss=.15, bump=.25, bscale=60); c = [((-.02, 0, .22), (.02, 0, .48), .235, .27)]
    r = .105
    if pose == "abierta":
        for x, z, a, L in ((-.20, .62, -20, .36), (.0, .68, 0, .42), (.20, .62, 20, .36)):
            a = math.radians(a); c.append(((x, -.02, z), (x + math.sin(a) * L, -.05, z + math.cos(a) * L), r * 1.05, r * .98))
        c.append(((.18, -.06, .34), (.50, -.12, .52), .115, .10))
    elif pose == "senala":
        c.append(((-.12, -.03, .64), (-.14, -.06, 1.20), r * 1.08, r * .95))
        for x in (.06, .24): c.append(((x, -.05, .62), (x, -.26, .55), r * 1.05, r)); c.append(((x, -.26, .55), (x, -.24, .36), r, r * .9))
        c.append(((.22, -.12, .30), (.00, -.32, .42), .115, .10))
    elif pose == "pulgar":
        for z in (.58, .40, .24): c.append(((-.10, -.10, z), (-.06, -.30, z), r * 1.1, r)); c.append(((-.06, -.30, z), (.16, -.28, z), r, r * .95))
        c.append(((.10, -.05, .58), (.16, -.08, 1.05), .125, .105))
    elif pose in ("tij_a", "tij_c", "puno"):
        for z in (.60, .42, .25): c.append(((-.14, -.12, z), (-.08, -.33, z), r * 1.1, r)); c.append(((-.08, -.33, z), (.18, -.31, z), r, r * .95))
        c.append(((.20, -.06, .40), (.14, -.30, .66), .115, .10))
    blob(c, m)
    cuff = mat("E9A92B", rough=.6, bump=.2, bscale=60)
    bpy.ops.mesh.primitive_torus_add(major_radius=.185, minor_radius=.085, location=(0, 0, .0), major_segments=64, minor_segments=24); o = bpy.context.object; o.scale = (1.05, .95, 1.1); bpy.ops.object.shade_smooth(); o.data.materials.append(cuff)
    if pose.startswith("tij"): shears(pose == "tij_a")

def flat(pts, m, y, th=.05, bev=.018):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = th / 2; cu.bevel_depth = bev; cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = True
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = (p[0], p[1], 0); t = p[2] if len(p) > 2 else "AUTO"; bp.handle_left_type = bp.handle_right_type = t
    sp.resolution_u = 16; o = bpy.data.objects.new("c", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, y, 0); return o
def shears(opened):
    red = mat("E23B2E", rough=.3, coat=.7); steel = mat("D5DCE2", rough=.22, metal=.85); dark = mat("8A949C", rough=.3, metal=.8)
    piv = Vector((.02, 0, 1.06)); op = math.radians(21 if opened else 3)
    par = []
    for s in (-1, 1):
        e = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(e); e.location = piv; par.append(e); e.rotation_euler = (0, op * s * (1 if s > 0 else 1), 0)
        y = -.16 - .035 * s
        if s < 0: bl = [(-.09, -.05), (-.13, .22), (-.05, .55), (.10, .80, "VECTOR"), (.11, .5), (.09, .1), (.05, -.08)]
        else: bl = [(.10, -.06), (.17, .2), (.16, .48), (.06, .72, "VECTOR"), (.045, .5), (.02, .2), (-.03, -.06)]
        o = flat(bl, steel if s < 0 else dark, y, .035); o.parent = e
        h = [(-.07 * s, .06), (.07 * s, .02), (.20 * s, -.30), (.20 * s, -.75), (.10 * s, -1.05), (.02 * s, -1.02), (.06 * s, -.70), (.05 * s, -.35)]
        o = flat([(a * -1, b) for a, b in h], red, y - .005, .11, .035); o.parent = e
    sc = sphere(tuple(piv + Vector((0, -.27, 0))), .07, mat("F2C14E", rough=.25, metal=.6), (1, .5, 1))

def boot():
    y = mat("F2B431", rough=.25, coat=.8); d = mat("6B4A1E", rough=.5)
    o = blob([((0, 0, .85), (0, .02, .28), .27, .27), ((0, 0, .26), (0, -.42, .22), .27, .27)], y, .025, 8); o.rotation_euler = (0, 0, .35)
    o = blob([((0, .02, .05), (0, -.43, .05), .30, .31)], d, .025, 3); o.scale = (1, 1, .28); o.rotation_euler = (0, 0, .35); o.location.z = .03
    bpy.ops.mesh.primitive_torus_add(major_radius=.255, minor_radius=.07, location=(0, 0, .95), major_segments=64, minor_segments=20); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(d)

PARTS = {"maceta": pot, "pelo_melena": lambda: hair("melena"), "pelo_redondo": lambda: hair("redondo"), "pelo_cresta": lambda: hair("cresta"),
         "brote": sprout, "ojo": eye, "parpado": lid, "iris": iris, "nariz": nose, "planta": planta, "punta": punta, "yema": yema, "rama": rama, "corona": corona, "bigote": moustache, "ceja": brow, "bota": boot,
         **{f"mano_{p}": (lambda p=p: glove(p)) for p in ("abierta", "senala", "pulgar", "puno", "tij_a", "tij_c")}}
# zona del lienzo de cada pieza (x0,x1,z0,z1) para renderizar solo lo necesario
BOX = {"nariz": (-.3, .3, -.3, .3), "planta": (-1.25, 1.25, -1.5, 4.2), "punta": (-1, 1, -.3, 1.25), "yema": (-.4, .4, -.2, .5), "rama": (-.5, 1.7, -.3, 1.9), "corona": (-.5, .5, -.2, .6), "maceta": (-2, 2, -.3, 3.2), "pelo": (-3.2, 3.2, 1.9, 7.2), "brote": (-1.2, 1.2, -.6, 1.6), "ojo": (-.7, .7, -.7, .7), "parpado": (-.7, .7, -.7, .7), "iris": (-.4, .4, -.4, .4),
       "bigote": (-.3, 1.4, -.8, .7), "ceja": (-.6, .6, -.4, .4), "bota": (-.7, .7, -.3, 1.3), "mano": (-1, 1, -.35, 2.1)}

def up(z, y=0): return y * math.sin(ELEV) + z * math.cos(ELEV)
def render(name, box):
    s = bpy.context.scene; cz = up(CZ); x0, x1, z0, z1 = box
    s.render.use_border = True; s.render.use_crop_to_border = True
    s.render.border_min_x = (x0 + CW / 2) / CW; s.render.border_max_x = (x1 + CW / 2) / CW
    s.render.border_min_y = (up(z0) - cz + CH / 2) / CH; s.render.border_max_y = (up(z1) - cz + CH / 2) / CH
    s.render.filepath = os.path.join(OUT, name + ".png"); t = time.time(); bpy.ops.render.render(write_still=True)
    # origen (0,0,0) en píxeles dentro del recorte
    ox = round(s.render.border_min_x * CW * S); oy = round(s.render.border_max_y * CH * S)
    return {"ox": CW / 2 * S - ox, "oy": oy - (CH / 2 - cz) * S, "t": round(time.time() - t, 1)}

if __name__ == "__main__":
    mp = os.path.join(OUT, "piezas.json"); meta = json.load(open(mp)) if os.path.exists(mp) else {}
    meta["_"] = {"S": S, "elev": ELEV}
    for n, fn in PARTS.items():
        if ONLY and n not in ONLY: continue
        reset(); fn(); meta[n] = render(n, BOX.get(n) or BOX[n.split("_")[0]]); print("PIEZA", n, meta[n], flush=True)
        json.dump(meta, open(mp, "w"), indent=1)
