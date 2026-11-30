"""Massage chair, soaking tubs, hammock and storyteller stump, modelled in 3D
and drawn the way vanilla furniture is (fitness.render with fitness.RW_UP;
see fitness.RW_K).

Model coordinates are tiles, facing south: x across, y north, z up, from the
footprint's centre. Each build sizes its canvas with fitness.fit_canvas and
returns (drawSize, drawOffset) for the defs.
"""

import math
import os

from PIL import Image

import fitness
from fitness import box, cyl, hexa, rod, tex_quad, FACINGS, RW_UP, S

D = fitness._t_darker
L = fitness._t_lighter


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def _project(origin, p):
    return origin[0] + p[0] * S, origin[1] - (RW_UP[1] * p[1] + RW_UP[2] * p[2]) * S


def _fit(models):
    size, origin, off, ds = fitness.fit_canvas(models)
    return size, origin, off, ds


def ring_wall(r_in, r_out, z0, z1, colour, n=28, shade=None, cx=0.0, cy=0.0):
    """A round wall - a barrel's staves - as n segments, alternate ones a
    shade darker so the staves read."""
    out = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        oa = (cx + r_out * math.cos(a), cy + r_out * math.sin(a))
        ob = (cx + r_out * math.cos(b), cy + r_out * math.sin(b))
        ib = (cx + r_in * math.cos(b), cy + r_in * math.sin(b))
        ia = (cx + r_in * math.cos(a), cy + r_in * math.sin(a))
        quad = [oa, ob, ib, ia]
        col = colour if (shade is None or i % 2 == 0) else shade
        out.append(hexa([(x, y, z0) for x, y in quad] + [(x, y, z1) for x, y in quad], col))
    return out


def _disc(r, colour, rings=(), size=256):
    """A round picture, transparent outside the circle."""
    import generate_textures as g
    c = g.Canvas(size, size)
    m = size / 2.0
    c.circle(m, m, m - 1, colour)
    for rr, col, w in rings:
        c.ring(m, m, rr * (m - 1), rr * (m - 1) - w, col)
    return c


# --------------------------------------------------------------------------- massage chair
MC_SEAT = 0.40


def _mc_colours():
    import generate_textures as g
    return g.MC_PALE, g.MC_PALE_LT, g.MC_PALE_DK, g.MC_SEAM, g.MC_PAD


def roll(a, b, r, colour, sides=20):
    """A cushion roll from a to b: a cylinder whose ends are rounded off."""
    ax = [b[k] - a[k] for k in range(3)]
    n = math.sqrt(sum(v * v for v in ax))
    u = [v / n for v in ax]
    d = min(r * 0.6, n * 0.25)
    a1 = tuple(a[k] + u[k] * d for k in range(3))
    b1 = tuple(b[k] - u[k] * d for k in range(3))
    return [cyl(a1, b1, r, colour, sides),
            cyl(a, a1, r * 0.72, colour, sides, r1=r),
            cyl(b1, b, r, colour, sides, r1=r * 0.72)]


# The backrest: three rolls stacked up a leaning slab, the rollers glowing
# across their faces.
MC_BACK = ((0.22, 0.54), (0.36, 0.98))      # (y, z) of the lowest and highest roll
MC_BACK_R = 0.11


def _mc_back_point(u, out):
    (y0, z0), (y1, z1) = MC_BACK
    dy, dz = y1 - y0, z1 - z0
    n = math.hypot(dy, dz)
    ny, nz = -dz / n, dy / n                # out of the backrest's face
    return y0 + dy * u + ny * out, z0 + dz * u + nz * out, (dy / n, dz / n)


