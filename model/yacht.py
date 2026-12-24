import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)

wood(HERE + '/tex/teak.png', (.72, .52, .34), (.50, .33, .20), 8, 5)
wood(HERE + '/tex/walnut.png', (.34, .20, .12), (.17, .09, .05), 2, 0, seed=8)

# Материалы
principled('hull', (.006, .015, .045), .2, metal=.15, coat=1)
principled('pearl', (.80, .79, .76), .28, coat=.6)
principled('boot', (.012, .013, .018), .85, ior=1.15)
principled('brass', (.80, .55, .27), .34, metal=.8)
principled('steel', (.75, .76, .78), .14, metal=1)
principled('dark', (.018, .022, .032), .3, coat=.5)
pane('glass', (.40, .44, .46))
principled('hullglass', (.008, .010, .014), .03, coat=1)
pane('clear', (.93, .97, .97))
principled('ceiling', (1, .74, .46), emit=7)
principled('cushion', (.74, .70, .63), .85)
principled('navyfab', (.03, .05, .11), .85)
principled('linen', (.86, .84, .80), .9)
principled('light', (1, .72, .42), emit=5)
principled('navred', (1, .05, .03), emit=6)
principled('navgreen', (.05, 1, .25), emit=6)
principled('uwlight', (.12, .55, 1), emit=30)
principled('pool', (.10, .45, .55), .03, coat=1)
principled('alu', (.42, .45, .48), .42, metal=.8)
principled('engine', (.72, .73, .72), .35, coat=.4)
principled('rubber', (.03, .03, .03), .7)
principled('bronze', (.60, .38, .20), .28, metal=1)
textured('teak', HERE + '/tex/teak.png', (.42, 1 / .8), .55)
textured('flag', HERE + '/tex/flag.png', (1, 1), .85, bump=0)
textured('walnut', HERE + '/tex/walnut.png', (.5, .8), .35, coat=.3, bump=0)

L_AFT, WL = -20.5, 0
MAIN, UPPER, SUN, PLAT = 2.6, 5.1, 7.9, .7

# Обводы корпуса: полуширина борта Y(x, z)

def stem(z):
    return 18.4 + 2.7 * (z / 6.2) ** 1.05 if z > 0 else 18.4 - .8 * (-z) ** 1.35


def sheer(x):
    z = lerp(.64, 3.6, smooth(-20.5, -14.8, x))
    return z + 2.25 * smooth(.6, 5.2, x) + .35 * smooth(6, 21, x)


def arc(x):
    return min(2.12 + 2.5 * max(0, (x + 7) / 28) ** 2.1, sheer(x) - .16)


def keel(t):
    return -2.1 + 1.0 * smooth(.38, 0, t) + .75 * smooth(.72, 1, t)


def smoothr(a, b, x):
    return smooth(a, b, x)


def keel(t):
    return -2.1 + 1.0 * (1 - smooth(0, .38, t)) + .75 * smooth(.72, 1, t)


def Y(x, z):
    t = min(1, max(0, (x - L_AFT) / (stem(z) - L_AFT)))
    aft = max(0, .45 - t) / .45
    bd = 4.3 * (1 - .06 * aft ** 2) * (1 - max(0, (t - .5) / .5) ** 2.7)
    bw = 4.08 * (1 - .05 * aft ** 2) * (1 - max(0, (t - .42) / .58) ** 1.95)
    if z >= 0:
        y = lerp(bw, bd, min(1, z / 5.2) ** .9)
        return y + .012 * smooth(0, .05, z - arc(x)) * (1 - smooth(.93, 1, t))
    k = keel(t)
    p = lerp(3.4, 1.5, smooth(.3, .95, t))
    return bw * max(0, 1 - min(1, z / k) ** p) ** lerp(.55, .85, t)


def hull():
    NT = 260
    segs = [(0, 14), (1, 3), (2, 12), (3, 2), (4, 14)]
    ts = [1 - (1 - i / NT) ** 1.25 for i in range(NT + 1)]
    cols = []
    for t in ts:
        def at(zf):
            x = lerp(L_AFT, 20, t)
            for _ in range(8):
                x = lerp(L_AFT, stem(zf(x)), t)
            return zf(x)
        k, a, s = keel(t), at(arc), at(sheer)
        lv = [k, 0, min(.2, a - .1), a, a + .075, s]
        zs = [k]
        for j, n in segs:
            for i in range(1, n + 1):
                u = i / n
                zs.append(lerp(lv[j], lv[j + 1], u ** 1.7 if j == 0 else u))
        cols.append([(lerp(L_AFT, stem(z), t), z) for z in zs])
    M = len(cols[0])
    vs, fs, fm = [], [], []
    rows = [j for j, n in segs for _ in range(n)]
    for side in (1, -1):
        o = len(vs)
        vs += [(x, side * (0 if i == NT else Y(x, z)), z) for i, c in enumerate(cols) for x, z in c]
        for i in range(NT):
            for j in range(M - 1):
                fs.append((o + i * M + j, o + (i + 1) * M + j, o + (i + 1) * M + j + 1, o + i * M + j + 1)[::-side])
                fm.append({0: 1, 1: 1, 3: 2}.get(rows[j], 0))
    H = len(vs) // 2
    for j in range(M - 1):
        fs.append((j, H + j, H + j + 1, j + 1))
        fm.append(1 if rows[j] < 2 else 0)
    add('hull', vs, fs, ['hull', 'boot', 'brass'], 'hull', face_mats=fm, recalc=False, angle=40)


def deck_z(x):
    return PLAT if x < -16.6 else MAIN if x < 5 else UPPER


def bulwark():
    # Внутренняя стенка фальшборта и тиковый планширь
    xs = [lerp(L_AFT, 20.75, i / 240) for i in range(241)]
    for s in (1, -1):
        vs, fs, cv, cf = [], [], [], []
        for x in xs:
            z = sheer(x)
            yo = Y(x, z)
            yi = max(0, yo - .16)
            d = deck_z(x)
            vs += [(x, s * yi, z), (x, s * min(yi, max(0, Y(x, d) - .12)), d - .05)]
            cv += [(x, s * (yo + .05), z), (x, s * (yo + .05), z + .055), (x, s * max(0, yi - .05), z + .055), (x, s * max(0, yi - .05), z)]
        for i in range(len(xs) - 1):
            fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::s])
            for k in range(4):
                l = (k + 1) % 4
                cf.append((4 * i + k, 4 * i + l, 4 * i + 4 + l, 4 * i + 4 + k))
        add('bulwark_in', vs, fs, 'pearl', 'hull', recalc=False)
        add('caprail', cv, cf, 'teak', 'deck')


def plate(name, x0, x1, z, th, mat, layer, inset=.1, n=90):
    xs = [lerp(x0, x1, i / n) for i in range(n + 1)]
    top = [(x, max(.01, Y(x, z) - inset)) for x in xs]
    pl = top + [(x, -y) for x, y in top[::-1]]
    return loft(name, [[(x, y, z - th) for x, y in pl], [(x, y, z) for x, y in pl]], mat, layer)


