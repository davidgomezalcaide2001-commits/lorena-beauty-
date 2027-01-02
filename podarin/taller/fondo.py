"""Decorado: el huerto de Podarín (día / atardecer). Uso: python fondo.py <salida.png> <dia|tarde> [muestras] [escala%]"""
import sys; A = sys.argv; sys.argv = [A[0], "/tmp/x", "300", A[3] if len(A) > 3 else "40"]
import modelo as P, bpy, math, random
import numpy as np
from mathutils import Vector
P.reset(); s = bpy.context.scene; kind = A[2]; rnd = random.Random(5)
for o in list(s.collection.objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)
s.render.film_transparent = False; s.render.resolution_x, s.render.resolution_y = 1240, 2140; s.render.resolution_percentage = int(A[4]) if len(A) > 4 else 100
c = s.camera; c.data.type = "PERSP"; c.data.lens = 50; c.data.sensor_fit = "HORIZONTAL"; c.location = (0, -15, 2.7); c.rotation_euler = (math.radians(98.5), 0, 0)
c.data.dof.use_dof = True; c.data.dof.focus_distance = 13.5; c.data.dof.aperture_fstop = .22
nt = s.world.node_tree; cr = [n for n in nt.nodes if n.type == "VALTORGB"][0].color_ramp
sky = {"dia": ("DDF3FF", "7CC4F2", "3E93DD"), "tarde": ("FFD9A0", "F59A6B", "7A5BA8")}[kind]
cr.elements[0].position = .0; cr.elements[0].color = P.lin(sky[0]); cr.elements[1].position = .5; cr.elements[1].color = P.lin(sky[0]); cr.elements[2].position = .78; cr.elements[2].color = P.lin(sky[2])
e = cr.elements.new(.62); e.color = P.lin(sky[1]); nt.nodes["Background"].inputs[1].default_value = .95
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.collection.objects.link(sun); sun.data.energy = 3.2 if kind == "dia" else 2.6; sun.data.angle = .12
sun.data.color = (1, .93, .8) if kind == "dia" else (1, .68, .42); sun.rotation_euler = (math.radians(48), math.radians(-28 if kind == "dia" else -50), 0)
# césped y camino
g = P.mat("6FB544", rough=.9, bump=1, bscale=9, mottled=.35); bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 15, 0)); bpy.context.object.data.materials.append(g)
V, F, C, nb = [], [], [], 0
for i in range(9000):
    y = rnd.uniform(-9, 5.5); x = rnd.uniform(-7, 7); h = rnd.uniform(.12, .30); a = rnd.uniform(0, 6.28); w = .025
    col = np.array(P.lin(rnd.choice(["5FA83A", "7CC44E", "93D45F", "4C9434"]))[:3]); dx, dy = math.cos(a) * w, math.sin(a) * w
    V += [(x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + rnd.gauss(0, .06), y + rnd.gauss(0, .05), h)]; C += [col * .6, col * .6, col * 1.1]; F.append((nb, nb + 1, nb + 2)); nb += 3
P.mesh(V, F, P.mat(rough=.6, attr="Col", sss=.1), np.array(C))
# valla
wood = P.mat("C98B52", rough=.7, bump=.5, bscale=6, mottled=.22)
def box(x, y, z, sx, sy, sz, m, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, rz, 0)); o = bpy.context.object; o.scale = (sx, sy, sz); md = o.modifiers.new("b", "BEVEL"); md.width = .05; md.segments = 3; o.data.materials.append(m)
for i in range(-9, 10): box(i * .82, 6.4, 1.05, .6, .1, 2.1 + .12 * math.sin(i * 2.1), wood, rnd.gauss(0, .012))
for z in (.6, 1.6): box(0, 6.5, z, 18, .1, .22, wood)
# setos: reutiliza las hojas del pelo
P.hair("redondo"); objs = [o for o in s.collection.objects if o.type == "MESH"][-2:]
for o in objs: o.hide_render = True
def bush(x, y, z, k, fl=1):
    for o in objs:
        q = o.copy(); q.hide_render = False; s.collection.objects.link(q); q.matrix_world = __import__("mathutils").Matrix.Translation((x, y, z - 3.55 * k)) @ __import__("mathutils").Matrix.Scale(k, 4) @ o.matrix_world
for x, y, z, k in [(-5.4, 9, 1.9, 1.25), (-2.9, 10, 1.5, 1.2), (.2, 10.5, 1.3, 1.2), (3.0, 9.8, 1.5, 1.25), (5.7, 9, 2.1, 1.35), (-3.75, 4.6, .75, .78), (3.95, 4.8, .8, .85)]: bush(x, y, z, k)
# árboles lejanos
for x, y, h in [(-7.4, 19, 6.6), (7.6, 18, 7.2)]:
    for k in range(3): bush(x + rnd.uniform(-1, 1), y, h - k * 1.4, 2.0 + k * .35)
# macetas con flores en el suelo
cols = ["F2545B", "FFC93C", "FF8C42", "E86FB0"]
def flor(x, y, h, col):
    P.sphere((x, y, h), .10, P.mat("FFD24A", rough=.6), (1, .6, 1)); m = P.mat(col, rough=.5, sss=.2)
    for a in range(7): t = a * 2 * math.pi / 7; P.sphere((x + .17 * math.cos(t), y + .02, h + .17 * math.sin(t)), .105, m, (1, .45, 1), 20)
for i, x in enumerate([-4.6, -2.75, 2.7, 4.9]):
    y = 3.4; tc = P.mat(["B9572B", "E7DCC8", "2F8F93", "C9612F"][i], rough=.5)
    P.lathe([(0, 0), (.34, 0), (.5, .7), (.56, .7), (.56, .85), (.48, .85), (.44, .7)], tc, 48).location = (x, y, 0); bush(x, y, 1.05, .33)
    for k in range(5): flor(x + rnd.uniform(-.45, .45), y - .42, 1.15 + rnd.uniform(-.1, .45), cols[(i + k) % 4])
# nubes
if kind == "dia":
    cl = P.mat("FFFFFF", rough=1, emit=.5)
    for x, y, z, k in [(-7, 42, 16.5, 1.5), (7.5, 45, 21, 1.9), (-5, 46, 27, 1.5)]:
        for dx, dz, r in [(-1.6, 0, .9), (-.6, .45, 1.25), (.6, .3, 1.1), (1.6, -.05, .85), (0, -.1, 1.1)]: P.sphere((x + dx * k, y, z + dz * k), r * k, cl, (1, .6, .8), 32)
s.render.filepath = A[1]; s.render.image_settings.color_mode = "RGB"; bpy.ops.render.render(write_still=True)
