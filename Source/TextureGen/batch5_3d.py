"""Table tennis, air hockey, the jigsaw / board game table and giant
four-in-a-row, modelled in 3D and drawn the way vanilla furniture is
(fitness.render with fitness.RW_UP; see fitness.RW_K).

The ball, the puck, the puzzle and the boards are drawn by the game on the
playing surface; their comps take a surfaceHeight (model z, tiles) and lift
what they draw to it the way the renderer does (CompExercise.HeightK /
HeightZ0), so it lands on the top rather than on the floor.

Model coordinates are tiles, facing south: x across, y north, z up, from the
footprint's centre. Each build returns (drawSize, drawOffset) for the defs.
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


def _fit(models):
    return fitness.fit_canvas(models)


def _top(z, hx, hy, picture, tag="top"):
    return tex_quad((-hx, hy, z), (hx, hy, z), (hx, -hy, z), (-hx, -hy, z), picture, tag)


def _legs(xs, ys, z1, half, colour):
    return [box(x - half, x + half, y - half, y + half, 0.0, z1, colour) for x in xs for y in ys]


def _render_set(solids, stem, size, origin, out):
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "%s_%s.png" % (stem, f)))


# --------------------------------------------------------------------------- table tennis
TT_Z = 0.76                     # the top's surface
TT_HX, TT_HY = 0.80, 1.37


def _tt_top():
    import generate_textures as g
    c = g.Canvas(256, 440)
    top = (46, 104, 88, 255)
    c.rect(0, 0, 256, 440, top)
    c.frame(4, 4, 252, 436, (240, 240, 236, 255), 4.0, 1)
    c.line(128, 6, 128, 434, (240, 240, 236, 200), 2.0)
    return _image(c)


def _tt_net():
    """The net: a white tape along the top over a fine mesh you can see
    through (its holes are transparent, so they are holes in the model)."""
    w, h = 300, 40
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if y < 7 or x % 6 == 0 or y % 6 == 0 or y >= h - 2:
                px[x, y] = (250, 250, 252, 255) if y < 7 else (210, 210, 220, 255)
    return img


def table_tennis_model():
    top = (46, 104, 88, 255)
    leg = (150, 156, 164, 255)
    s = _legs((-0.62, 0.62), (-1.15, -0.45, 0.45, 1.15), TT_Z - 0.04, 0.035, leg)
    s.append(box(-0.66, 0.66, -0.03, 0.03, 0.10, 0.14, D(leg, 0.8)))             # cross bar
    s.append(box(-0.04, 0.04, -1.15, 1.15, 0.10, 0.14, D(leg, 0.8)))
    s.append(box(-TT_HX, TT_HX, -TT_HY, TT_HY, TT_Z - 0.04, TT_Z, D(top, 0.7)))
    s.append(_top(TT_Z + 0.002, TT_HX, TT_HY, _tt_top()))
    # The net across the middle, on its two posts.
    nz0, nz1, nx = TT_Z + 0.002, TT_Z + 0.15, TT_HX + 0.10
    for y, a, b in ((-0.004, (-nx, nz1), (nx, nz1)), (0.004, (nx, nz1), (-nx, nz1))):
        s.append(tex_quad((a[0], y, nz1), (b[0], y, nz1), (b[0], y, nz0), (a[0], y, nz0), _tt_net(), "net"))
    for sx in (-1, 1):
        s.append(box(sx * nx - 0.02, sx * nx + 0.02, -0.02, 0.02, TT_Z - 0.06, nz1 + 0.01, (60, 60, 66, 255)))
    return s


def build_table_tennis(out):
    solids = table_tennis_model()
    size, origin, off, ds = _fit([solids])
    _render_set(solids, "TableTennisTable", size, origin, out)
    print("  TableTennisTable_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- air hockey
AH_Z = 0.78
AH_HX, AH_HY = 0.40, 0.90


def _ah_top():
    import generate_textures as g
    c = g.Canvas(160, 360)
    surface = (226, 236, 244, 255)
    c.rect(0, 0, 160, 360, surface)
    for y in range(8, 356, 10):
        for x in range(8, 156, 10):
            c.circle(x, y, 1.1, D(surface, 0.82))
    c.line(2, 180, 158, 180, (206, 70, 62, 200), 2.6)
    c.ring(80, 180, 28, 25.6, (206, 70, 62, 200))
    for y, col in ((0, (60, 110, 190, 220)), (360, (206, 70, 62, 220))):
        c.ring(80, y, 32, 29.6, col)
    return _image(c)


def air_hockey_model():
    rail = (44, 60, 120, 255)
    s = _legs((-0.34, 0.34), (-0.80, 0.80), 0.30, 0.04, (120, 126, 140, 255))
    s.append(box(-0.46, 0.46, -0.96, 0.96, 0.30, AH_Z - 0.01, D(rail, 0.75)))       # the cabinet
    s.append(_top(AH_Z, AH_HX, AH_HY, _ah_top()))
    # The rail round the top, a slot at each end for the goals.
    W, H, t, rz = 0.46, 0.96, 0.06, AH_Z + 0.05
    for sx in (-1, 1):
        s.append(box(sx * W - (t if sx > 0 else 0), sx * W + (t if sx < 0 else 0), -H, H, AH_Z - 0.01, rz, rail))
    for sy in (-1, 1):
        y0, y1 = (sy * H - t, sy * H) if sy > 0 else (sy * H, sy * H + t)
        for a, b in ((-W, -0.14), (0.14, W)):
            s.append(box(a, b, y0, y1, AH_Z - 0.01, rz, rail))
        s.append(box(-0.14, 0.14, y0, y1, AH_Z - 0.01, AH_Z + 0.005, (24, 24, 30, 255)))     # goal slot
    # Score lights along the side.
    for k in range(6):
        y = -0.30 + k * 0.12
        s.append(box(W, W + 0.006, y - 0.035, y + 0.035, 0.58, 0.64,
                     (240, 90, 80, 255) if k < 3 else (90, 160, 240, 255)))
    return s


def build_air_hockey(out):
    solids = air_hockey_model()
    size, origin, off, ds = _fit([solids])
    _render_set(solids, "AirHockeyTable", size, origin, out)
    print("  AirHockeyTable_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- game table
GT_Z = 0.74
GT_H = 0.97                     # the tabletop's half-width
GT_PLAY = 0.80                  # the play surface's: the comps' 2x2 overlays fit it


def _gt_top():
    import generate_textures as g
    wood = (150, 104, 62, 255)
    c = g.Canvas(256, 256)
    c.rect(0, 0, 256, 256, wood)
    for k in range(1, 6):
        c.line(0, k * 42, 256, k * 42, D(wood, 0.85), 1.4)
    m = 128 * (1 - GT_PLAY / GT_H)
    c.rect(m - 5, m - 5, 256 - m + 5, 256 - m + 5, D(wood, 0.6), 6)
    c.rect(m, m, 256 - m, 256 - m, (236, 228, 206, 255), 5)
    c.frame(m, m, 256 - m, 256 - m, (210, 198, 170, 255), 2, 5)
    return _image(c)


def game_table_model():
    wood = (150, 104, 62, 255)
    s = _legs((-0.84, 0.84), (-0.84, 0.84), GT_Z - 0.06, 0.06, D(wood, 0.7))
    s.append(box(-0.90, 0.90, -0.90, 0.90, GT_Z - 0.16, GT_Z - 0.06, D(wood, 0.85)))    # apron
    s.append(box(-GT_H, GT_H, -GT_H, GT_H, GT_Z - 0.06, GT_Z, wood))
    s.append(_top(GT_Z + 0.002, GT_H, GT_H, _gt_top()))
    return s


def build_game_table(out):
    solids = game_table_model()
    size, origin, off, ds = _fit([solids])
    fitness.render(solids, "south", size, origin, up=RW_UP).save(os.path.join(out, "JigsawTable.png"))
    print("  JigsawTable.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- four in a row
FR_HW = 0.79                    # the frame's half-width
FR_Z0, FR_Z1 = 0.22, 1.42       # its foot and top


def _four_crop(canvas):
    import generate_textures as g
    x0, y0 = g.FOUR_X0 - 10, g.FOUR_Y0 - 6
    x1, y1 = g.FOUR_X0 + g.FOUR_COLS * g.FOUR_CELL + 10, g.FOUR_Y0 + g.FOUR_ROWS * g.FOUR_CELL + 6
    return _image(canvas).crop((x0, y0, x1, y1))


def _four_faces():
    import generate_textures as g
    front, back = g.Canvas(256, g.FOUR_H), g.Canvas(256, g.FOUR_H)
    g._four_face(front)
    g._four_face(back, back=True)
    return _four_crop(front), _four_crop(back).transpose(Image.FLIP_LEFT_RIGHT)


FR_LEAN = math.radians(32)       # leaning back on an A-frame, like an easel
FR_Y0 = -0.24                    # where its foot stands


def _fr(x, t, out=0.0):
    """A point on the leaning frame: x across, t up its face (0 foot, 1 top),
    `out` tiles off its front face (negative: off the back)."""
    h = FR_Z1 - FR_Z0
    ny, nz = -math.cos(FR_LEAN), math.sin(FR_LEAN)         # out of the front
    return (x, FR_Y0 + t * h * math.sin(FR_LEAN) + ny * out, FR_Z0 + t * h * math.cos(FR_LEAN) + nz * out)


def four_model():
    wood = (120, 88, 56, 255)
    frame = (48, 92, 176, 255)
    front, back = _four_faces()
    s = []
    th = 0.035
    s.append(hexa([_fr(-FR_HW, 0, th), _fr(FR_HW, 0, th), _fr(FR_HW, 0, -th), _fr(-FR_HW, 0, -th),
                   _fr(-FR_HW, 1, th), _fr(FR_HW, 1, th), _fr(FR_HW, 1, -th), _fr(-FR_HW, 1, -th)], frame))
    e = th + 0.003
    s.append(tex_quad(_fr(-FR_HW, 1, e), _fr(FR_HW, 1, e), _fr(FR_HW, 0, e), _fr(-FR_HW, 0, e), front, "face"))
    s.append(tex_quad(_fr(FR_HW, 1, -e), _fr(-FR_HW, 1, -e), _fr(-FR_HW, 0, -e), _fr(FR_HW, 0, -e), back, "back"))
    top_rail = [_fr(-FR_HW - 0.01, 1, th + 0.01), _fr(FR_HW + 0.01, 1, th + 0.01), _fr(FR_HW + 0.01, 1, -th - 0.01), _fr(-FR_HW - 0.01, 1, -th - 0.01)]
    s.append(hexa(top_rail + [(x, y, z + 0.03) for x, y, z in top_rail], L(frame, 0.2)))
    for sx in (-1, 1):
        x = sx * (FR_HW + 0.04)
        foot, top = _fr(x, 0), _fr(x, 1)
        s.append(rod((x, foot[1], 0.0), top, 0.03, wood))                     # the frame's leg
        s.append(rod((x, 0.42, 0.0), _fr(x, 0.92), 0.028, wood))             # and its prop behind
        s.append(box(x - 0.05, x + 0.05, foot[1] - 0.10, 0.46, 0.0, 0.05, wood))   # the foot rail
    return s


def build_four(out, total=16):
    import generate_textures as g
    solids = four_model()
    size, origin, off, ds = _fit([solids])
    _render_set(solids, "FourInARow", size, origin, out)
    g.four_in_a_row_frames(total)              # the flat disc frames, read back below
    for i in range(total):
        flat = Image.open(os.path.join(out, "FourInARowDiscs_%d.png" % i)).convert("RGBA")
        x0, y0 = g.FOUR_X0 - 10, g.FOUR_Y0 - 6
        x1, y1 = g.FOUR_X0 + g.FOUR_COLS * g.FOUR_CELL + 10, g.FOUR_Y0 + g.FOUR_ROWS * g.FOUR_CELL + 6
        discs = flat.crop((x0, y0, x1, y1))
        overlay = {"face": discs, "back": discs.transpose(Image.FLIP_LEFT_RIGHT)}
        for f in FACINGS:
            fitness.render(solids, f, size, origin, up=RW_UP, overlay=overlay).save(
                os.path.join(out, "FourInARowDiscs%s_%d.png" % (f.capitalize(), i)))
        os.remove(os.path.join(out, "FourInARowDiscs_%d.png" % i))
    print("  FourInARow + FourInARowDiscs{Facing} frames  (3D, %dx%d)" % size)
    return ds, off


def _keep_changes(frame, base, tol=6):
    """A frame drawn over the base only needs what differs from it: the rest
    is made transparent, which keeps the strips small."""
    import numpy as np
    f = np.asarray(frame, np.int16)
    b = np.asarray(base, np.int16)
    same = (np.abs(f - b).max(axis=2) <= tol)
    out = f.copy()
    out[same] = 0
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def sphere(c, r, colour, n=8):
    from batch4_3d import sphere as _s
    return _s(c, r, colour, n)


# --------------------------------------------------------------------------- cornhole
CH_HX, CH_HY = 0.34, 0.90       # the board's deck
CH_LOW, CH_HIGH = 0.07, 0.36    # its top at the near and the hole end
CH_HOLE_Y, CH_HOLE_R = 0.58, 0.11


def ch_top_z(y):
    return CH_LOW + (CH_HIGH - CH_LOW) * (y + CH_HY) / (2 * CH_HY)


def _ch_deck():
    import generate_textures as g
    c = g.Canvas(176, 464)
    for k in range(24):                                   # paler toward the raised end
        t = k / 23.0
        shade = tuple(int(g.CH_PLANK_LT[i] + (g.CH_PLANK_DK[i] - g.CH_PLANK_LT[i]) * t * 0.7) for i in range(3))
        c.rect(0, k * 464 / 24.0, 176, (k + 1) * 464 / 24.0 + 1, shade + (255,))
    for k in range(1, 5):
        c.line(k * 35.2, 4, k * 35.2, 460, g.CH_SEAM, 2.0)
    hy = (CH_HY - CH_HOLE_Y) / (2 * CH_HY) * 464
    hr = CH_HOLE_R / (2 * CH_HX) * 176
    c.circle(88, hy, hr + 3, g.CH_PLANK_DK)
    c.circle(88, hy, hr, (34, 28, 22, 255))
    c.circle(88, hy - 2, hr * 0.75, (20, 16, 12, 255))
    return _image(c)


def cornhole_model():
    import generate_textures as g
    dk = g.CH_PLANK_DK
    s = []
    t = 0.04
    y0, y1 = -CH_HY, CH_HY
    s.append(hexa([(-CH_HX, y0, CH_LOW - t), (CH_HX, y0, CH_LOW - t), (CH_HX, y1, CH_HIGH - t), (-CH_HX, y1, CH_HIGH - t),
                   (-CH_HX, y0, CH_LOW), (CH_HX, y0, CH_LOW), (CH_HX, y1, CH_HIGH), (-CH_HX, y1, CH_HIGH)], g.CH_PLANK))
    # Side rails down to the floor at the low end, deeper toward the high one.
    for sx in (-1, 1):
        x0, x1 = (CH_HX - 0.03, CH_HX) if sx > 0 else (-CH_HX, -CH_HX + 0.03)
        s.append(hexa([(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, CH_HIGH - 0.16), (x0, y1, CH_HIGH - 0.16),
                       (x0, y0, CH_LOW - t), (x1, y0, CH_LOW - t), (x1, y1, CH_HIGH - t), (x0, y1, CH_HIGH - t)], dk))
    s.append(box(-CH_HX, CH_HX, y1 - 0.03, y1, CH_HIGH - 0.16, CH_HIGH - t, dk))      # the raised end's face
    for sx in (-1, 1):                                                                # folding legs
        x = sx * (CH_HX - 0.06)
        s.append(rod((x, y1 - 0.10, CH_HIGH - 0.10), (x, y1 - 0.02, 0.0), 0.022, D(dk, 0.85)))
    s.append(tex_quad((-CH_HX, y1, CH_HIGH + 0.002), (CH_HX, y1, CH_HIGH + 0.002),
                      (CH_HX, y0, CH_LOW + 0.002), (-CH_HX, y0, CH_LOW + 0.002), _ch_deck(), "deck"))
    return s


def build_cornhole(out):
    solids = cornhole_model()
    size, origin, off, ds = _fit([solids])
    _render_set(solids, "CornholeBoard", size, origin, out)
    print("  CornholeBoard_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off


# --------------------------------------------------------------------------- lanes
LN_HY = 3.46
LN_Z = 0.10                     # the lane's surface
LN_W = 0.31                     # half the lane's width
LN_PIN_H = 0.32                 # a little larger than life, so they read from above
LN_BALL_R = 0.065
LN_DECK_Y = 2.55                # the head pin's spot
LN_FOUL_Y = -2.6


def _deck_y(modern):
    """The head pin's spot: the bowling deck sits clear of the pinsetter."""
    return LN_DECK_Y - (0.30 if modern else 0.0)