def side_panel(name, outline, mat, layer, eps=.012, nx=60, nz=5):
    """Накладка на борт по контуру (x, z), повторяет кривизну корпуса."""
    xs = [p[0] for p in outline]
    for s in (1, -1):
        vs, fs = [], []
        for i in range(nx + 1):
            x = lerp(min(xs) + 1e-3, max(xs) - 1e-3, i / nx)
            hit = []
            for a, b in zip(outline, outline[1:] + outline[:1]):
                if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
                    hit.append(lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])))
            for j in range(nz + 1):
                z = lerp(min(hit), max(hit), j / nz)
                vs.append((x, s * (Y(x, z) + eps), z))
        for i in range(nx):
            for j in range(nz):
                q = i * (nz + 1) + j
                fs.append((q, q + nz + 1, q + nz + 2, q + 1)[::-s])
        add(name, vs, fs, mat, layer, recalc=False)


def grow(o, d):
    cx, cz = sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)
    return [(x + d * (1.6 if x > cx else -1.6), z + d * (1 if z > cz else -1)) for x, z in o]


def rounded(o, r, n=8):
    out = []
    for i, p in enumerate(o):
        p, a, b = Vector(p), Vector(o[i - 1]), Vector(o[(i + 1) % len(o)])
        a, b = p + (a - p).normalized() * r, p + (b - p).normalized() * r
        out += [tuple(a.lerp(p, k / n).lerp(p.lerp(b, k / n), k / n)) for k in range(n + 1)]
    return out


def horn(name, pts, rad, n=16, m=36):
    """Гладкий стержень переменной толщины со скруглёнными концами."""
    P = [Vector(p) for p in pts]
    P, R = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]], [rad[0]] + rad + [rad[-1]]
    def spline(q, u):
        i = min(int(u), len(q) - 4)
        t = u - i
        a, b, c, d = q[i:i + 4]
        return (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t ** 2 + (b * 3 - a - c * 3 + d) * t ** 3) * .5
    L = len(pts) - 1
    c = [spline(P, L * i / m) for i in range(m + 1)]
    r = [spline(R, L * i / m) * math.sqrt(max(.0, 1 - max(0, 1 - min(i, m - i) / 3) ** 2)) for i in range(m + 1)]
    rings = []
    for i, p in enumerate(c):
        d = (c[min(m, i + 1)] - c[max(0, i - 1)]).normalized()
        u = d.cross(Vector((0, 1, 0))).normalized()
        v = u.cross(d)
        rings.append([tuple(p + u * max(r[i], .001) * math.cos(2 * math.pi * k / n) + v * max(r[i], .001) * .7 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    return loft(name, rings, 'steel', 'hull', angle=80)


def hull_window(o):
    side_panel('winframe', grow(o, .05), 'dark', 'hull', .008)
    side_panel('window', o, 'hullglass', 'hull', .018)


def hull_details():
    for a, b in [(-7.6, -5.2), (-4.4, -2.0), (-1.2, 1.2), (3.0, 5.4), (6.2, 8.6), (9.4, 11.2)]:
        hull_window([(a + .25, .98), (b, .98), (b - .25, 1.68), (a, 1.68)])
    hull_window([(5.7, 3.35), (14.2, 3.85), (15.6, 4.62), (4.6, 4.62)])
    for x in (12.4, 13.4):
        hull_window([(x, 1.55), (x + .42, 1.55), (x + .42, 1.85), (x, 1.85)])
    # Клюзы и якорная ниша
    niche = [(16.62, 2.4), (17.5, 2.48), (17.82, 3.6), (16.86, 3.52)]
    side_panel('pocket', rounded(niche, .2), 'steel', 'hull', .015, 64, 5)
    side_panel('pocket_in', rounded(grow(niche, -.045), .17), 'dark', 'hull', .024, 64, 5)
    for x in (-14.6, -10.5, 15.9, 18.3):
        z = sheer(x) - .42
        side_panel('fairlead', [(x, z), (x + .55, z), (x + .55, z + .2), (x, z + .2)], 'steel', 'hull', .02, 6, 2)
        side_panel('fairlead_in', [(x + .06, z + .05), (x + .49, z + .05), (x + .49, z + .15), (x + .06, z + .15)], 'dark', 'hull', .028, 6, 2)
    for s in (1, -1):
        def yy(x, z, d): return s * (Y(x, z) + d)
        def at(x, z, d): return (x, yy(x, z, d), z)
        # Якорь: веретено, скоба, пятка и две лапы одной плавной дугой
        horn('anchor', [at(17.3, 3.42, .07), at(17.22, 3.1, .1), at(17.13, 2.8, .13), at(17.1, 2.66, .13)], [.045, .05, .062, .07])
        for e in (-1, 1):
            horn('anchor', [at(17.1 + e * .02, 2.64, .13), at(17.1 + e * .17, 2.68, .14), at(17.13 + e * .31, 2.83, .13), at(17.17 + e * .37, 3.05, .1), at(17.21 + e * .36, 3.26, .07)], [.085, .08, .085, .07, .02])
        horn('anchor', [at(16.95, 2.63, .13), at(17.1, 2.6, .14), at(17.25, 2.64, .13)], [.07, .09, .07])
        ang = [2 * math.pi * k / 24 for k in range(24)]
        tube('shackle', [at(17.32 + .075 * math.cos(k), 3.46 + .085 * math.sin(k), .08) for k in ang], .02, 'steel', 'hull', 10, True)
        # Швы бортовых лацпортов
        for x0, x1 in ((-15.6, -11.4),):
            pts = [(x0, .55), (x1, .55), (x1, 1.95), (x0 + .35, 1.95)]
            tube('seam', [(x, yy(x, z, .002), z) for x, z in pts], .012, 'dark', 'hull', 6, True)
        lathe('uw', (-20.52, s * 1.6, -.35), [(.13, -.02), (.13, .02)], 'uwlight', 'hull', 16, 'x')
        lathe('uw', (-20.52, s * 3.0, -.35), [(.13, -.02), (.13, .02)], 'uwlight', 'hull', 16, 'x')


def stern():
    pl = plan(-21.6, -16.5, 3.88, .9, .05, 3)
    loft('platform', [ring(pl, .38, .12), ring(pl, .44, 0), ring(pl, .64, 0), ring(pl, .70, .05)], ['pearl', 'teak'], 'deck', face_mats=[0, 0, 0, 0, 1])
    # Транец с гаражом тендера
    prism('transom', [(-17.5, .7), (-16.2, .7), (-16.2, 3.35), (-16.55, 3.42)], -2.45, 2.45, 'hull', 'hull', .05)
    k = lambda z, d: -17.5 + (z - .7) * .95 / 2.72 - d
    tube('garage', [(k(z, .004), y, z) for y, z in ((-2.2, .95), (2.2, .95), (2.2, 2.55), (-2.2, 2.55))], .014, 'brass', 'hull', 6, True)
    label('BLUE MERIDIAN', (k(1.85, .03), 0, 1.85), .36, (math.radians(90) - .335, 0, -math.pi / 2))
    label('MONACO', (k(1.45, .03), 0, 1.42), .15, (math.radians(90) - .335, 0, -math.pi / 2))
    for s in (1, -1):
        n = 9
        for i in range(n):
            z = PLAT + (MAIN - PLAT) * (i + 1) / n
            x = -18.35 + i * .27
            box('step', (x + .15, s * 3.05, (z + PLAT) / 2 - .03), (.32, 1.1, z - PLAT - .06), 'pearl', 'deck', .01)
            if i < n - 1:
                box('tread', (x + .13, s * 3.05, z - .02), (.34, 1.1, .04), 'teak', 'deck', .008)
            box('stepled', (x - .015, s * 3.05, z - .07), (.012, .9, .018), 'light', 'deck')
        tube('steprail', [(-18.3, s * 2.52, .7), (-18.3, s * 2.52, 1.6), (-16.2, s * 2.52, 3.55), (-15.7, s * 2.52, 3.55), (-15.7, s * 2.52, 2.6)], .022, 'steel', 'deck')
        lathe('shower', (-21.1, s * 3.1, .7), [(.05, 0), (.05, .02)], 'steel', 'deck')
    for y in (-1.1, 1.1):
        lathe('bollard', (-21.2, y * 2.6, .7), [(.07, 0), (.05, .03), (.05, .16), (.08, .18), (.08, .21)], 'steel', 'deck', 14)


def label(txt, loc, size, rot, mat='brass', layer='hull', extrude=.012):
    c = bpy.data.curves.new('label', 'FONT')
    c.body, c.size, c.extrude, c.align_x, c.align_y = txt, size, extrude, 'CENTER', 'CENTER'
    c.space_character = 1.25
    c.resolution_u = 4
    o = bpy.data.objects.new('label', c)
    o.location, o.rotation_euler = loc, rot
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_world)
    vs, fs = [v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o)
    add('label', vs, fs, mat, layer, flat=True)


def slab(name, x0, x1, w, la, lf, z, th, mats=('pearl', 'teak'), soffit=True, layer='super'):
    """Палуба-лезвие: острая кромка, наклонённый низ, тик сверху."""
    pl = plan(x0, x1, w, la, lf, 2.6, 18)
    r = [ring(pl, z - th, .75), ring(pl, z - th + .03, .62), ring(pl, z - .13, .03), ring(pl, z - .09, 0), ring(pl, z - .02, .02), ring(pl, z, .07), ring(pl, z, .22)]
    ob = loft(name, r, list(mats), layer, face_mats=[0, 0, 0, 0, 0, 0, 0, 1], angle=25)
    if soffit:
        # Подсветка подшивки: тёплая линия по периметру
        tube(name + '_led', [(x, y, z - th - .004) for x, y, _ in ring(pl, 0, .95)], .014, 'light', layer, 6, True)
    return ob


def house(name, x0, x1, w, z0, z1, lf, la, aft_rake, fwd_rake, tumble, door=None, mull=1.5):
    pl = plan(x0, x1, w, la, lf, 3.2, 16)
    n = 5
    def shp(u):
        out = []
        for x, y in pl:
            f = smooth(x1 - lf - 2.5, x1, x)
            a = 1 - smooth(x0, x0 + la + 1.5, x)
            out.append((x + fwd_rake * u * f + aft_rake * u * a, y * (1 - tumble * u / w), lerp(z0, z1, u)))
        return out
    loft(name + '_glass', [shp(i / n) for i in range(n + 1)], 'glass', 'super', caps=False)
    loft(name + '_sill', [[(x * 1, y * 1.006, z) for x, y, z in shp(u)] for u in (0, .05)], 'dark', 'super', caps=False)
    loft(name + '_head', [[(x * 1, y * 1.006, z) for x, y, z in shp(u)] for u in (.93, 1)], 'dark', 'super', caps=False)
    if door:
        # Проём на левом борту: убираем стекло и порог
        for o, layer in parts[-3:-1]:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > w * .8 and door[0] < f.calc_center_median().x < door[1]], context='FACES')
            bm.to_mesh(o.data)
            bm.free()
    b, t = shp(0), shp(1)
    acc = mull
    for i in range(len(b)):
        j = (i + 1) % len(b)
        d = math.dist(b[i], b[j])
        acc += d
        if acc >= mull:
            acc = 0
            tube(name + '_mull', [b[i], t[i]], .028, 'dark', 'super', 4)
    pf = [(x, y) for x, y, _ in ring(pl, 0, .06)]
    loft(name + '_floor', [[(x, y, z0 + .01) for x, y in pf], [(x, y, z0 + .03) for x, y in pf]], 'walnut', 'cabins')