def massage_chair_model(glow=None):
    """The chair; with glow (0..1), the two roller bars climbing the backrest
    as tagged quads for an overlay render."""
    pale, lt, dk, seam, pad = _mc_colours()
    s = [box(-0.28, 0.28, -0.22, 0.22, 0.0, 0.14, D(dk, 0.82)),                  # base
         box(-0.29, 0.29, -0.26, 0.24, 0.14, 0.34, dk),                          # seat
         box(-0.27, 0.27, -0.25, 0.22, 0.34, MC_SEAT, pale)]                     # cushion
    s += roll((-0.29, -0.27, 0.32), (0.29, -0.27, 0.32), 0.075, pale)            # its front edge
    for sx in (-1, 1):                                                           # arms
        x0, x1 = (0.31, 0.45) if sx > 0 else (-0.45, -0.31)
        s.append(box(x0, x1, -0.28, 0.28, 0.06, 0.48, dk))
        s += roll((sx * 0.38, -0.34, 0.50), (sx * 0.38, 0.32, 0.50), 0.085, pale)
    (y0, z0), (y1, z1) = MC_BACK
    s.append(hexa([(-0.31, y0 + 0.02, 0.30), (0.31, y0 + 0.02, 0.30), (0.31, y0 + 0.16, 0.30), (-0.31, y0 + 0.16, 0.30),
                   (-0.31, y1 + 0.04, z1 + 0.06), (0.31, y1 + 0.04, z1 + 0.06), (0.31, y1 + 0.16, z1 + 0.06), (-0.31, y1 + 0.16, z1 + 0.06)], dk))
    for k in range(3):
        y, z, _ = _mc_back_point(k / 2.0, 0.0)
        s += roll((-0.30, y, z), (0.30, y, z), MC_BACK_R, pale if k != 1 else L(pale, 0.04))
    y, z, _ = _mc_back_point(1.25, 0.02)
    s += roll((-0.20, y, z), (0.20, y, z), 0.09, lt)                             # headrest
    # The leg rest, sloping down from the seat's front edge, a roll at its foot.
    s.append(hexa([(-0.24, -0.33, MC_SEAT - 0.10), (0.24, -0.33, MC_SEAT - 0.10), (0.24, -0.27, MC_SEAT - 0.06), (-0.24, -0.27, MC_SEAT - 0.06),
                   (-0.24, -0.46, 0.08), (0.24, -0.46, 0.08), (0.24, -0.40, 0.12), (-0.24, -0.40, 0.12)], dk))
    s += roll((-0.24, -0.44, 0.10), (0.24, -0.44, 0.10), 0.06, pale)
    # The control pad on the right arm, with its lamp.
    s.append(box(0.32, 0.44, -0.32, -0.14, 0.57, 0.60, pad))
    for i in range(3):
        y = -0.29 + i * 0.045
        s.append(box(0.36, 0.40, y, y + 0.025, 0.60, 0.61, (238, 232, 216, 255)))
    s.append(tex_quad((0.35, -0.15, 0.601), (0.41, -0.15, 0.601), (0.41, -0.19, 0.601), (0.35, -0.19, 0.601),
                      _image(_disc(1, (238, 232, 216, 255), size=32)), "lamp"))
    if glow is not None:
        for k, r0 in enumerate((0.0, 0.5)):
            u = (glow + r0) % 1.0
            y, z, (dy, dz) = _mc_back_point(u, MC_BACK_R + 0.006)
            h = 0.035
            s.append(tex_quad((-0.27, y + dy * h, z + dz * h), (0.27, y + dy * h, z + dz * h),
                              (0.27, y - dy * h, z - dz * h), (-0.27, y - dy * h, z - dz * h), _opaque(), "glow%d" % k))
    return s


def _opaque():
    return Image.new("RGBA", (4, 4), (255, 255, 255, 255))


def _glow_pic(u):
    a = int(150 * math.sin(math.pi * u) + 40)
    return Image.new("RGBA", (4, 4), (255, 214, 150, max(0, min(220, a))))