def _lane_picture(modern):
    import generate_textures as g
    pal = g.LANE_MODERN if modern else g.LANE_RUSTIC
    W, H = 160, 1772                                  # 2 * LN_W by 2 * LN_HY, at 256 px a tile
    k = H / (2 * LN_HY)
    c = g.Canvas(W, H)
    c.rect(0, 0, W, H, pal["lane"])
    for x in range(10, W, 13):
        c.line(x, 0, x, H, pal["plank"], 1.6)

    def Y(y):
        return (LN_HY - y) * k
    d = _deck_y(modern) - 0.25
    c.rect(0, 0, W, Y(d), pal["deck"])
    c.line(0, Y(d), W, Y(d), (120, 88, 54, 190), 3)
    c.line(0, Y(LN_FOUL_Y), W, Y(LN_FOUL_Y), pal["foul"], 5)
    if modern:
        for i, ax in enumerate((28, 54, 80, 106, 132)):                   # aiming arrows
            y = Y(-1.6) - (2 - abs(i - 2)) * 14
            c.poly([(ax, y - 14), (ax - 8, y + 6), (ax + 8, y + 6)], (188, 146, 92, 220))
        for dx in (28, 54, 80, 106, 132):                                   # approach dots
            c.circle(dx, Y(-3.0), 4, (150, 120, 80, 220))
    return _image(c)