def rail(name, pts, h=.95, post=1.5, glass=True, layer='deck'):
    """Леер: стойки, поручень из тика, стеклянные панели."""
    P = [Vector(p) for p in pts]
    tube(name, [p + Vector((0, 0, h)) for p in P], .032, 'teak', layer, 8)
    acc = post
    for i, p in enumerate(P):
        if i:
            acc += (p - P[i - 1]).length
        if acc >= post or i == len(P) - 1:
            acc = 0
            tube(name + '_post', [p, p + Vector((0, 0, h - .02))], .017, 'steel', layer, 8)
    if glass:
        vs, fs = [], []
        for p in P:
            vs += [p + Vector((0, 0, .09)), p + Vector((0, 0, h - .12))]
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(P) - 1)]
        add(name + '_glass', vs, fs, 'clear', layer)
    else:
        for k in (.33, .63):
            tube(name + '_wire', [p + Vector((0, 0, h * k)) for p in P], .008, 'steel', layer, 6)


def dense(pts, step=.3):
    out = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / step))
        out += [a.lerp(b, i / n) for i in range(n)]
    return out + [Vector(pts[-1])]


def edge(x0, x1, w, la, lf, inset, z, xmax):
    """Кромка палубы от правого борта через корму к левому, до xmax."""
    r = ring(plan(x0, x1, w, la, lf, 2.6, 18), z, inset)
    n = len(r) // 2
    top = [p for p in r[:n + 1] if p[0] <= xmax]
    return [(x, -y, z) for x, y, z in top[::-1]][:-1] + top


def stairs(x0, x1, y, z0, z1, w=.85, n=12):
    for i in range(n):
        u = (i + 1) / n
        box('tread', (lerp(x0, x1, u), y, lerp(z0, z1, u) - .025), (.3, w, .05), 'teak', 'deck', .012)
        box('stepled', (lerp(x0, x1, u) - .13, y, lerp(z0, z1, u) - .06), (.012, w * .8, .016), 'light', 'deck')
    for s in (1, -1):
        yy = y + s * (w / 2 + .02)
        prism('stringer', [(x0, z0 + .02), (x0 + .25, z0 + .02), (x1 + .12, z1 - .12), (x1 + .12, z1 - .02), (x1 - .1, z1 - .02), (x0, z0 + .2)], yy - .02, yy + .02, 'pearl', 'deck')
        tube('stairrail', [(x0 + .1, yy, z0), (x0 + .1, yy, z0 + .95), (x1, yy, z1 + .95), (x1, yy, z1)], .02, 'steel', 'deck')