def build_massage_chair(out, total=8):
    import generate_textures as g
    solids = massage_chair_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "MassageChair_%s.png" % f))
    for i in range(total):
        phase = float(i) / total
        lamp = int(120 + 120 * math.sin(2 * math.pi * phase))
        lamp_pic = _image(_disc(1, (255, 190, 120, max(0, min(255, lamp))), size=32))
        lit = massage_chair_model(phase)
        overlay = {"lamp": lamp_pic, "glow0": _glow_pic(phase % 1.0), "glow1": _glow_pic((phase + 0.5) % 1.0)}
        for f in FACINGS:
            img = fitness.render(lit, f, size, origin, up=RW_UP, overlay=overlay)
            # Vibration arcs off the outside of each arm.
            arcs = g.Canvas(size[0], size[1])
            for sx in (-1, 1):
                px, py = _project(origin, fitness.turn((sx * 0.50, 0.0, 0.40), f))
                tx, _ = _project(origin, fitness.turn((sx * 0.9, 0.0, 0.40), f))
                if abs(tx - px) < 8:                 # side-on: that arm is nearest or furthest
                    continue
                a0, a1 = (-60, 60) if tx > px else (120, 240)
                g._mc_arcs(arcs, phase, [(px, py)], a0, a1)
            img.alpha_composite(_image(arcs))
            img.save(os.path.join(out, "MassageChairRollers%s_%d.png" % (f.capitalize(), i)))
    print("  MassageChair + MassageChairRollers frames  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- soaking tubs
TUB_R = 0.42
TUB_TOP = 0.62
TUB_WATER_Z = 0.52
TUB_HOLE = 0.16          # where the bather comes up through the water


def _tub_water(phase=None, hole=False):
    import generate_textures as g
    c = g.Canvas(256, 256)
    m = 128.0
    c.circle(m, m, 127, g.TUB_WATER)
    c.circle(m, m, 127, (60, 130, 138, 115))
    hr = TUB_HOLE / (TUB_R - 0.035) * 127
    if phase is not None:
        for k in range(3):
            t = (phase + k / 3.0) % 1.0
            r = hr + 8 + t * (120 - hr - 8)
            c.ring(m, m, r, r - 3, (168, 222, 228, int(150 * (1 - t))))
    if hole:
        c.circle(m, m, hr + 5, (110, 186, 192, 200))      # meniscus
        img = _image(c)
        mask = Image.new("L", img.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).ellipse((m - hr, m - hr, m + hr, m + hr), fill=255)
        img.paste((0, 0, 0, 0), (0, 0), mask)
        return img
    return _image(c)


def soaking_tub_model(electric, facing=None):
    """The tub; with `facing`, only what stands in front of a bather seen
    from that side - the near half of the barrel, the water round them, and
    the fittings on the near side."""
    import generate_textures as g
    wood = g.TUB_WOOD
    band = (150, 162, 178, 255) if electric else (146, 150, 158, 255)
    s = []
    near = None
    if facing is not None:
        def near(p):
            return fitness.turn(p, facing)[1] < 0.02
    staves = ring_wall(TUB_R - 0.035, TUB_R, 0.0, TUB_TOP, wood, 28, D(wood, 0.85))
    hoops = ring_wall(TUB_R, TUB_R + 0.012, 0.14, 0.19, band, 28) + \
        ring_wall(TUB_R, TUB_R + 0.012, 0.44, 0.49, band, 28)
    rim = ring_wall(TUB_R - 0.045, TUB_R + 0.006, TUB_TOP, TUB_TOP + 0.025, L(wood, 0.22), 28)
    for part in staves + hoops + rim:
        if near is None:
            s.append(part)
        else:
            pts = [p for f in part.faces for p in f]
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            if near((cx, cy, 0.0)):
                s.append(part)
    if facing is None:
        s.append(cyl((0, 0, 0.0), (0, 0, 0.05), TUB_R - 0.03, D(wood, 0.6), sides=28))   # the floor
    r = TUB_R - 0.035
    s.append(tex_quad((-r, r, TUB_WATER_Z), (r, r, TUB_WATER_Z), (r, -r, TUB_WATER_Z), (-r, -r, TUB_WATER_Z),
                      _tub_water(hole=facing is not None), "water"))
    # Fittings, on the side the tub faces: a little stove and its chimney, or
    # an electric control box.
    fit = []
    if electric:
        fit.append(box(-0.16, 0.16, -0.52, -0.44, 0.04, 0.30, (62, 66, 78, 255)))
        for k, col in enumerate(((120, 226, 140, 255), (236, 196, 78, 255), (130, 190, 240, 255))):
            x = -0.08 + k * 0.08
            fit.append(box(x - 0.02, x + 0.02, -0.525, -0.52, 0.18, 0.22, col))
    else:
        fit.append(box(-0.17, 0.17, -0.54, -0.40, 0.0, 0.26, (58, 50, 46, 255)))
        fit.append(box(-0.08, 0.08, -0.545, -0.54, 0.05, 0.17, (30, 24, 22, 255)))
        fit.append(tex_quad((-0.06, -0.546, 0.15), (0.06, -0.546, 0.15), (0.06, -0.546, 0.06), (-0.06, -0.546, 0.06),
                            _image(_disc(1, (226, 120, 52, 235), [(0.5, (255, 196, 110, 255), 10)], 32)), "fire"))
        fit.append(cyl((0.36, -0.36, 0.2), (0.36, -0.36, 1.25), 0.045, (70, 66, 64, 255), 12))
        fit.append(cyl((0.36, -0.36, 1.25), (0.36, -0.36, 1.30), 0.07, (92, 88, 86, 255), 12))
        fit.append(rod((0.12, -0.46, 0.18), (0.36, -0.36, 0.22), 0.03, (70, 66, 64, 255)))
    for part in fit:
        if near is None:
            s.append(part)
        else:
            pts = [p for f in part.faces for p in f]
            if near((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), 0.0)):
                s.append(part)
    return s