def _pin_spots(modern):
    if modern:
        across, rows = 0.17, ((0.0,), (-0.5, 0.5), (-1, 0, 1), (-1.5, -0.5, 0.5, 1.5))
        step = 0.15
    else:                                             # skittles: a diamond of nine
        across, rows = 0.15, ((0.0,), (-0.5, 0.5), (-1, 0, 1), (-0.5, 0.5), (0.0,))
        step = 0.13
    out = []
    for r, xs in enumerate(rows):
        for k, a in enumerate(xs):
            out.append((a * across, _deck_y(modern) + r * step, r, k))
    return out


PIN_PROFILE = [(0, 0.34), (0.1, 0.5), (0.3, 0.46), (0.52, 0.26), (0.62, 0.2), (0.72, 0.26),
               (0.86, 0.3), (0.97, 0.22), (1.0, 0.0)]


def pin(foot, axis):
    """A turned pin standing on foot along the unit axis (straight up, or
    tipped over), with two red bands at its neck."""
    white, red = (240, 236, 226, 255), (196, 62, 54, 255)
    s = []
    R = 0.11
    pts = [(tuple(foot[k] + axis[k] * t * LN_PIN_H for k in range(3)), r * R) for t, r in PIN_PROFILE]
    for i, ((p0, r0), (p1, r1)) in enumerate(zip(pts, pts[1:])):
        s.append(cyl(p0, p1, max(r0, 0.004), red if i in (5,) else white, 10, r1=max(r1, 0.004),
                     level_caps=False))
    return s