def superstructure():
    W2, W3 = 4.33, 3.95
    house('main', -10.8, 5.6, 3.12, MAIN, UPPER - .3, .4, .5, 1.1, 0, .08)
    for s in (1, -1):
        box('main_bulk', (3.3, s * 3.45, 3.7), (.12, .8, 2.2), 'pearl', 'super', .02)
    up = slab('upper', -15.6, 4.9, W2 - .14, 1.7, .05, UPPER, .36)
    cut(up, (-11.55, 2.55, UPPER), (2.9, .95, 1.2))
    # Фальшборт верхней палубы продолжает линию корпуса
    for s in (1, -1):
        prism('upper_blade', [(-7.6, 4.98), (-5.2, 5.72), (-3.6, 5.93), (5.3, 5.9), (3.0, 4.66), (-4.5, 4.70)], lambda x, z: s * (W2 - .13), lambda x, z: s * (W2 + .045 - .25 * max(0, 4.95 - z)), 'pearl', 'super', .025)
        label('MERIDIAN 42', (1.0, s * (W2 + .05), 5.36), .27, (math.pi / 2, 0, 0 if s < 0 else math.pi), layer='super')
        # Диагональная стойка надстройки
        prism('main_fin', [(-12.4, MAIN), (-11.5, MAIN), (-8.6, 4.78), (-10.4, 4.78)], s * 3.1, s * 3.26, 'pearl', 'super', .03)
        prism('upper_fin', [(-8.9, UPPER), (-7.9, UPPER), (-5.1, 7.58), (-7.1, 7.58)], s * 3.06, s * 3.2, 'dark', 'super', .03)
    house('bridge', -8.6, 7.6, 3.05, UPPER, SUN - .3, 2.6, .5, 1.2, .75, .12, door=(2.8, 3.95))
    for x in (2.82, 3.91):
        tube('door_frame', [(x, 3.05, UPPER), (x, 2.95, SUN - .34)], .035, 'brass', 'super', 8)
    box('door_sill', (3.36, 3.05, UPPER + .012), (1.1, .16, .02), 'brass', 'super')
    sun = slab('sun', -12.6, 9.6, W3, 1.6, 4.2, SUN, .34)
    cut(sun, (-7.9, -2.35, SUN), (2.9, .95, 1.2))
    for s in (1, -1):
        prism('sun_blade', [(-6.4, 7.80), (-4.2, 8.36), (-2.8, 8.52), (3.6, 8.40), (5.0, 7.88), (4.0, 7.56), (-4.0, 7.56)], s * (W3 - .13), s * (W3 + .04), 'pearl', 'super', .025)
    # Хардтоп с ламелями
    pl = plan(-6.2, 4.4, 2.9, 1.2, 2.6, 2.6, 18)
    z = 10.42
    top = loft('hardtop', [ring(pl, z - .2, .5), ring(pl, z - .17, .42), ring(pl, z - .04, .02), ring(pl, z, 0), ring(pl, z + .05, .1), ring(pl, z + .09, .6)], 'dark', 'super', angle=25)
    cut(top, (-3.9, 0, z), (2.4, 3.6, 1))
    for i in range(12):
        box('louvre', (-5.0 + i * .2, 0, z - .03), (.17, 3.6, .022), 'dark', 'super', .005, pitch=.5)
    tube('hardtop_led', [(x, y, z - .204) for x, y, _ in ring(pl, 0, .72)], .014, 'light', 'super', 6, True)
    for s in (1, -1):
        prism('arch', [(-5.4, SUN), (-4.0, SUN), (-1.5, z - .15), (-3.2, z - .15)], s * 2.38, s * 2.56, 'dark', 'super', .04)
        prism('arch', [(3.1, SUN), (3.7, SUN), (1.9, z - .15), (1.0, z - .15)], s * 2.38, s * 2.52, 'dark', 'super', .04)
    # Ветровое стекло солнечной палубы
    ws = [p for p in ring(plan(-6, 6.0, 3.0, 1, 3, 2.6, 18), 0, 0) if p[0] > 3.2]
    ws.sort(key=lambda p: math.atan2(p[1], p[0] - 2))
    n = len(ws)
    add('windscreen', [(x, y, SUN + .02) for x, y, _ in ws] + [(x - .5, y * .96, SUN + 1.25) for x, y, _ in ws], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'glass', 'super')
    tube('windscreen_rail', [(x - .5, y * .96, SUN + 1.26) for x, y, _ in ws], .025, 'steel', 'super')
    # Пиллерсы
    for s in (1, -1):
        tube('pillar', [(-13.6, s * 3.3, MAIN), (-13.6, s * 3.3, UPPER - .34)], .055, 'steel', 'super', 14)
        tube('pillar', [(-11.6, s * 3.5, UPPER), (-11.6, s * 3.5, SUN - .32)], .05, 'steel', 'super', 14)
    rail('rail_upper', dense(edge(-15.6, 6.2, W2 - .14, 1.7, .05, .14, UPPER, -6.4)))
    rail('rail_well', [(-13.1, 2.0, UPPER), (-10.0, 2.0, UPPER)], glass=False)
    rail('rail_well', [(-9.4, -1.8, SUN), (-6.4, -1.8, SUN)], glass=False)
    rail('rail_sun', dense(edge(-12.6, 9.6, W3, 1.6, 4.2, .14, SUN, -5.0)))


