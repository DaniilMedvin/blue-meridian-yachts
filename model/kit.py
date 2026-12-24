import math
import bpy, bmesh
import numpy as np
from mathutils import Vector

parts = []  # (объект, слой)


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def add(name, verts, faces, mat, layer, flat=False, face_mats=None, recalc=True, angle=35):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    mats = mat if isinstance(mat, list) else [mat]
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    if face_mats:
        me.polygons.foreach_set('material_index', face_mats)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = not flat
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle):
            e.smooth = False
    # UV в метрах: проекция по главной оси нормали
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            l[uv].uv = (c.x, c.y) if ax == 2 else (c.x, c.z) if ax == 1 else (c.y, c.z)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    parts.append((ob, layer))
    return ob


def box(name, c, s, mat, layer, bevel=0, rot=0, seg=2, pitch=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(s) * .49), segments=seg, profile=.5, affect='EDGES')
    cr, sr, cp, sp = math.cos(rot), math.sin(rot), math.cos(pitch), math.sin(pitch)
    vs = []
    for v in bm.verts:
        x, y, z = v.co
        x, z = x * cp + z * sp, -x * sp + z * cp
        vs.append((c[0] + x * cr - y * sr, c[1] + x * sr + y * cr, c[2] + z))
    bm.verts.index_update()
    fs = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return add(name, vs, fs, mat, layer, angle=50 if bevel else 35)


def lathe(name, c, prof, mat, layer, n=24, axis='z', caps=True):
    """prof: [(радиус, высота)]"""
    vs, fs = [], []
    for r, h in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            p = (r * math.cos(a), r * math.sin(a), h)
            if axis == 'x':
                p = (p[2], p[0], p[1])
            elif axis == 'y':
                p = (p[0], p[2], p[1])
            vs.append((c[0] + p[0], c[1] + p[1], c[2] + p[2]))
    for j in range(len(prof) - 1):
        for i in range(n):
            k = (i + 1) % n
            fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    if caps:
        fs += [list(range(n))[::-1], [(len(prof) - 1) * n + i for i in range(n)]]
    return add(name, vs, fs, mat, layer)


def tube(name, pts, r, mat, layer, n=8, closed=False):
    pts = [Vector(p) for p in pts]
    vs, fs, m = [], [], len(pts)
    up = None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % m] if closed or i else p
        b = pts[(i + 1) % m] if closed or i < m - 1 else p
        d = (b - a).normalized()
        if up is None:
            up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
        s = d.cross(up).normalized()
        up = s.cross(d).normalized()
        for k in range(n):
            t = 2 * math.pi * k / n
            vs.append(p + s * (r * math.cos(t)) + up * (r * math.sin(t)))
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        for k in range(n):
            l = (k + 1) % n
            fs.append((i * n + k, i * n + l, j * n + l, j * n + k))
    if not closed:
        fs += [list(range(n))[::-1], [(m - 1) * n + k for k in range(n)]]
    return add(name, vs, fs, mat, layer, angle=60)


def plan(x0, x1, w, la, lf, p=2.4, n=14):
    """Контур палубы сверху: la/lf — длина скругления кормы и носа."""
    aft = [(x0 + la * (1 - math.cos(math.pi / 2 * i / n) ** (2 / p)), w * math.sin(math.pi / 2 * i / n) ** (2 / p)) for i in range(n + 1)]
    fwd = [(x1 - lf * (1 - math.cos(math.pi / 2 * i / n) ** (2 / p)), w * math.sin(math.pi / 2 * i / n) ** (2 / p)) for i in range(n + 1)]
    mid = [(lerp(x0 + la, x1 - lf, k / 12), w) for k in range(1, 12)]
    top = aft + mid + fwd[::-1]
    return top + [(x, -y) for x, y in top[-2:0:-1]]


def loft(name, rings, mat, layer, caps=True, face_mats=None, **kw):
    """rings: [[(x, y, z)]] с равным числом точек"""
    n = len(rings[0])
    vs = [p for r in rings for p in r]
    fs, fm = [], []
    for j in range(len(rings) - 1):
        for i in range(n):
            k = (i + 1) % n
            fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
            fm.append(face_mats[j] if face_mats else 0)
    if caps:
        fs += [list(range(n))[::-1], [(len(rings) - 1) * n + i for i in range(n)]]
        fm += [face_mats[-2], face_mats[-1]] if face_mats else [0, 0]
    return add(name, vs, fs, mat, layer, face_mats=fm if face_mats else None, **kw)


