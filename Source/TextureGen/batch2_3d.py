"""Hologame pod, pool filter, karaoke machine and aquarium, modelled in 3D and
drawn from RimWorld's camera (fitness.render, RimWorld's projection).

Where the old hand-drawn views had artwork on a flat face - the karaoke
machine's marquee, screen and speakers, the aquarium's water through the
glass - that artwork is drawn flat and laid on the model's faces, and the
animation frames are laid on the same faces, so they line up in every view.

Model coordinates are tiles, facing south: x across, y north, z up, from the
footprint's centre. Each build sizes its own canvas (fitness.fit_canvas) and
returns (drawSize, drawOffset) for the defs.
"""

import math
import os

from PIL import Image

import fitness
from fitness import box, cyl, tex_quad, FACINGS, RW_UP, S

D = fitness._t_darker
L = fitness._t_lighter


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def _project(origin, p):
    ox, oy = origin
    return ox + p[0] * S, oy - (RW_UP[1] * p[1] + RW_UP[2] * p[2]) * S


def _turn(p, facing):
    return fitness.turn(p, facing)


def _opaque(w=8, h=8):
    return Image.new("RGBA", (w, h), (255, 255, 255, 255))


def _render_all(solids, ghosts, size, origin, facing):
    """The solid model, with see-through quads ({tag: picture}) laid over it
    where nothing nearer hides them."""
    img = fitness.render(solids, facing, size, origin, up=RW_UP)
    if ghosts:
        over = fitness.render(solids + [g for g, _ in ghosts.values()], facing, size, origin,
                              overlay={k: pic for k, (_, pic) in ghosts.items()}, up=RW_UP)
        img.alpha_composite(over)
    return img


def _fit(models):
    size, origin, off, ds = fitness.fit_canvas(models)
    return size, origin, off, ds


# --------------------------------------------------------------------------- hologame pod
HG_C = (0.0, 0.07)                 # the plinth's centre, nudged back off the kiosk
HG_R = 0.41


def _hg_top():
    """The plinth's top, looked straight down on: the emitter rings."""
    import generate_textures as g
    c = g.Canvas(256, 256)
    cx = cy = 128
    R = 126
    for r, col in ((R, (62, 68, 82, 255)), (R - 15, (86, 94, 112, 255)), (R - 25, (22, 26, 34, 255)),
                   (R - 37, (30, 92, 104, 255)), (R - 55, g.HG_TEAL[:3] + (255,)), (R - 77, (126, 226, 230, 255))):
        c.circle(cx, cy, r, col)
    for i in range(8):
        a = math.radians(i * 45)
        c.circle(cx + math.cos(a) * (R - 63), cy + math.sin(a) * (R - 63), 4, (198, 248, 250, 255))
    for i in range(16):
        a = math.radians(i * 22.5)
        c.circle(cx + math.cos(a) * (R - 7), cy + math.sin(a) * (R - 7), 2.2, (128, 226, 228, 255))
    return _image(c)


def _hg_hologram():
    import generate_textures as g
    c = g.Canvas(232, 188)
    c.rect(0, 0, 232, 188, (160, 246, 250, 70), 6)
    c.frame(1, 1, 231, 187, (210, 255, 255, 190), 2.2, 6)
    for k in range(5):
        c.line(6, 18 + k * 36, 226, 18 + k * 36, (210, 255, 255, 30), 1.4)
    g._hg_board(c, 116, 94, 170)
    return _image(c)