def mast():
    z = 10.5
    prism('mast', [(-2.6, z), (-.6, z), (-1.25, 12.5), (-1.45, 14.3), (-1.75, 14.3), (-2.0, 12.4)], -.16, .16, 'dark', 'super', .05)
    prism('mast_wing', [(-1.6, 11.75), (.65, 11.95), (.65, 12.03), (-1.6, 12.02)], -.28, .28, 'dark', 'super', .03)
    prism('mast_wing', [(-1.6, 12.95), (.05, 13.1), (.05, 13.16), (-1.6, 13.16)], -.2, .2, 'dark', 'super', .02)
    box('spreader', (-1.6, 0, 12.75), (.2, 3.3, .07), 'dark', 'super', .03)
    for x, zz, l in ((.4, 12.03, 2.1), (-.15, 13.16, 1.4)):
        lathe('radar', (x, 0, zz), [(.16, 0), (.16, .16), (.1, .2)], 'pearl', 'super')
        box('radar_bar', (x, 0, zz + .27), (.14, l, .1), 'pearl', 'super', .04, .5)
    dome = lambda r: [(r * .75, 0), (r * .98, r * .35)] + [(r * math.cos(a), r * .7 + r * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(8)]] + [(.01, r * 1.7)]
    for s in (1, -1):
        lathe('dome', (-3.6 + 1.6, s * 1.55, 10.5), dome(.42), 'pearl', 'super', 28)
        lathe('dome', (-1.6, s * 1.45, 12.79), dome(.2), 'pearl', 'super', 20)
        tube('whip', [(-.9, s * 1.9, 10.45), (-1.3, s * 1.95, 14.6)], .012, 'pearl', 'super', 6)
        lathe('navside', (5.6, s * 3.75, 8.02), [(.05, 0), (.05, .1)], 'navgreen' if s < 0 else 'navred', 'super', 12)
        lathe('horn', (1.6, s * .5, 10.56), [(.03, 0), (.04, .3), (.1, .45)], 'steel', 'super', 14, 'x')
    lathe('masthead', (-1.6, 0, 14.3), [(.05, 0), (.05, .12)], 'light', 'super', 12)
    tube('whip', [(-1.6, 0, 14.4), (-1.6, 0, 15.6)], .012, 'steel', 'super', 6)
    # Флаг верфи
    F = [(i / 14, j / 8) for i in range(15) for j in range(9)]
    fl = add('flag', [(-17.12 - .04 - u * .8, .07 * math.sin(u * 7 + v) * u, 4.9 - v * .5 - u * .14) for u, v in F], [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(14) for j in range(8)], 'flag', 'deck')
    for l in fl.data.loops:
        c = fl.data.vertices[l.vertex_index].co
        u = (-17.16 - c.x) / .8
        fl.data.uv_layers[0].data[l.index].uv = (u, 1 - (4.9 - c.z - u * .14) / .5)
    tube('flagstaff', [(-16.35, 0, 3.4), (-17.2, 0, 5.0)], .022, 'teak', 'deck')


def sofa(c, l, d=.95, rot=0, back=True, mat='cushion', layer='deck', base='pearl'):
    """Диван вдоль локальной оси y, спинка со стороны -x."""
    cr, sr = math.cos(rot), math.sin(rot)
    at = lambda x, y, z: (c[0] + x * cr - y * sr, c[1] + x * sr + y * cr, c[2] + z)
    box('sofa_base', at(0, 0, .13), (d - .08, l - .08, .22), base, layer, .03, rot)
    n = max(1, round(l / .95))
    for i in range(n):
        y = -l / 2 + l / n * (i + .5)
        box('sofa_seat', at(.06, y, .34), (d - .12, l / n - .015, .2), mat, layer, .06, rot, 3)
        if back:
            box('sofa_back', at(-d / 2 + .14, y, .62), (.22, l / n - .03, .42), mat, layer, .09, rot, 3)
            if i % 2 == 0:
                box('pillow', at(-d / 2 + .32, y, .6), (.13, .42, .36), 'navyfab', layer, .06, rot, 3)


def table(c, s, layer='deck', h=.74, top='teak'):
    box('table_top', (c[0], c[1], c[2] + h - .03), (s[0], s[1], .06), top, layer, .025)
    box('table_leg', (c[0], c[1], c[2] + h / 2 - .03), (s[0] * .45, min(.35, s[1] * .4), h - .06), 'brass', layer, .02)


def chair(c, rot, layer='deck'):
    cr, sr = math.cos(rot), math.sin(rot)
    at = lambda x, y, z: (c[0] + x * cr - y * sr, c[1] + x * sr + y * cr, c[2] + z)
    box('chair_seat', at(0, 0, .43), (.48, .48, .1), 'cushion', layer, .04, rot)
    box('chair_back', at(-.23, 0, .68), (.07, .46, .42), 'cushion', layer, .03, rot)
    for x in (-.2, .2):
        for y in (-.2, .2):
            tube('chair_leg', [at(x, y, .4), at(x * 1.15, y * 1.1, 0)], .014, 'steel', layer, 6)


def lounger(c, rot=0, layer='deck'):
    cr, sr = math.cos(rot), math.sin(rot)
    at = lambda x, y, z: (c[0] + x * cr - y * sr, c[1] + x * sr + y * cr, c[2] + z)
    box('lounger_base', at(0, 0, .2), (1.95, .68, .06), 'teak', layer, .02, rot)
    box('lounger_pad', at(.28, 0, .29), (1.35, .66, .13), 'cushion', layer, .05, rot, 3)
    box('lounger_head', at(-.68, 0, .45), (.72, .66, .13), 'cushion', layer, .05, rot, 3, .55)
    box('towel', at(.75, 0, .37), (.35, .3, .06), 'navyfab', layer, .025, rot)
    for x in (-.8, .8):
        box('lounger_leg', at(x, 0, .09), (.05, .6, .17), 'steel', layer, .01, rot)