def lane_model(modern, phase=None):
    """The lane; phase None stands the pins up with the ball at the bowler's
    end, a number rolls the ball down and, past 0.72, scatters the pins."""
    import generate_textures as g
    pal = g.LANE_MODERN if modern else g.LANE_RUSTIC
    frame, gutter = pal["frame"], pal["gutter"]
    s = [box(-0.46, 0.46, -LN_HY, LN_HY, 0.0, LN_Z - 0.04, D(frame, 0.85))]
    s.append(box(-LN_W, LN_W, -LN_HY, LN_HY, LN_Z - 0.04, LN_Z, pal["lane"]))
    for sx in (-1, 1):
        a, b = (LN_W, 0.41) if sx > 0 else (-0.41, -LN_W)
        s.append(box(a, b, -LN_HY, LN_HY, LN_Z - 0.07, LN_Z - 0.04, gutter))            # gutters
        a, b = (0.41, 0.46) if sx > 0 else (-0.46, -0.41)
        s.append(box(a, b, -LN_HY, LN_HY, LN_Z - 0.04, LN_Z + 0.03, frame))             # rails
    s.append(tex_quad((-LN_W, LN_HY, LN_Z + 0.001), (LN_W, LN_HY, LN_Z + 0.001),
                      (LN_W, -LN_HY, LN_Z + 0.001), (-LN_W, -LN_HY, LN_Z + 0.001), _lane_picture(modern), "lane"))
    if modern:
        housing = (24, 26, 36, 255)
        s.append(box(-0.46, 0.46, LN_HY - 0.40, LN_HY, 0.0, 0.62, housing))           # the pinsetter
        s.append(box(-0.46, 0.46, LN_HY - 0.50, LN_HY - 0.40, 0.40, 0.62, housing))
        for k in range(4):
            x = -0.27 + k * 0.18
            s.append(box(x - 0.03, x + 0.03, LN_HY - 0.505, LN_HY - 0.50, 0.50, 0.56, (120, 200, 210, 255)))
        s.append(box(0.41, 0.46, -2.4, 2.2, LN_Z + 0.03, LN_Z + 0.07, (58, 64, 84, 255)))      # ball return
    else:
        s.append(box(-0.46, 0.46, LN_HY - 0.06, LN_HY, 0.0, 0.42, D(frame, 0.9)))         # a backstop
    # The pins.
    shove = 0.0 if phase is None or phase <= 0.72 else (phase - 0.72) / 0.28
    for x, y, r, k in _pin_spots(modern):
        ang = r * 1.7 + k * 2.3
        fx, fy = x + math.cos(ang) * 0.12 * shove, y + 0.10 * shove + math.sin(ang) * 0.08 * shove
        fx = max(-LN_W + 0.04, min(LN_W - 0.04, fx))
        tilt = (1.0 if (r + k) % 2 else -1.0) * min(1.0, shove * 1.3) * math.pi / 2 * 0.95
        hx, hy = math.cos(ang), 0.6 + 0.4 * abs(math.sin(ang))      # mostly away from the bowler
        hn = math.hypot(hx, hy)
        st = abs(math.sin(tilt))
        axis = (hx / hn * st * (1 if tilt >= 0 else -1), hy / hn * st, math.cos(tilt))
        lift = 0.04 * abs(math.sin(tilt))
        s += pin((fx, fy, LN_Z + lift), axis)
    # The ball.
    if phase is None:
        by, bx = -3.1, 0.0
    else:
        u = min(1.0, phase / 0.72)
        by = -3.1 + u * (_deck_y(modern) - 0.12 + 3.1)
        bx = 0.08 * math.sin(phase * 5)
    s.append(sphere((bx, by, LN_Z + LN_BALL_R), LN_BALL_R, pal["ball"], 8))
    return s