def hologame_model():
    k = (58, 64, 78, 255)
    x0, y0 = HG_C
    s = [cyl((x0, y0, 0.0), (x0, y0, 0.12), HG_R, (48, 54, 66, 255), sides=40),
         cyl((x0, y0, 0.05), (x0, y0, 0.065), HG_R + 0.006, (128, 226, 228, 255), sides=40)]
    z = 0.123
    r = HG_R
    s.append(tex_quad((x0 - r, y0 + r, z), (x0 + r, y0 + r, z), (x0 + r, y0 - r, z), (x0 - r, y0 - r, z),
                      _hg_top(), "pod"))
    # The console: an upright kiosk on the side the pod faces, its screen tipped up.
    s.append(box(-0.16, 0.16, -0.49, -0.37, 0.0, 0.40, k))
    s.append(box(-0.17, 0.17, -0.50, -0.36, 0.40, 0.43, L(k, 0.3)))
    s.append(fitness.hexa([(-0.12, -0.495, 0.43), (0.12, -0.495, 0.43), (0.12, -0.38, 0.43), (-0.12, -0.38, 0.43),
                           (-0.12, -0.495, 0.44), (0.12, -0.495, 0.44), (0.12, -0.38, 0.47), (-0.12, -0.38, 0.47)],
                          (90, 220, 230, 255)))
    return s, None


def hologram_for(facing):
    """The hologram stands over the emitter facing whoever looks at it: a
    translucent pane turned toward the camera in every view, with its beam."""
    x0, y0 = HG_C
    # corners as they should land after fitness.turn(facing): build them in
    # the turned frame, then turn them back.
    back = {"south": "south", "north": "north", "east": "west", "west": "east"}[facing]
    cx, cy, _ = fitness.turn((x0, y0, 0.0), facing)

    def un(p):
        return fitness.turn(p, back)
    w, zt, zb = 0.38, 1.40, 0.40
    pic = _hg_hologram()
    pane = tex_quad(un((cx - w, cy, zt)), un((cx + w, cy, zt)), un((cx + w, cy, zb)), un((cx - w, cy, zb)),
                    _opaque(), "holo")
    beam = tex_quad(un((cx - w, cy, zb)), un((cx + w, cy, zb)), un((cx + 0.09, cy, 0.125)), un((cx - 0.09, cy, 0.125)),
                    _opaque(), "beam")
    return {"holo": (pane, pic), "beam": (beam, _hg_beam())}


def _hg_beam():
    import generate_textures as g
    c = g.Canvas(64, 64)
    for k in range(64):
        c.rect(0, k, 64, k + 1, (150, 240, 245, int(20 + k * 0.6)))
    return _image(c)


def build_hologame(out):
    solids, _ = hologame_model()
    size, origin, off, ds = _fit([solids + [g for g, _ in hologram_for(f).values()] for f in FACINGS])
    for f in FACINGS:
        _render_all(solids, hologram_for(f), size, origin, f).save(os.path.join(out, "HologamePod_%s.png" % f))
    print("  HologamePod_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- pool filter
def pool_filter_model():
    steel, tank = (150, 156, 166, 255), (62, 112, 168, 255)
    skid = (96, 100, 110, 255)
    s = [box(-0.42, 0.42, -0.95, 0.95, 0.0, 0.08, skid)]
    for x in (-0.36, 0.36):                                   # bolts along the skid
        for y in (-0.8, -0.3, 0.2, 0.7):
            s.append(box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.08, 0.095, D(skid, 0.7)))
    # The tank at the back, a lid with a gauge.
    s.append(cyl((0, 0.42, 0.08), (0, 0.42, 1.0), 0.38, tank, sides=36))
    s.append(cyl((0, 0.42, 0.40), (0, 0.42, 0.42), 0.385, D(tank, 0.75), sides=36))
    s.append(cyl((0, 0.42, 0.72), (0, 0.42, 0.74), 0.385, D(tank, 0.75), sides=36))
    s.append(cyl((0, 0.42, 1.0), (0, 0.42, 1.05), 0.34, L(tank, 0.2), sides=36))
    s.append(cyl((0, 0.42, 1.05), (0, 0.42, 1.09), 0.06, steel, sides=16))
    # The pump lying along the skid, ribbed, its fan cover at the front end.
    s.append(cyl((0, -0.12, 0.27), (0, -0.74, 0.27), 0.18, steel, sides=28))
    for y in (-0.22, -0.32, -0.42, -0.52, -0.62):
        s.append(cyl((0, y, 0.27), (0, y - 0.03, 0.27), 0.186, D(steel, 0.8), sides=28))
    s.append(cyl((0, -0.74, 0.27), (0, -0.80, 0.27), 0.19, (60, 64, 72, 255), sides=28))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        s.append(fitness.rod((0, -0.805, 0.27), (math.cos(a) * 0.16, -0.805, 0.27 + math.sin(a) * 0.16), 0.012, steel))
    s.append(fitness.rod((0, -0.12, 0.30), (0, 0.06, 0.30), 0.045, steel))     # pipe into the tank
    s.append(box(-0.22, 0.22, -0.82, -0.06, 0.08, 0.10, D(skid, 0.85)))         # pump mount
    # The control box on its post, three green lamps.
    s.append(box(0.30, 0.33, -0.90, -0.87, 0.08, 0.55, steel))
    s.append(box(0.22, 0.40, -0.92, -0.80, 0.50, 0.66, (40, 44, 52, 255)))
    for i in range(3):
        x = 0.25 + i * 0.05
        s.append(box(x, x + 0.03, -0.925, -0.92, 0.58, 0.62, (90, 220, 120, 255)))
    return s