def deck_furniture():
    main = plate('main_deck', -16.5, 5, MAIN, .12, 'teak', 'deck')
    fore = plate('fore_deck', 5, 20.3, UPPER, .12, 'teak', 'deck', .08)
    # Кормовой кокпит
    sofa((-15.55, 0, MAIN), 4.4)
    table((-14.1, 0, MAIN), (.9, 2.4), h=.5)
    for y in (-.95, .95):
        sofa((-12.75, y, MAIN), 1.0, .9, math.pi)
    lathe('tray', (-14.1, .5, MAIN + .5), [(.24, 0), (.25, .03), (.235, .03), (.23, .012)], 'brass', 'deck', 28)
    for dx, dy in ((-.08, .44), (.09, .52), (-.02, .62)):
        lathe('cup', (-14.1 + dx, dy, MAIN + .515), [(.028, 0), (.036, .03), (.038, .08)], 'linen', 'deck', 16)
    box('book', (-14.05, -.45, MAIN + .52), (.24, .32, .035), 'navyfab', 'deck', .005, .3)
    for y in (-2.0, 2.0):
        box('lantern', (-15.1, y + (.75 if y > 0 else -.75) * .6, MAIN + .02), (.2, .2, .03), 'brass', 'deck')
        lathe('lantern_glow', (-15.1, y * 1.225, MAIN + .035), [(.05, 0), (.05, .16)], 'light', 'deck', 14)
        for px in (-.09, .09):
            for py in (-.09, .09):
                tube('lantern_post', [(-15.1 + px, y * 1.225 + py, MAIN + .03), (-15.1 + px, y * 1.225 + py, MAIN + .36)], .008, 'brass', 'deck', 6)
        box('lantern_top', (-15.1, y * 1.225, MAIN + .37), (.2, .2, .02), 'brass', 'deck')
    # Столовая на верхней палубе
    table((-12.6, -.4, UPPER), (2.0, 1.15))
    for i in range(3):
        for s in (1, -1):
            chair((-13.25 + i * .65, -.4 + s * .86, UPPER), -s * math.pi / 2)
    sofa((-14.75, 0, UPPER), 3.4)
    for i, x in enumerate((-13.2, -12.6, -12.0)):
        for s in (1, -1):
            lathe('plate', (-13.25 + i * .65, -.4 + s * .36, UPPER + .74), [(.07, 0), (.135, .012), (.13, .016), (.07, .006)], 'linen', 'deck', 28)
            box('napkin', (-13.25 + i * .65 + .2, -.4 + s * .36, UPPER + .745), (.07, .17, .008), 'navyfab', 'deck')
        lathe('vase' if i == 1 else 'glassware', (x, -.4, UPPER + .74), [(.05, 0), (.075, .08), (.045, .17), (.055, .2)], 'brass' if i == 1 else 'clear', 'deck', 14)
    # Солнечная палуба: джакузи, бар, шезлонги
    lathe('spa', (-9.9, .9, SUN), [(1.25, 0), (1.25, .5), (1.2, .56), (.98, .56), (.95, .46)], 'pearl', 'deck', 40)
    lathe('spa_rim', (-9.9, .9, SUN + .555), [(1.27, 0), (1.27, .035), (.97, .035), (.97, 0)], 'teak', 'deck', 40, caps=False)
    lathe('spa_water', (-9.9, .9, SUN + .40), [(.97, .08), (.97, .1)], 'pool', 'deck', 40)
    for i in range(3):
        lounger((-11.3 + (0 if i < 2 else 0), -1.0 - i * .95 + .2, SUN)) if i < 2 else None
    box('bar', (-1.6, 0, SUN + .52), (.7, 2.6, 1.04), 'walnut', 'deck', .02)
    box('bar_top', (-1.65, 0, SUN + 1.07), (.95, 2.8, .06), 'pearl', 'deck', .02)
    box('bar_led', (-2.0, 0, SUN + 1.02), (.015, 2.4, .02), 'light', 'deck')
    for y in (-.9, -.3, .3, .9):
        lathe('stool', (-2.55, y, SUN), [(.2, 0), (.2, .02), (.025, .04), (.025, .7), (.19, .72), (.2, .8), (.17, .82)], 'brass', 'deck', 20)
        lathe('stool_pad', (-2.55, y, SUN + .8), [(.19, 0), (.2, .05), (.16, .08)], 'cushion', 'deck', 20)
    for s in (1, -1):
        sofa((1.6, s * 1.75, SUN), 2.6, .95, -s * math.pi / 2)
        lounger((6.4 - .4, s * 1.0, SUN), math.pi)
    table((1.6, 0, SUN), (1.5, .9), h=.5)
    # Носовая зона
    sofa((9.6, 0, UPPER), 3.4, 1.0)
    table((10.9, 0, UPPER), (.8, 1.7), h=.5)
    box('sunpad_base', (13.1, 0, UPPER + .16), (2.4, 3.0, .32), 'pearl', 'deck', .05)
    for i in range(3):
        box('sunpad', (13.1, -.98 + i * .98, UPPER + .39), (2.3, .95, .18), 'cushion', 'deck', .07, seg=3)
        box('sunpad_head', (12.15, -.98 + i * .98, UPPER + .53), (.4, .85, .14), 'cushion', 'deck', .06, seg=3)
    for s in (1, -1):
        lathe('windlass', (17.2, s * .5, UPPER), [(.22, 0), (.22, .1), (.12, .16), (.1, .36), (.17, .42), (.17, .48)], 'steel', 'deck', 24)
        tube('chain', [(17.2, s * .5, UPPER + .12), (18.2, s * .36, UPPER + .05), (18.6, s * .3, UPPER - .05)], .035, 'steel', 'deck')
        for x in (15.8, 7.4):
            y = s * (Y(x, UPPER) - .42)
            for d in (-.14, .14):
                lathe('cleat', (x + d, y, UPPER), [(.045, 0), (.035, .1)], 'steel', 'deck', 12)
            tube('cleat_bar', [(x - .32, y, UPPER + .12), (x + .32, y, UPPER + .12)], .035, 'steel', 'deck')
        for i in range(9):
            x = -9.5 + i * 1.5
            lathe('spot', (x, s * 3.7, UPPER - .37), [(.05, 0), (.05, .012)], 'light', 'super', 12)
    box('hatch', (15.2, 0, UPPER + .05), (.8, .8, .1), 'hullglass', 'deck', .03)
    # Лееры на носу поверх фальшборта
    for s in (1, -1):
        pts = [(x, s * max(.05, Y(x, sheer(x)) - .08), sheer(x) + .05) for x in [7 + i * .3 for i in range(46)]]
        rail('bow_rail', pts, .42, 1.6, False)
    stairs(-13.3, -10.15, 2.55, MAIN, UPPER)
    stairs(-9.6, -6.5, -2.35, UPPER, SUN)