def build_lane(name, roll_name, modern, out, total=6):
    base = lane_model(modern)
    frames = [lane_model(modern, float(i) / (total - 1)) for i in range(total)]
    size, origin, off, ds = _fit([base, frames[-1]])
    renders = {}
    for f in FACINGS:
        img = fitness.render(base, f, size, origin, up=RW_UP)
        img.save(os.path.join(out, "%s_%s.png" % (name, f)))
        renders[f] = img
    for i, solids in enumerate(frames):
        for f in FACINGS:
            img = fitness.render(solids, f, size, origin, up=RW_UP)
            _keep_changes(img, renders[f]).save(os.path.join(out, "%s%s_%d.png" % (roll_name, f.capitalize(), i)))
    print("  %s + %s frames  (3D, %dx%d)" % (name, roll_name, size[0], size[1]))
    return ds, off


# --------------------------------------------------------------------------- gravball
def _gb_floor():
    import generate_textures as g
    c = g.Canvas(384, 384)
    mid = 192
    c.rect(0, 0, 384, 384, (26, 30, 46, 255))
    c.frame(4, 4, 380, 380, (92, 214, 226, 90), 3, 12)
    for k in range(1, 4):
        c.line(k * 96, 6, k * 96, 378, (72, 90, 120, 60), 2)
        c.line(6, k * 96, 378, k * 96, (72, 90, 120, 60), 2)
    c.ring(mid, mid, 96, 92, (104, 224, 232, 120))
    c.ring(mid, mid, 34, 30, (104, 224, 232, 150))
    c.line(6, mid, 378, mid, (104, 224, 232, 70), 3)
    for gy in (44, 340):                                        # where the goals stand
        c.ring(mid, gy, 30, 26, (126, 236, 240, 160))
    return _image(c)