def build_pool_filter(out):
    solids = pool_filter_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "PoolFilter_%s.png" % f))
    print("  PoolFilter_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- karaoke machine
KA_W = 0.40
KA_FRONT, KA_BACKY = -0.30, 0.16
KA_BODY_TOP = 0.62
KA_SCR = ((-0.24, 0.67), (-0.10, 1.02))       # screen panel: (y, z) at its foot and its top
KA_MARQ = (1.02, 1.16)


def _ka_crops(front):
    import generate_textures as g
    return {"marquee": front.crop((g.KA_FX0, g.KA_TOP, g.KA_FX1, g.KA_MARQ)),
            "screen": front.crop((g.KA_FX0 + 5, g.KA_MARQ, g.KA_FX1 - 5, g.KA_SCR_BOT)),
            "speakers": front.crop((g.KA_FX0, g.KA_DECK, g.KA_FX1, g.KA_BASE))}


def _ka_back_crop(back):
    import generate_textures as g
    return back.crop((g.KA_FX0, g.KA_MARQ, g.KA_FX1, g.KA_BASE))


def _ka_side_art():
    import generate_textures as g
    c = g.Canvas(132, 120)
    c.rect(0, 0, 132, 120, g.KA_CASE)
    c.poly([(0, 92), (132, 64), (132, 78), (0, 106)], g.KA_TRIM)
    c.circle(54, 58, 11, g.KA_TRIM)                         # a note
    c.rect(62, 14, 67, 58, g.KA_TRIM, 1)
    c.poly([(65, 14), (88, 24), (88, 34), (65, 26)], g.KA_TRIM)
    return _image(c)


def karaoke_model(front, back):
    import generate_textures as g
    case = g.KA_CASE
    cr, bk = _ka_crops(front), _ka_back_crop(back)
    W, F, B = KA_W, KA_FRONT, KA_BACKY
    s = [box(-W + 0.02, W - 0.02, F + 0.02, B - 0.02, 0.0, 0.08, D(case, 0.6)),        # plinth
         box(-W, W, F, B, 0.08, KA_BODY_TOP, case),                                       # speaker cabinet
         box(-W - 0.01, W + 0.01, -0.42, -0.10, KA_BODY_TOP, KA_BODY_TOP + 0.05, L(case, 0.32)),   # deck
         box(-W, W, -0.10, B, KA_BODY_TOP, KA_MARQ[0], case),                             # upper body
         box(-W, W, -0.16, B, KA_MARQ[0], KA_MARQ[1], D(case, 0.7)),                      # marquee box
         box(-W + 0.03, W - 0.03, -0.13, B - 0.03, KA_MARQ[1], KA_MARQ[1] + 0.012, L(case, 0.12))]   # lid
    # the mic lying on the deck, two buttons
    s.append(fitness.rod((-0.22, -0.30, KA_BODY_TOP + 0.065), (0.08, -0.30, KA_BODY_TOP + 0.065), 0.016, (170, 172, 184, 255)))
    s.append(cyl((0.10, -0.30, KA_BODY_TOP + 0.05), (0.10, -0.30, KA_BODY_TOP + 0.09), 0.03, (206, 208, 218, 255), 12))
    for x, col in ((-0.30, (226, 182, 78, 255)), (0.30, (110, 196, 150, 255))):
        s.append(cyl((x, -0.37, KA_BODY_TOP + 0.05), (x, -0.37, KA_BODY_TOP + 0.065), 0.025, col, 12))
    e = 0.003
    (yf, zf), (yt, zt) = KA_SCR
    s.append(fitness.hexa([(-W, yf, zf - 0.01), (W, yf, zf - 0.01), (W, -0.10, zf - 0.01), (-W, -0.10, zf - 0.01),
                           (-W, yt, zt), (W, yt, zt), (W, -0.10, zt), (-W, -0.10, zt)], D(case, 0.5)))
    # artwork on the faces
    s.append(tex_quad((-W + 0.04, yt - e, zt - 0.01), (W - 0.04, yt - e, zt - 0.01),
                      (W - 0.04, yf - e, zf), (-W + 0.04, yf - e, zf), cr["screen"], "screen"))
    s.append(tex_quad((-W, -0.16 - e, KA_MARQ[1]), (W, -0.16 - e, KA_MARQ[1]),
                      (W, -0.16 - e, KA_MARQ[0]), (-W, -0.16 - e, KA_MARQ[0]), cr["marquee"], "marquee"))
    s.append(tex_quad((-W, F - e, KA_BODY_TOP), (W, F - e, KA_BODY_TOP),
                      (W, F - e, 0.08), (-W, F - e, 0.08), cr["speakers"], "speakers"))
    s.append(tex_quad((W, B + e, KA_MARQ[0]), (-W, B + e, KA_MARQ[0]),
                      (-W, B + e, 0.08), (W, B + e, 0.08), bk, "back"))
    side = _ka_side_art()
    s.append(tex_quad((W + e, F, KA_BODY_TOP), (W + e, B, KA_BODY_TOP), (W + e, B, 0.08), (W + e, F, 0.08), side, "sideR"))
    s.append(tex_quad((-W - e, B, KA_BODY_TOP), (-W - e, F, KA_BODY_TOP), (-W - e, F, 0.08), (-W - e, B, 0.08), side, "sideL"))
    return s


def build_karaoke(front, back, frames_south, frames_notes, out):
    """frames_south: face-on frame canvases (screen, marquee chase, speakers);
    frames_notes: notes-only canvases, drawn floating over the marquee."""
    import generate_textures as g
    solids = karaoke_model(_image(front), _image(back))
    size, origin, off, ds = _fit([solids])
    size = (size[0], size[1] + 60)               # room for the notes rising over it
    origin = (origin[0], origin[1] + 60)
    off = (origin[1] - size[1] / 2.0) / S - fitness.RW_K * fitness.RW_Z0
    ds = size[0] / float(S)
    if size[0] != size[1]:
        n = max(size)
        origin = (origin[0] + (n - size[0]) // 2, origin[1] + (n - size[1]) // 2)
        size = (n, n)
        off = (origin[1] - n / 2.0) / S - fitness.RW_K * fitness.RW_Z0
        ds = n / float(S)
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "KaraokeMachine_%s.png" % f))
    # Frames: the face-on frame's artwork laid on the same faces, and the notes
    # pasted floating over the top centre of the machine.
    scale = S / (128 / 1.2)
    for i, (fs, fn) in enumerate(zip(frames_south, frames_notes)):
        cr = _ka_crops(_image(fs))
        notes = _image(fn)
        notes = notes.resize((int(notes.width * scale), int(notes.height * scale)), Image.LANCZOS)
        for f in FACINGS:
            img = fitness.render(solids, f, size, origin, up=RW_UP,
                                 overlay={"screen": cr["screen"], "marquee": cr["marquee"], "speakers": cr["speakers"]})
            px, py = _project(origin, _turn((0.0, 0.1, KA_MARQ[1]), f))
            img.alpha_composite(notes, (int(px - 64 * scale), int(py - (g.KA_TOP + 30) * scale)))
            img.save(os.path.join(out, "KaraokeMachineSing%s_%d.png" % (f.capitalize(), i)))
    print("  KaraokeMachine + KaraokeMachineSing frames  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- aquarium
AQ_X, AQ_Y = 0.92, 0.24            # the tank's half-length and half-depth
AQ_STAND = 0.42                    # top of the stand
AQ_TANK = 1.36                     # top of the glass
AQ_WATER = 1.31                    # the water's surface


def _aq_front(frame=None, total=8, dim=1.0):
    """The water through the long glass, flat."""
    import generate_textures as g
    c = g.Canvas(236, 120)
    g._aq_water(c, 0, 0, 236, 120, dim)
    c.rect(0, 0, 236, 8, (255, 255, 255, 26), 0)
    c.line(2, 3, 234, 3, (200, 235, 245, 120), 1.2)
    return _image(c)


def _aq_top(frame=None, total=8):
    """The tank from above: the old flat drawing's water."""
    import generate_textures as g
    tmp = g.Canvas(256, 128)
    g.draw_tank_contents(tmp, frame, total)
    tx0, ty0, tx1, ty1 = g.TANK
    return _image(tmp).crop((tx0, ty0, tx1, ty1))


def _aq_stand_front():
    import generate_textures as g
    c = g.Canvas(236, 80)
    c.rect(0, 0, 236, 80, g.AQ_WOOD)
    for dx in (59, 118, 177):
        c.line(dx, 4, dx, 76, D(g.AQ_WOOD, 0.6), 1.6)
    for kx in (52, 66, 170, 184):
        c.circle(kx, 40, 2.6, (190, 160, 90, 255))
    c.rect(0, 0, 236, 6, D(g.AQ_WOOD, 0.7))
    return _image(c)


def aquarium_model():
    import generate_textures as g
    X, Y = AQ_X, AQ_Y
    wood, frame = g.AQ_WOOD, g.AQ_FRAME
    s = [box(-X - 0.04, X + 0.04, -Y - 0.04, Y + 0.04, 0.0, AQ_STAND, wood),
         box(-X - 0.05, X + 0.05, -Y - 0.05, Y + 0.05, AQ_STAND - 0.04, AQ_STAND, D(wood, 0.7))]
    e = 0.003
    for sy in (-1, 1):                              # the stand's doors, front and back
        y = sy * (Y + 0.04 + e)
        a, b = ((-X - 0.04, y, AQ_STAND - 0.04), (X + 0.04, y, AQ_STAND - 0.04)) if sy < 0 else \
               ((X + 0.04, y, AQ_STAND - 0.04), (-X - 0.04, y, AQ_STAND - 0.04))
        s.append(tex_quad(a, b, (b[0], y, 0.02), (a[0], y, 0.02), _aq_stand_front(), "stand%d" % sy))
    # The glass box: the water seen through each side, the frame round it.
    zb, zt = AQ_STAND, AQ_TANK
    for sy, tag in ((-1, "front"), (1, "back")):
        y = sy * (Y + e)
        a, b = ((-X, y, AQ_WATER), (X, y, AQ_WATER)) if sy < 0 else ((X, y, AQ_WATER), (-X, y, AQ_WATER))
        s.append(tex_quad(a, b, (b[0], y, zb + 0.02), (a[0], y, zb + 0.02),
                          _aq_front(dim=1.0 if sy < 0 else 0.8), tag))
    for sx, tag in ((1, "endR"), (-1, "endL")):
        x = sx * (X + e)
        a, b = ((x, -Y, AQ_WATER), (x, Y, AQ_WATER)) if sx > 0 else ((x, Y, AQ_WATER), (x, -Y, AQ_WATER))
        s.append(tex_quad(a, b, (x, b[1], zb + 0.02), (x, a[1], zb + 0.02), _aq_front(dim=0.85), tag))
    # the inside of the box, so the sides have something behind them
    s.append(box(-X, X, -Y, Y, zb, AQ_WATER - 0.002, (40, 90, 104, 255)))
    s.append(tex_quad((-X, Y, AQ_WATER), (X, Y, AQ_WATER), (X, -Y, AQ_WATER), (-X, -Y, AQ_WATER), _aq_top(), "top"))
    # frame: corner posts and the rims
    for x in (-X, X):
        for y in (-Y, Y):
            s.append(box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, zb, zt, frame))
    for z0, z1 in ((zb, zb + 0.03), (zt - 0.03, zt)):
        s.append(box(-X - 0.02, X + 0.02, -Y - 0.02, -Y + 0.02, z0, z1, frame))
        s.append(box(-X - 0.02, X + 0.02, Y - 0.02, Y + 0.02, z0, z1, frame))
        s.append(box(-X - 0.02, -X + 0.02, -Y, Y, z0, z1, frame))
        s.append(box(X - 0.02, X + 0.02, -Y, Y, z0, z1, frame))
    # The light, a slim bar along the back rim, and the filter hung on one end.
    s.append(box(-X + 0.06, X - 0.06, Y - 0.05, Y + 0.01, zt, zt + 0.03, (54, 58, 66, 255)))
    s.append(box(-X + 0.10, X - 0.10, Y - 0.051, Y - 0.046, zt + 0.005, zt + 0.025, (240, 246, 220, 255)))
    s.append(box(X + 0.02, X + 0.10, -0.10, 0.10, zt - 0.26, zt + 0.04, (60, 64, 70, 255)))
    return s


