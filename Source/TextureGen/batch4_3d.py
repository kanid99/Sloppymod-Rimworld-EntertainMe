"""Shadow lantern theater, dreamloop holotheater, armillary sphere, tabletop
orrery and grand orrery, modelled in 3D and drawn the way vanilla furniture
is (fitness.render with fitness.RW_UP; see fitness.RW_K).

The clockwork pieces turn all the time, so their moving parts are the
always-running overlay: the building's own texture is only what stands
still, and each frame is a full render of the whole thing at that moment,
which covers the base exactly. The grand orrery's glass dome is laid over
its frames as see-through facets.

Model coordinates are tiles, facing south: x across, y north, z up, from the
footprint's centre. Each build returns (drawSize, drawOffset) for the defs.
"""

import math
import os

from PIL import Image

import fitness
from fitness import Solid, box, cyl, hexa, rod, tex_quad, FACINGS, RW_UP, S

D = fitness._t_darker
L = fitness._t_lighter


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def _opaque():
    return Image.new("RGBA", (4, 4), (255, 255, 255, 255))


def _fit(models):
    return fitness.fit_canvas(models)


def sphere(c, r, colour, n=10):
    """A ball: n bands of latitude, 2n of longitude."""
    faces = []
    for i in range(n):
        p0, p1 = -math.pi / 2 + math.pi * i / n, -math.pi / 2 + math.pi * (i + 1) / n
        for j in range(2 * n):
            t0, t1 = 2 * math.pi * j / (2 * n), 2 * math.pi * (j + 1) / (2 * n)

            def P(p, t):
                return (c[0] + r * math.cos(p) * math.cos(t), c[1] + r * math.cos(p) * math.sin(t), c[2] + r * math.sin(p))
            quad = [P(p0, t0), P(p0, t1), P(p1, t1), P(p1, t0)]
            faces.append(quad)
    return Solid(faces, colour)


def tube_ring(centre, e1, e2, r, tube, colour, n=40, sides=6):
    """A thin ring - the band of an armillary - as n short cylinders."""
    pts = [tuple(centre[k] + r * (math.cos(2 * math.pi * i / n) * e1[k] + math.sin(2 * math.pi * i / n) * e2[k])
                 for k in range(3)) for i in range(n + 1)]
    return [cyl(a, b, tube, colour, sides) for a, b in zip(pts, pts[1:])]