def build_soaking_tub(name, frames_name, electric, out, total=6):
    solids = soaking_tub_model(electric)
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "%s_%s.png" % (name, f)))
    # Drawn over the bather: the water round them, rippling out from where
    # they sit, and the near half of the barrel.
    for f in FACINGS:
        front = soaking_tub_model(electric, f)
        for i in range(total):
            ripples = _tub_water(float(i) / total, hole=True)
            img = fitness.render(front, f, size, origin, outline=False, up=RW_UP)
            over = fitness.render(front, f, size, origin, up=RW_UP, overlay={"water": ripples})
            img.alpha_composite(over)
            img.save(os.path.join(out, "%s%s_%d.png" % (frames_name, f.capitalize(), i)))
    print("  %s + %s frames  (3D, %dx%d)" % (name, frames_name, size[0], size[1]))
    # The water's surface, from the thing's centre, for the steam.
    surface = RW_UP[2] * (TUB_WATER_Z - fitness.RW_Z0)
    return ds, off, surface


# --------------------------------------------------------------------------- hammock
HM_END = 1.30            # where the cords meet the support, past each end
HM_RING_Z = 0.95
HM_HEAD, HM_FOOT = -0.80, 0.80


def hammock_model():
    body = (208, 200, 188, 255)
    weave = (184, 176, 164, 255)
    edge = (170, 162, 150, 255)
    cord = (104, 94, 82, 255)
    s = []

    def sag_z(y):
        t = (y - HM_HEAD) / (HM_FOOT - HM_HEAD)
        return 0.82 - 0.40 * math.sin(math.pi * t)

    def half_w(y):
        t = (y - HM_HEAD) / (HM_FOOT - HM_HEAD)
        return 0.18 + 0.20 * math.sin(math.pi * t)

    n = 16
    for i in range(n):
        y0 = HM_HEAD + (HM_FOOT - HM_HEAD) * i / n
        y1 = HM_HEAD + (HM_FOOT - HM_HEAD) * (i + 1) / n
        z0, z1, w0, w1 = sag_z(y0), sag_z(y1), half_w(y0), half_w(y1)
        # The sheet curls up at its edges: three strips across, the outer
        # two tipped up.
        col = weave if i % 3 == 1 else body
        lip = 0.06
        s.append(hexa([(-w0 * 0.7, y0, z0 - 0.01), (w0 * 0.7, y0, z0 - 0.01), (w1 * 0.7, y1, z1 - 0.01), (-w1 * 0.7, y1, z1 - 0.01),
                       (-w0 * 0.7, y0, z0), (w0 * 0.7, y0, z0), (w1 * 0.7, y1, z1), (-w1 * 0.7, y1, z1)], col))
        for sx in (-1, 1):
            a0, a1 = sx * w0 * 0.7, sx * w1 * 0.7
            b0, b1 = sx * w0, sx * w1
            pts = [(a0, y0, z0 - 0.01), (b0, y0, z0 + lip - 0.01), (b1, y1, z1 + lip - 0.01), (a1, y1, z1 - 0.01),
                   (a0, y0, z0), (b0, y0, z0 + lip), (b1, y1, z1 + lip), (a1, y1, z1)]
            if sx < 0:
                pts = [pts[1], pts[0], pts[3], pts[2], pts[5], pts[4], pts[7], pts[6]]
            s.append(hexa(pts, edge if i % 3 == 1 else D(body, 0.92)))
    # The cushion, and the cords running from the gathered ends to the rings.
    s.append(box(-0.13, 0.13, 0.48, 0.66, sag_z(0.57) + 0.01, sag_z(0.57) + 0.06, (226, 220, 210, 255)))
    for end, sy in ((HM_HEAD, -1), (HM_FOOT, 1)):
        z, w = sag_z(end), half_w(end)
        for k in range(-3, 4):
            s.append(rod((k / 3.0 * w, end, z + 0.02), (k * 0.008, sy * HM_END, HM_RING_Z), 0.008, cord))
        s.append(cyl((0, sy * (HM_END - 0.02), HM_RING_Z), (0, sy * HM_END, HM_RING_Z), 0.04, (60, 54, 48, 255), 12))
    return s