def gravball_model():
    from batch4_3d import tube_ring
    s = [box(-1.46, 1.46, -1.46, 1.46, 0.0, 0.05, (18, 22, 34, 255))]
    s.append(_top(0.052, 1.42, 1.42, _gb_floor(), "floor"))
    post = (58, 66, 86, 255)
    for x in (-1.24, 1.24):                                     # emitter pylons
        for y in (-1.24, 1.24):
            s.append(cyl((x, y, 0.05), (x, y, 0.62), 0.07, post, 12, r1=0.05))
            s.append(cyl((x, y, 0.62), (x, y, 0.66), 0.08, (36, 40, 54, 255), 12))
            s.append(sphere((x, y, 0.72), 0.06, (170, 244, 248, 255), 7))
    for sy in (-1, 1):                                          # the goals: level hoops on a post
        y = sy * 1.13
        py = y + sy * 0.26
        s.append(cyl((0, py, 0.05), (0, py, 0.62), 0.03, post, 8))
        s.append(box(-0.10, 0.10, py - 0.10, py + 0.10, 0.05, 0.09, post))
        s.append(rod((0, py, 0.60), (0, y + sy * 0.20, 0.60), 0.018, post))
        s += tube_ring((0, y, 0.60), (1, 0, 0), (0, 1, 0), 0.20, 0.022, (126, 236, 240, 255), 28, 6)
    return s


def build_gravball(out):
    solids = gravball_model()
    size, origin, off, ds = _fit([solids])
    _render_set(solids, "GravballCourt", size, origin, out)
    print("  GravballCourt_{north,east,south,west}.png  (3D, %dx%d)" % size)
    return ds, off