def _norm(v):
    l = math.sqrt(sum(a * a for a in v))
    return tuple(a / l for a in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _turn_about(v, axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    kv = _cross(axis, v)
    kd = sum(a * b for a, b in zip(axis, v))
    return tuple(v[i] * c + kv[i] * s + axis[i] * kd * (1 - c) for i in range(3))


def _basis(n):
    n = _norm(n)
    t = (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)
    e1 = _norm(_cross(n, t))
    return e1, _cross(n, e1)


# --------------------------------------------------------------------------- shadow lantern theater
SL_X = 0.92               # the posts, either end
SL_CLOTH = (0.80, 0.28, 1.10)    # half-width, foot, top


def _cloth(frame, back=False, total=10):
    import generate_textures as g
    c = g.Canvas(256, 128)
    (g.draw_shadow_theater_back if back else g.draw_shadow_theater)(c, frame, total)
    x0, y0, x1, y1 = g.CLOTH
    return _image(c).crop((x0, y0, x1, y1))


def shadow_theater_model():
    wood = (86, 60, 38, 255)
    frame_wood = (104, 74, 46, 255)
    hw, zb, zt = SL_CLOTH
    s = []
    for sx in (-1, 1):                                      # posts and their feet
        x = sx * SL_X
        s.append(box(x - 0.05, x + 0.05, -0.05, 0.05, 0.0, 1.26, wood))
        s.append(box(x - 0.07, x + 0.07, -0.22, 0.22, 0.0, 0.06, D(wood, 0.8)))
    s.append(box(-SL_X, SL_X, -0.04, 0.04, 0.02, 0.10, D(wood, 0.85)))          # foot rail
    s.append(box(-SL_X - 0.04, SL_X + 0.04, -0.05, 0.05, 1.20, 1.28, wood))    # top beam
    # The frame round the cloth.
    s.append(box(-hw - 0.05, hw + 0.05, -0.03, 0.03, zb - 0.05, zb, frame_wood))
    s.append(box(-hw - 0.05, hw + 0.05, -0.03, 0.03, zt, zt + 0.05, frame_wood))
    for sx in (-1, 1):
        s.append(box(sx * hw - 0.05 * (sx < 0), sx * hw + 0.05 * (sx > 0), -0.03, 0.03, zb, zt, frame_wood))
    e = 0.012
    s.append(tex_quad((-hw, -e, zt), (hw, -e, zt), (hw, -e, zb), (-hw, -e, zb), _cloth(None), "cloth"))
    s.append(tex_quad((hw, e, zt), (-hw, e, zt), (-hw, e, zb), (hw, e, zb), _cloth(None, back=True), "clothb"))
    # The lantern behind, on its stand: a box with the vaned drum on top.
    s.append(box(-0.03, 0.03, 0.28, 0.34, 0.0, 0.40, wood))
    s.append(box(-0.20, 0.20, 0.20, 0.42, 0.0, 0.04, D(wood, 0.8)))
    s.append(box(-0.15, 0.15, 0.22, 0.42, 0.40, 0.66, (74, 52, 34, 255)))
    s.append(tex_quad((-0.09, 0.219, 0.60), (0.09, 0.219, 0.60), (0.09, 0.219, 0.46), (-0.09, 0.219, 0.46),
                      Image.new("RGBA", (4, 4), (255, 226, 160, 255)), "lamp"))
    s.append(cyl((0, 0.32, 0.66), (0, 0.32, 0.86), 0.13, (150, 120, 80, 255), 10))
    s.append(cyl((0, 0.32, 0.86), (0, 0.32, 0.90), 0.15, D(wood, 0.8), 10))
    return s


def build_shadow_theater(out, total=10):
    solids = shadow_theater_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "ShadowLanternTheater_%s.png" % f))
    for i in range(total):
        p = float(i) / total
        lamp = int(200 + 50 * math.sin(2 * math.pi * p * 3))
        overlay = {"cloth": _cloth(i, total=total), "clothb": _cloth(i, back=True, total=total),
                   "lamp": Image.new("RGBA", (4, 4), (255, 232, 176, lamp))}
        for f in FACINGS:
            fitness.render(solids, f, size, origin, up=RW_UP, overlay=overlay).save(
                os.path.join(out, "ShadowLanternTheaterPlay%s_%d.png" % (f.capitalize(), i)))
    print("  ShadowLanternTheater + Play frames  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- dreamloop holotheater
def _lenses():
    import generate_textures as g
    c = g.Canvas(480, 64)
    body = (48, 46, 66, 255)
    c.rect(0, 0, 480, 64, (58, 56, 80, 255))
    for i in range(5):
        lx = 48 + i * 96
        c.circle(lx, 32, 28, D(body, 0.5))
        c.circle(lx, 32, 24, (30, 30, 46, 255))
        c.circle(lx, 32, 18, (122, 96, 210, 235))
        c.circle(lx, 32, 9, (216, 206, 255, 245))
        c.circle(lx - 5, 27, 4, (255, 255, 255, 220))
    return _image(c)


def _status():
    import generate_textures as g
    c = g.Canvas(128, 24)
    c.rect(0, 0, 128, 24, (26, 26, 40, 255))
    for i in range(6):
        c.circle(14 + i * 20, 12, 5, (150, 226, 236, 230))
    return _image(c)


def holotheater_model():
    body = (48, 46, 66, 255)
    top = (66, 62, 90, 255)
    W = 1.42
    s = []
    for x in (-1.25, 1.25):                                  # feet
        for y in (-0.18, 0.20):
            s.append(box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.0, 0.05, D(body, 0.6)))
    s.append(box(-W, W, -0.30, 0.30, 0.05, 0.12, D(body, 0.85)))
    # A deep bevel across the front, the emitters set in it looking out at
    # the room; the top behind it.
    s.append(hexa([(-W, -0.30, 0.12), (W, -0.30, 0.12), (W, -0.12, 0.12), (-W, -0.12, 0.12),
                   (-W, -0.12, 0.44), (W, -0.12, 0.44), (W, -0.12, 0.44), (-W, -0.12, 0.44)], body))
    s.append(box(-W, W, -0.12, 0.30, 0.12, 0.44, top))
    e = 0.004
    ny, nz = -0.32, 0.18                     # out of the bevel
    k = e / math.hypot(ny, nz)
    s.append(tex_quad((-W + 0.04, -0.12 + ny * k, 0.44 + nz * k), (W - 0.04, -0.12 + ny * k, 0.44 + nz * k),
                      (W - 0.04, -0.30 + ny * k, 0.12 + nz * k), (-W + 0.04, -0.30 + ny * k, 0.12 + nz * k),
                      _lenses(), "lenses"))
    s.append(tex_quad((-0.32, 0.20, 0.443), (0.32, 0.20, 0.443), (0.32, 0.08, 0.443), (-0.32, 0.08, 0.443),
                      _status(), "status"))
    for i in range(10):                                      # heat fins on the back
        x = -1.25 + i * 0.28
        s.append(box(x - 0.015, x + 0.015, 0.30, 0.36, 0.08, 0.40, (32, 32, 48, 255)))
    s.append(box(-W - 0.01, W + 0.01, -0.31, -0.29, 0.06, 0.10, (150, 140, 196, 255)))   # trim
    return s