def build_aquarium(frames_front, frames_top, out):
    """frames_front: (bubbles, light) canvases drawn over the old long glass
    (generate_textures.AQ_GLASS); frames_top: the from-above loop, flat."""
    import generate_textures as g
    solids = aquarium_model()
    size, origin, off, ds = _fit([solids])
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "Aquarium_%s.png" % f))
    x0, y0, x1, y1 = g.AQ_GLASS
    for i, (ff, ft) in enumerate(zip(frames_front, frames_top)):
        glass = ff.crop((x0, y0, x1, y1))
        top = ft
        for f in FACINGS:
            img = fitness.render(solids, f, size, origin, up=RW_UP,
                                 overlay={"front": glass, "back": glass, "top": top})
            img.save(os.path.join(out, "AquariumLife%s_%d.png" % (f.capitalize(), i)))
    # Where the fish swim, in tiles from the texture's centre: the long glass
    # facing north or south, the water's surface (looked down into) facing
    # east or west.
    def rect_of(points, facing):
        ps = [_project(origin, _turn(p, facing)) for p in points]
        xs, ys = [p[0] for p in ps], [p[1] for p in ps]
        cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        return ((cx - size[0] / 2.0) / S, (size[1] / 2.0 - cy) / S), ((max(xs) - min(xs)) / S, (max(ys) - min(ys)) / S)
    X, Y = AQ_X, AQ_Y
    glass = rect_of([(-X, -Y, AQ_WATER - 0.03), (X, -Y, AQ_WATER - 0.03), (X, -Y, AQ_STAND + 0.09), (-X, -Y, AQ_STAND + 0.09)], "south")
    top = rect_of([(-X + 0.05, -Y + 0.03, AQ_WATER), (X - 0.05, -Y + 0.03, AQ_WATER), (X - 0.05, Y - 0.07, AQ_WATER), (-X + 0.05, Y - 0.07, AQ_WATER)], "east")
    print("  Aquarium + AquariumLife frames  (3D, %dx%d)" % size)
    return ds, off, glass, top