def interiors():
    # Салон главной палубы
    box('core', (-2.2, 0, 3.68), (3.2, 2.2, 2.1), 'walnut', 'cabins', .02)
    sofa((-8.4, -1.6, MAIN), 3.6, .95, math.pi / 2, layer='cabins')
    sofa((-8.4, 1.6, MAIN), 2.8, .95, -math.pi / 2, layer='cabins')
    table((-8.4, 0, MAIN), (1.4, .9), 'cabins', .42, 'walnut')
    table((-5.2, 0, MAIN), (1.1, 2.4), 'cabins', .74, 'walnut')
    for i in range(3):
        for s in (1, -1):
            chair((-5.2 + s * .85, -.8 + i * .8, MAIN), math.pi if s > 0 else 0, 'cabins')
    # Каюта владельца во всю ширину
    box('owner_wall', (5.9, 0, 3.7), (.08, 7.0, 2.05), 'walnut', 'cabins', .01)
    bed((7.4, 0, MAIN), 2.0)
    plate('owner_floor', 5.02, 14.5, MAIN, .06, 'walnut', 'cabins', .3)
    for x0, n, y, z in ((-9.2, 7, 1.7, UPPER - .4), (-9.2, 7, -1.7, UPPER - .4), (-6.6, 6, 1.6, SUN - .38), (-6.6, 6, -1.6, SUN - .38)):
        for i in range(n):
            lathe('downlight', (x0 + i * 2, y, z), [(.09, 0), (.09, .015)], 'light', 'cabins', 12)
    for x0, x1, y, z in ((-9.0, 4.6, 1.1, UPPER - .39), (-6.4, 2.2, 1.1, SUN - .37)):
        for s in (1, -1):
            box('ceiling', ((x0 + x1) / 2, s * y, z), (x1 - x0, .55, .02), 'ceiling', 'cabins')
    for i in range(5):
        box('art', (-3.4 + i * .6, 0, 3.9), (.34, 2.24, .9), 'brass' if i % 2 else 'linen', 'cabins', .01)
    # Мостик
    box('console', (6.0, 0, UPPER + .5), (.75, 3.6, .95), 'dark', 'cabins', .08)
    for y in (-1.25, -.42, .42, 1.25):
        box('screen_back', (5.78, y, UPPER + 1.13), (.04, .78, .48), 'dark', 'cabins', .01, pitch=.35)
        c, a = (5.745, y, UPPER + 1.13), .35
        q = [(c[0] + v * math.sin(a), y - u, c[2] + v * math.cos(a)) for u, v in ((-.36, -.21), (.36, -.21), (.36, .21), (-.36, .21))]
        sc = add('screen', q, [(3, 2, 1, 0)], 'uwscreen', 'cabins', recalc=False)
        for l in sc.data.loops:
            v = sc.data.vertices[l.vertex_index].co
            sc.data.uv_layers[0].data[l.index].uv = ((y + .36 - v.y) / .72, (v.z - c[2]) / math.cos(a) / .42 + .5)
    # Штурвал, рычаги хода и поручень консоли
    ring_ = [(5.48 + .05 * math.sin(k), .19 * math.cos(k), UPPER + .98 + .19 * math.sin(k)) for k in [2 * math.pi * i / 28 for i in range(28)]]
    tube('wheel', ring_, .017, 'walnut', 'cabins', 10, True)
    for k in (0, 1, 2):
        a = 2 * math.pi * k / 3 + math.pi / 2
        tube('spoke', [(5.5, 0, UPPER + .98), (5.48 + .05 * math.sin(a), .19 * math.cos(a), UPPER + .98 + .19 * math.sin(a))], .011, 'steel', 'cabins')
    tube('wheel_axis', [(5.49, 0, UPPER + .98), (5.68, 0, UPPER + .93)], .03, 'steel', 'cabins', 12)
    for y in (-.42, -.34):
        tube('throttle', [(5.7, y, UPPER + .97), (5.6, y, UPPER + 1.13)], .012, 'steel', 'cabins')
        lathe('knob', (5.6, y, UPPER + 1.12), [(.012, 0), (.026, .02), (.02, .045)], 'brass', 'cabins', 12)
    tube('console_rail', [(5.58, -1.7, UPPER + .86), (5.58, 1.7, UPPER + .86)], .018, 'brass', 'cabins')
    for y in (-.75, .75):
        lathe('helm_leg', (4.5, y, UPPER), [(.22, 0), (.06, .04), (.06, .5)], 'steel', 'cabins', 16)
        box('helm_seat', (4.5, y, UPPER + .58), (.6, .6, .16), 'cushion', 'cabins', .06, seg=3)
        box('helm_back', (4.22, y, UPPER + 1.0), (.15, .56, .8), 'cushion', 'cabins', .06, seg=3)
    box('bridge_wall', (2.6, 0, 6.3), (.1, 5.2, 2.3), 'walnut', 'cabins', .01)
    sofa((-6.9, 1.3, UPPER), 2.4, .95, -math.pi / 2, layer='cabins')
    box('sky_core', (-1.2, 0, 6.3), (3.2, 2.0, 2.3), 'walnut', 'cabins', .02)
    # Нижняя палуба: четыре гостевые каюты
    z = .1
    xs = [lerp(-7.4, 12, i / 40) for i in range(41)]
    top = [(x, max(.2, Y(x, z) - .25)) for x in xs]
    pl = top + [(x, -y) for x, y in top[::-1]]
    loft('lower_floor', [[(x, y, z - .08) for x, y in pl], [(x, y, z) for x, y in pl]], 'walnut', 'cabins')
    for x in (-7.4, -2.6, 2.2, 7.0, 11.4):
        w = Y(x, 1) - .3
        for s in (1, -1):
            box('partition', (x, s * (w + .5) / 2, z + 1.05), (.07, w - .5, 2.1), 'linen', 'cabins', .01)
    for s in (1, -1):
        box('corridor', (2, s * .5, z + 1.05), (18.8, .06, 2.1), 'walnut', 'cabins', .005)
        for x in (-5.0, -.2, 4.6):
            bed((x, s * 2.15, z), 1.5, s)
        bed((8.7, s * 1.5, z), .95, s)


def bed(c, w, side=0):
    """side 0 — изголовье к корме, ±1 — изголовье к борту"""
    x, y, z = c
    if side == 0:
        box('bed', (x, y, z + .22), (2.1, w, .4), 'walnut', 'cabins', .03)
        box('mattress', (x, y, z + .5), (2.0, w - .06, .24), 'linen', 'cabins', .07, seg=3)
        box('throw', (x + .6, y, z + .58), (.6, w, .12), 'navyfab', 'cabins', .04)
        box('headboard', (x - 1.1, y, z + .7), (.12, w + 1.2, 1.2), 'cushion', 'cabins', .05)
        for s in (1, -1):
            box('bed_pillow', (x - .75, y + s * w / 4, z + .68), (.42, w / 2 - .12, .16), 'linen', 'cabins', .07, seg=3)
            lathe('lamp', (x - .85, y + s * (w / 2 + .35), z + .75), [(.1, 0), (.07, .22)], 'light', 'cabins', 14)
    else:
        box('bed', (x, y, z + .2), (w, 1.95, .36), 'walnut', 'cabins', .03)
        box('mattress', (x, y, z + .45), (w - .06, 1.88, .22), 'linen', 'cabins', .07, seg=3)
        box('throw', (x, y - side * .55, z + .53), (w, .5, .11), 'navyfab', 'cabins', .04)
        box('bed_pillow', (x, y + side * .7, z + .62), (w * .8, .36, .15), 'linen', 'cabins', .07, seg=3)
        lathe('lamp', (x + w / 2 + .3, y + side * .75, z + .7), [(.09, 0), (.06, .2)], 'light', 'cabins', 14)
        box('nightstand', (x + w / 2 + .3, y + side * .75, z + .35), (.4, .4, .68), 'walnut', 'cabins', .02)


