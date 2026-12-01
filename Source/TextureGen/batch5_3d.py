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