def ring(pl, z, inset=0, cx=0):
    """Контур на высоте z, сжатый внутрь на inset метров."""
    xs = [p[0] for p in pl]
    mx, hw = (min(xs) + max(xs)) / 2, max(p[1] for p in pl)
    hl = (max(xs) - min(xs)) / 2
    return [(mx + (x - mx) * (hl - inset) / hl, y * (hw - inset) / hw, z) for x, y in pl]


def prism(name, outline, y0, y1, mat, layer, bevel=0):
    """Контур вида сбоку (x, z), вытянутый по y; y0/y1 — числа или функции (x, z)."""
    f0 = y0 if callable(y0) else lambda x, z: y0
    f1 = y1 if callable(y1) else lambda x, z: y1
    n = len(outline)
    vs = [(x, f0(x, z), z) for x, z in outline] + [(x, f1(x, z), z) for x, z in outline]
    fs = [list(range(n)), list(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = add(name, vs, fs, mat, layer)
    if bevel:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bevel, segments=2, profile=.5, affect='EDGES')
        bm.to_mesh(ob.data)
        bm.free()
    return ob


def cut(ob, c, s):
    me = bpy.data.meshes.new('cut')
    me.materials.append(ob.data.materials[0])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    bm.to_mesh(me)
    bm.free()
    k = bpy.data.objects.new('cut', me)
    bpy.context.scene.collection.objects.link(k)
    m = ob.modifiers.new('cut', 'BOOLEAN')
    m.object, m.operation, m.solver = k, 'DIFFERENCE', 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    bpy.data.objects.remove(k)


# Материалы

def principled(name, color, rough=.4, metal=0, coat=0, emit=0, trans=0, ior=1.5, alpha=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .03
    b.inputs['IOR'].default_value = ior
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = (*color, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


def pane(name, tint):
    # Однослойное стекло: тонировка на просвет и отражение по Френелю, без преломления
    m = principled(name, tint, .02)
    t = m.node_tree
    mix, fr = t.nodes.new('ShaderNodeMixShader'), t.nodes.new('ShaderNodeFresnel')
    tr, gl = t.nodes.new('ShaderNodeBsdfTransparent'), t.nodes.new('ShaderNodeBsdfGlossy')
    tr.inputs[0].default_value = (*tint, 1)
    gl.inputs['Roughness'].default_value = .01
    geo, bk = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeMix')
    bk.inputs['A'].default_value, bk.inputs['B'].default_value = 1.5, 1 / 1.5
    t.links.new(geo.outputs['Backfacing'], bk.inputs['Factor'])
    t.links.new(bk.outputs['Result'], fr.inputs['IOR'])
    t.links.new(fr.outputs[0], mix.inputs[0])
    t.links.new(tr.outputs[0], mix.inputs[1])
    t.links.new(gl.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.nodes['Material Output'].inputs[0])
    return m


def textured(name, path, scale, rough, coat=0, bump=.15):
    m = principled(name, (1, 1, 1), rough, coat=coat)
    t = m.node_tree
    img = t.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(path)
    mp = t.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale[0], scale[1], 1)
    uv = t.nodes.new('ShaderNodeUVMap')
    b = t.nodes['Principled BSDF']
    t.links.new(uv.outputs[0], mp.inputs[0])
    t.links.new(mp.outputs[0], img.inputs[0])
    t.links.new(img.outputs[0], b.inputs['Base Color'])
    if bump:
        bp = t.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = .01
        t.links.new(img.outputs[0], bp.inputs['Height'])
        t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def save_png(path, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new('t', w, h)
    im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones((h, w))]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    bpy.data.images.remove(im)


def wood(path, base, dark, planks, seam, w=1024, h=512, seed=3):
    """Тайл: доски вдоль x, волокна, тёмные швы (seam=0 — без швов)."""
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 3))
    ph = h // planks
    x = np.linspace(0, 2 * np.pi, w, endpoint=False)
    for p in range(planks):
        g = np.zeros((ph, w))
        for _ in range(26):
            fy, fx = rng.uniform(.05, .9), rng.integers(1, 5)
            g += np.sin(np.arange(ph)[:, None] * fy + 1.6 * np.sin(x * fx + rng.uniform(0, 6)) + rng.uniform(0, 6))
        g = g / 26 + rng.normal(0, .05, (ph, 1)) + rng.normal(0, .025, (ph, w))
        t = np.clip(.5 + g * .9 + rng.uniform(-.18, .18), 0, 1)[..., None]
        a[p * ph:(p + 1) * ph] = np.array(dark) * (1 - t) + np.array(base) * t
        if seam:
            a[p * ph:p * ph + seam] = (.035, .033, .03)
            j = rng.integers(0, w)
            a[p * ph:(p + 1) * ph, j:j + 3] = (.05, .045, .04)
    save_png(path, a)