def build_hammock(out):
    solids = hammock_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "Hammock_%s.png" % f))
    print("  Hammock_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- storyteller stump
ST_R = 0.30
ST_TOP = 0.36


def _stump_top():
    import generate_textures as g
    c = g.Canvas(256, 256)
    m = 128.0
    c.circle(m, m, 127, (206, 170, 120, 255))
    for r in range(14, 127, 14):
        c.ring(m, m, r, r - 2, (176, 138, 92, 200))
    c.line(m, m, m + 60, m - 24, (150, 110, 70, 200), 3)          # a crack
    c.ring(m, m, 127, 116, (92, 64, 42, 255))                      # bark at the edge
    return _image(c)


def stump_model():
    bark = (92, 64, 42, 255)
    s = ring_wall(0.0, ST_R, 0.0, ST_TOP, bark, 20, D(bark, 0.8))
    # Roots spreading at the foot, tapering into the ground.
    for k, a in enumerate((30, 140, 215, 325)):
        r = math.radians(a)
        p0 = (math.cos(r) * (ST_R - 0.06), math.sin(r) * (ST_R - 0.06), 0.06)
        p1 = (math.cos(r) * (ST_R + 0.12), math.sin(r) * (ST_R + 0.12), 0.01)
        s.append(cyl(p0, p1, 0.07, D(bark, 0.9), 10, r1=0.015))
    r = ST_R
    s.append(tex_quad((-r, r, ST_TOP + 0.002), (r, r, ST_TOP + 0.002), (r, -r, ST_TOP + 0.002), (-r, -r, ST_TOP + 0.002),
                      _stump_top(), "top"))
    # The step up, on the side it faces.
    s.append(cyl((0, -0.38, 0.0), (0, -0.38, 0.12), 0.13, D(bark, 0.9), 16))
    s.append(tex_quad((-0.13, -0.25, 0.122), (0.13, -0.25, 0.122), (0.13, -0.51, 0.122), (-0.13, -0.51, 0.122),
                      _image(_disc(1, (196, 160, 112, 255), [(0.6, (176, 138, 92, 200), 6)], 64)), "step"))
    return s


def build_stump(out):
    solids = stump_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "StorytellerStump_%s.png" % f))
    print("  StorytellerStump_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off