def frames():
    # Шпангоуты, стрингеры, киль и переборки
    def zs_at(x):
        return min(sheer(x) - .25, UPPER - .2)
    def zk_at(x):
        return keel((x - L_AFT) / (18.0 - L_AFT))
    x = -20
    while x <= 17.6:
        zk, zt = zk_at(x) + .06, zs_at(x)
        zs = [lerp(zk, .3, (i / 14) ** 1.6) for i in range(15)] + [lerp(.3, zt, i / 10) for i in range(1, 11)]
        for s in (1, -1):
            out = [(x, s * max(0, Y(x, z) - .05), z) for z in zs]
            inn = [(x, s * max(0, Y(x, z) - .27), z + (.2 if z < -.4 else 0)) for z in zs]
            n, d = len(zs), .035
            vs = [(p[0] - d, p[1], p[2]) for p in out] + [(p[0] - d, p[1], p[2]) for p in inn] + [(p[0] + d, p[1], p[2]) for p in out] + [(p[0] + d, p[1], p[2]) for p in inn]
            fs = []
            for i in range(n - 1):
                fs += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
            add('rib', vs, fs, 'alu', 'frames', flat=True)
        x += 1.05
    for z in (-1.0, -.4, .4, 1.3, 2.3, 3.3):
        for s in (1, -1):
            pts = [(q, s * (Y(q, z) - .1), z) for q in [lerp(-20, 17.2, i / 70) for i in range(71)] if z < zs_at(q) and z > zk_at(q) + .1]
            tube('stringer_h', pts, .045, 'alu', 'frames', 4)
    tube('keel', [(q, 0, zk_at(q) + .1) for q in [lerp(-20, 17.8, i / 60) for i in range(61)]], .13, 'alu', 'frames', 4)
    for x in (-16.4, -8.2, 12.2):
        zk = zk_at(x) + .1
        half = [(Y(x, z) - .1, z) for z in [lerp(zk, 2.45, i / 24) for i in range(25)]]
        pl = half + [(-y, z) for y, z in half[::-1]]
        n = len(pl)
        add('bulkhead', [(x - .02, y, z) for y, z in pl] + [(x + .02, y, z) for y, z in pl], [list(range(n)), list(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'alu', 'frames', flat=True)
        for z in (.3, 1.2, 2.1):
            box('stiffener', (x + .05, 0, z), (.06, 7.2, .05), 'alu', 'frames')


def engines():
    for s in (1, -1):
        y, z = s * 1.65, -.15
        box('block', (-11.6, y, z + .15), (2.7, .8, .8), 'engine', 'engines', .06)
        box('sump', (-11.6, y, z - .4), (2.4, .55, .35), 'dark', 'engines', .06)
        for v in (1, -1):
            for i in range(6):
                box('head', (-12.7 + i * .44, y + v * .38, z + .68), (.38, .42, .3), 'engine', 'engines', .04)
                lathe('injector', (-12.7 + i * .44, y + v * .42, z + .8), [(.05, 0), (.05, .1)], 'brass', 'engines', 10)
            tube('manifold', [(-12.9, y + v * .14, z + .9), (-10.3, y + v * .14, z + .9)], .09, 'steel', 'engines', 14)
            tube('fuel', [(-12.9, y + v * .6, z + .5), (-10.3, y + v * .6, z + .5)], .02, 'brass', 'engines')
            lathe('turbo', (-13.2, y + v * .32, z + .75), [(.1, -.16), (.24, -.08), (.25, .06), (.12, .16)], 'steel', 'engines', 22, 'x')
            tube('exhaust', [(-13.3, y + v * .32, z + .8), (-13.8, y + v * .3, z + 1.1), (-14.6, y + v * .15, z + 1.15), (-16, y, z + .9)], .12, 'steel', 'engines', 14)
        lathe('flywheel', (-10.15, y, z + .1), [(.42, -.08), (.42, .08)], 'dark', 'engines', 30, 'x')
        for i in range(4):
            lathe('filter', (-12.3 + i * .3, y - s * .52, z + .02), [(.08, 0), (.09, .05), (.09, .28), (.06, .32)], 'pearl', 'engines', 16)
        box('gearbox', (-13.5, y, z - .1), (.75, .6, .75), 'dark', 'engines', .08)
        for o in (.5, -.5):
            box('bed_rail', (-11.8, y + o, z - .58), (4.2, .12, .22), 'alu', 'engines', .01)
        # Валопровод, винт, руль
        a, b = Vector((-13.8, y, z - .25)), Vector((-18.35, y, -1.52))
        tube('shaft', [a, b], .06, 'steel', 'engines', 14)
        lathe('hub', (-18.45, y, -1.54), [(.03, -.28), (.12, -.1), (.13, .15)], 'bronze', 'engines', 18, 'x')
        for k in range(5):
            prop_blade((-18.4, y, -1.54), 2 * math.pi * k / 5, .62, s)
        tube('strut', [(-18.0, y, -1.42), (-17.7, y + .3 * s, -.75)], .05, 'bronze', 'engines')
        prism('rudder', [(-19.5, -.75), (-18.95, -.75), (-19.05, -2.0), (-19.4, -2.0)], y - .045, y + .045, 'bronze', 'engines', .02)
        # Генератор и танки
        box('genset', (-9.0 + .1, s * 2.7, .15), (1.3, .8, .9), 'pearl', 'engines', .06)
        for i in range(5):
            box('genset_vent', (-9.3 + i * .18, s * 2.29, .2), (.1, .02, .5), 'dark', 'engines')
        box('tank', (-6.3, s * 1.8, -.95), (2.8, 2.2, .8), 'alu', 'engines', .1)
        # Стабилизаторы
        prism('stabilizer', [(-1.6, -1.35), (-.3, -1.35), (-.6, -2.05), (-1.5, -2.05)], s * 3.0, s * 3.12, 'pearl', 'engines', .02)


def prop_blade(c, a, r, hand):
    vs, fs, n, m = [], [], 8, 5
    for i in range(n + 1):
        u = i / n
        rad = lerp(.1, r, u)
        ch = .34 * math.sin(math.pi * lerp(.18, .97, u)) ** .7
        pitch = lerp(1.05, .42, u)
        for j in range(m + 1):
            q = (j / m - .5) * ch
            w = a + hand * (q * math.cos(pitch) / rad + .35 * u * u)
            vs.append((c[0] + q * math.sin(pitch), c[1] + rad * math.cos(w), c[2] + rad * math.sin(w)))
    for i in range(n):
        for j in range(m):
            k = i * (m + 1) + j
            fs.append((k, k + 1, k + m + 2, k + m + 1))
    ob = add('prop', vs, fs, 'bronze', 'engines')
    md = ob.modifiers.new('s', 'SOLIDIFY')
    md.thickness = .02
    ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()


textured('uwscreen', HERE + '/tex/screen.png', (1, 1), .3, bump=0)

hull(); bulwark(); hull_details(); stern(); superstructure(); mast()
deck_furniture(); interiors(); frames(); engines()

# Одна сетка на пару «слой + материал»: меньше вызовов отрисовки на сайте
bpy.context.view_layer.update()
groups = {}
for ob, layer in parts:
    names = [m.name for m in ob.data.materials]
    for k, name in enumerate(names):
        o = ob
        if len(names) > 1:
            o = ob.copy()
            o.data = ob.data.copy()
            bpy.context.scene.collection.objects.link(o)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES')
            bm.to_mesh(o.data)
            bm.free()
            o.data.materials.clear()
            o.data.materials.append(bpy.data.materials[name])
        groups.setdefault((layer, name), []).append(o)
    if len(names) > 1:
        bpy.data.objects.remove(ob)
total = 0
for (layer, mat), obs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        for p in o.data.polygons:
            p.material_index = 0
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = f'{layer}__{mat}'
    col = bpy.data.collections.get(layer) or bpy.data.collections.new(layer)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    bpy.context.scene.collection.objects.unlink(o)
    col.objects.link(o)
    o.data.calc_loop_triangles()
    total += len(o.data.loop_triangles)
    print(f'{o.name:24} {len(o.data.loop_triangles)}')
print('ИТОГО треугольников', total, 'сеток', len(groups))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/yacht.blend')