def build_holotheater(out):
    solids = holotheater_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "DreamloopHolotheater_%s.png" % f))
    print("  DreamloopHolotheater_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- armillary sphere
AR_C = (0.0, 0.0, 1.00)     # the sphere's centre
AR_U = 0.30                 # one unit of the old drawing, in tiles


def armillary_model(phase=None):
    """The stand, horizon, meridian and globe; with phase, the turning sphere
    too - equator, colures, ecliptic and the polar axis."""
    import generate_textures as g
    wood, brass, brass_dk, brass_hi = g.ORR_WOOD, g.BRASS, g.BRASS_DK, g.BRASS_HI
    c = AR_C
    s = []
    for ang in (270, 30, 150):                               # tripod
        a = math.radians(ang)
        foot = (math.cos(a) * 0.40, math.sin(a) * 0.40, 0.02)
        s.append(rod((0, 0, 0.42), foot, 0.025, wood))
        s.append(sphere(foot, 0.035, brass, 5))
    s.append(cyl((0, 0, 0.40), (0, 0, 0.58), 0.035, wood, 10))
    s.append(cyl((0, 0, 0.40), (0, 0, 0.43), 0.06, brass_dk, 12))
    s.append(cyl((0, 0, 0.58), (0, 0, 0.61), 0.05, brass_dk, 12))
    # Horizon ring on four little arms, and the meridian standing in it.
    lat = math.radians(40)
    axis = _norm((0.0, -math.cos(lat), math.sin(lat)))       # leans toward the way it faces
    s += tube_ring(c, (1, 0, 0), (0, 1, 0), 1.3 * AR_U, 0.018, brass, 36)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        s.append(rod((0, 0, 0.60), (math.cos(a) * 1.3 * AR_U, math.sin(a) * 1.3 * AR_U, c[2]), 0.012, brass_dk))
    m2 = _norm(_cross(_cross(axis, (0, 0, 1)), axis))
    s += tube_ring(c, axis, m2, 1.18 * AR_U, 0.014, brass_dk, 36)
    s.append(sphere(c, 0.065, (92, 132, 174, 255), 7))
    if phase is not None:
        a1, a2 = _basis(axis)
        spin = 2 * math.pi * phase
        a1, a2 = _turn_about(a1, axis, spin), _turn_about(a2, axis, spin)
        ecl = _turn_about(axis, a1, math.radians(23.5))
        e1, e2 = _basis(ecl)
        e1, e2 = _turn_about(e1, ecl, spin), _turn_about(e2, ecl, spin)
        r = AR_U
        s += tube_ring(c, a1, a2, r, 0.013, brass_hi, 32)
        s += tube_ring(c, a2, axis, r, 0.010, (226, 186, 104, 255), 32)
        s += tube_ring(c, a1, axis, r, 0.010, (226, 186, 104, 255), 32)
        s += tube_ring(c, e1, e2, r, 0.018, (206, 150, 96, 255), 32)
        p0 = tuple(c[k] + axis[k] * 1.22 * AR_U for k in range(3))
        p1 = tuple(c[k] - axis[k] * 1.22 * AR_U for k in range(3))
        s.append(rod(p0, p1, 0.008, brass_dk))
    return s


def build_armillary(out, total=12):
    full = [armillary_model(float(i) / total) for i in range(total)]
    size, origin, off, ds = _fit([armillary_model()] + full[:1])
    base = armillary_model()
    for f in FACINGS:
        fitness.render(base, f, size, origin, up=RW_UP).save(os.path.join(out, "ArmillarySphere_%s.png" % f))
    for i, solids in enumerate(full):
        for f in FACINGS:
            fitness.render(solids, f, size, origin, up=RW_UP).save(
                os.path.join(out, "ArmillarySphereTurn%s_%d.png" % (f.capitalize(), i)))
    fitness.render(full[0], "south", size, origin, up=RW_UP).save(os.path.join(out, "ArmillarySphereIcon.png"))
    print("  ArmillarySphere + Turn frames + icon  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- tabletop orrery
TO_W = 0.40
TO_TOP = 0.40
TO_PX = 0.8 / 124.0          # the old top plate's pixels, in tiles


def _to_plate():
    import generate_textures as g
    c = g.Canvas(160, 160)
    g.tabletop_orrery_body(c, None, "s")
    return _image(c).crop((18, 18, 142, 142))


def tabletop_orrery_model(phase=None):
    import generate_textures as g
    wood = (104, 70, 44, 255)
    s = []
    for x in (-0.33, 0.33):
        for y in (-0.33, 0.33):
            s.append(box(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.06, (190, 150, 70, 255)))
    s.append(box(-TO_W, TO_W, -TO_W, TO_W, 0.06, TO_TOP, D(wood, 0.8)))
    s.append(box(-TO_W - 0.01, TO_W + 0.01, -TO_W - 0.01, TO_W + 0.01, TO_TOP - 0.03, TO_TOP, wood))
    s.append(box(-0.17, 0.17, -TO_W - 0.012, -TO_W, 0.12, 0.28, D(wood, 0.55)))              # drawer
    s.append(box(-0.02, 0.02, -TO_W - 0.03, -TO_W - 0.012, 0.18, 0.22, (214, 176, 92, 255)))
    s.append(box(-0.13, 0.13, TO_W, TO_W + 0.008, 0.18, 0.25, g.BRASS))                     # maker's plate
    z = TO_TOP + 0.002
    s.append(tex_quad((-TO_W, TO_W, z), (TO_W, TO_W, z), (TO_W, -TO_W, z), (-TO_W, -TO_W, z), _to_plate(), "plate"))
    # The crank on the case's right as you face the drawer.
    s.append(box(TO_W, TO_W + 0.06, -0.04, 0.04, 0.22, 0.30, g.BRASS))
    s.append(rod((TO_W + 0.06, 0.0, 0.26), (TO_W + 0.06, 0.0, 0.14), 0.012, g.BRASS))
    s.append(sphere((TO_W + 0.06, 0.0, 0.13), 0.025, g.BRASS_HI, 5))
    # The sun, on its post.
    s.append(cyl((0, 0, TO_TOP), (0, 0, TO_TOP + 0.10), 0.010, g.BRASS_DK, 6))
    s.append(sphere((0, 0, TO_TOP + 0.10), 0.07, (240, 190, 80, 255), 8))
    if phase is not None:
        for k, (orbit, pr, col, rim, laps) in enumerate(g.TABLETOP_ORBITS):
            a = 2 * math.pi * (phase * laps + k * 0.31)
            r = orbit * TO_PX
            px, py = math.cos(a) * r, -math.sin(a) * r
            h = TO_TOP + 0.06
            s.append(rod((px, py, TO_TOP), (px, py, h), 0.006, g.BRASS_DK))
            s.append(rod((0, 0, h - 0.004), (px, py, h - 0.004), 0.005, g.BRASS_DK))
            s.append(sphere((px, py, h), pr * TO_PX * 1.25, col, 6))
    return s


def build_tabletop_orrery(out, total=12):
    full = [tabletop_orrery_model(float(i) / total) for i in range(total)]
    base = tabletop_orrery_model()
    size, origin, off, ds = _fit([base, full[0]])
    for f in FACINGS:
        fitness.render(base, f, size, origin, up=RW_UP).save(os.path.join(out, "TabletopOrrery_%s.png" % f))
    for i, solids in enumerate(full):
        for f in FACINGS:
            fitness.render(solids, f, size, origin, up=RW_UP).save(
                os.path.join(out, "TabletopOrreryTurn%s_%d.png" % (f.capitalize(), i)))
    fitness.render(full[0], "south", size, origin, up=RW_UP).save(os.path.join(out, "TabletopOrreryIcon.png"))
    print("  TabletopOrrery + Turn frames + icon  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- grand orrery
GO_R = 0.95                 # the plinth's octagon
GO_TOP = 0.34
GO_PX = 0.95 / 152.0        # the old drawing's pixels, in tiles
GO_DOME = 0.80              # the dome's radius


def _go_top():
    """The plinth's top, looked straight down on: the zodiac band, the night
    well with its stars, and the orbits."""
    import generate_textures as g
    n = 512
    m = n / 2.0
    k = (n / 2.0) / 152.0
    c = g.Canvas(n, n)
    c.circle(m, m, 146 * k, (58, 48, 44, 255))
    c.circle(m, m, 134 * k, g.ORR_WOOD_DK)
    c.circle(m, m, 132 * k, g.BRASS_DK)
    c.circle(m, m, 130 * k, g.BRASS)
    c.circle(m, m, 120 * k, g.BRASS_DK)
    for i in range(24):
        a = math.radians(i * 15)
        c.line(m + math.cos(a) * 121 * k, m + math.sin(a) * 121 * k,
               m + math.cos(a) * 130 * k, m + math.sin(a) * 130 * k, g.BRASS_DK, 3)
    c.circle(m, m, 118 * k, (22, 20, 30, 255))
    for i in range(60):
        a = g._hash01(i, 1) * 2 * math.pi
        r = math.sqrt(g._hash01(i, 2)) * 112 * k
        c.circle(m + math.cos(a) * r, m + math.sin(a) * r, 1.2 + 1.4 * g._hash01(i, 3),
                 (230, 230, 255, 120 + int(100 * g._hash01(i, 4))))
    for orbit, _, _, _, _ in g.GRAND_ORBITS:
        c.ring(m, m, orbit * k + 2.4, orbit * k - 2.4, g.BRASS_DK)
        c.ring(m, m, orbit * k + 1.2, orbit * k - 1.2, g.BRASS)
    return _image(c)


def octagon(r, z0, z1, colour, start=22.5):
    """An octagonal prism with a flat facing each side."""
    pts = [(r * math.cos(math.radians(start + 45 * k)), r * math.sin(math.radians(start + 45 * k))) for k in range(8)]
    faces = [[(x, y, z0) for x, y in pts[::-1]], [(x, y, z1) for x, y in pts]]
    for k in range(8):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % 8]
        faces.append([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)])
    return Solid(faces, colour)


def grand_orrery_model(phase=None):
    import generate_textures as g
    wood = g.ORR_WOOD
    s = [octagon(GO_R, 0.0, GO_TOP, D(wood, 0.85)),
         octagon(GO_R + 0.008, 0.06, 0.085, g.BRASS_DK)]
    z = GO_TOP + 0.002
    r = GO_R * 0.96
    s.append(tex_quad((-r, r, z), (r, r, z), (r, -r, z), (-r, -r, z), _go_top(), "top"))
    s.append(box(-0.16, 0.16, -GO_R * 0.93 - 0.01, -GO_R * 0.93, 0.14, 0.24, g.BRASS))      # plaque
    s += tube_ring((0, 0, GO_TOP), (1, 0, 0), (0, 1, 0), GO_DOME, 0.02, g.BRASS_DK, 40)     # the dome's seat
    # The sun on its column.
    sun_z = GO_TOP + 0.24
    s.append(cyl((0, 0, GO_TOP), (0, 0, sun_z), 0.018, g.BRASS, 8))
    s.append(sphere((0, 0, sun_z), 0.12, (240, 180, 60, 255), 9))
    if phase is not None:
        for k, (orbit, pr, col, rim, laps) in enumerate(g.GRAND_ORBITS):
            a = 2 * math.pi * (phase * laps + k * 0.23)
            rr = orbit * GO_PX
            px, py = math.cos(a) * rr, -math.sin(a) * rr
            h = GO_TOP + 0.14 + 0.015 * k
            s.append(rod((px, py, GO_TOP), (px, py, h), 0.007, g.BRASS_DK))
            s.append(sphere((px, py, h), pr * GO_PX * 1.7, col, 7))
            if rim:
                s += tube_ring((px, py, h), (1, 0, 0), (0, 1, 0), pr * GO_PX * 2.9, 0.007, rim, 20, 4)
            if k == 2:                                              # a moon on its own arm
                ma = 2 * math.pi * (phase * 9 + 0.5)
                mx, my = px + math.cos(ma) * 0.09, py + math.sin(ma) * 0.09
                s.append(rod((px, py, h), (mx, my, h), 0.004, g.BRASS_DK))
                s.append(sphere((mx, my, h), 0.02, (222, 222, 230, 255), 5))
    return s


def _dome():
    """The glass: facets of a half-sphere, each a quad for an overlay render
    with a faint glassy picture; and the finial on top."""
    facets = {}
    n_lat, n_lon = 7, 24
    R, z0 = GO_DOME, GO_TOP
    for i in range(n_lat):
        p0, p1 = math.pi / 2 * i / n_lat, math.pi / 2 * (i + 1) / n_lat
        for j in range(n_lon):
            t0, t1 = 2 * math.pi * j / n_lon, 2 * math.pi * (j + 1) / n_lon

            def P(p, t):
                return (R * math.cos(p) * math.cos(t), R * math.cos(p) * math.sin(t), z0 + R * math.sin(p))
            a, b, c, d = P(p0, t0), P(p0, t1), P(p1, t1), P(p1, t0)     # round the outside, anticlockwise
            facets["g%d_%d" % (i, j)] = tex_quad(a, d, c, b, _opaque(), "g%d_%d" % (i, j))
    return facets


def build_grand_orrery(out, total=16):
    import generate_textures as g
    base = grand_orrery_model()
    full = [grand_orrery_model(float(i) / total) for i in range(total)]
    dome = _dome()
    size, origin, off, ds = _fit([base + list(dome.values())])
    finial = [sphere((0, 0, GO_TOP + GO_DOME), 0.04, g.BRASS_HI, 6)]

    def glass(solids, facing):
        """The dome laid over a render: faint, a little brighter toward its
        edge, with a glint up and to the left."""
        pics = {}
        view = (0.0, -RW_UP[2], RW_UP[1])
        vn = math.sqrt(sum(v * v for v in view))
        for key in dome:
            i, j = (int(v) for v in key[1:].split("_"))
            # the facet's outward normal, turned as the render turns it
            pc, tc = math.pi / 2 * (i + 0.5) / 7, 2 * math.pi * (j + 0.5) / 24
            n = fitness.turn((math.cos(pc) * math.cos(tc), math.cos(pc) * math.sin(tc), math.sin(pc)), facing)
            face_on = max(0.0, sum(n[k] * view[k] for k in range(3)) / vn)
            a = int(18 + 150 * (1 - face_on) ** 3)
            pics[key] = Image.new("RGBA", (4, 4), (214, 236, 250, min(170, a)))
        # the glint, on the upper left of whichever side faces the camera
        for key in ("g4_14", "g5_14", "g4_15"):
            pics[key] = Image.new("RGBA", (4, 4), (255, 255, 255, 90))
        return fitness.render(solids + list(dome.values()), facing, size, origin, up=RW_UP, overlay=pics)

    img = fitness.render(base, "south", size, origin, up=RW_UP)
    img.save(os.path.join(out, "GrandOrrery.png"))
    for i, solids in enumerate(full):
        img = fitness.render(solids + finial, "south", size, origin, up=RW_UP)
        img.alpha_composite(glass(solids + finial, "south"))
        img.save(os.path.join(out, "GrandOrreryTurn_%d.png" % i))
        if i == 0:
            img.save(os.path.join(out, "GrandOrreryIcon.png"))
    print("  GrandOrrery + Turn frames + icon  (3D, %dx%d)" % size)
    return ds, off
