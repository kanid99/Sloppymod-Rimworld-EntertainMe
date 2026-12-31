"""The pinball tables rebuilt from the owner's design sheets
(reference/pinball_sheet.png, reference/pinball_elements.png, cut into
reference/pinball_parts/ by pinball_extract.py) as a 3D model, rendered in
RimWorld's projection like the rest of the mod's furniture (fitness.render).

The cabinet follows the design: a tall backbox with a speaker panel under
the backglass, a sloping playfield under glass, a front panel with the coin
door, angled legs on levelling feet, and side art that steps down along the
cabinet. The pictures on it - backglass, coin door, speaker panel, the
backbox's back - are cut from the sheets; the playfield is laid out top-down
from the sheet's pieces (bumpers, inserts, flippers, ball).

The play animation is the playfield itself, redrawn per frame with the ball,
the flippers and the bumpers lit, laid on the same face; the backglass
flashes on the backglass face.

Model coordinates are tiles, facing south: x across, y along the cabinet (the
player at the south end), z up. The 1x2 footprint is x -0.5..0.5, y -1..1.
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance

import fitness
from fitness import box, cyl, hexa, rod, tex_quad, FACINGS, RW_UP

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "reference", "pinball_parts")

W = 0.43                          # half the body's width
FRONT_Y, BACK_Y = -0.94, 0.64
LEG_Z = 0.40                      # underside of the body
FRONT_Z, BACK_Z = 0.80, 0.90      # its top, sloping up to the back
BOX_W = 0.46
BOX_Y0, BOX_Y1 = 0.60, 0.94       # the backbox
BOX_Z0, BOX_Z1 = 0.88, 1.80
SPEAKER_Z = 1.08                  # top of the speaker panel, under the backglass
STEEL = (150, 156, 166, 255)
STEEL_DK = (96, 102, 112, 255)
RAIL = (176, 182, 192, 255)


def part(name):
    return Image.open(os.path.join(PARTS, name + ".png")).convert("RGBA")


def _crop(name, box):
    return part(name).crop(box)


# Pieces cut from the empty-cabinet front view (elements_00, 365 x 952 px).
def speaker_panel():
    return _crop("elements_00", (40, 258, 325, 322))


def coin_door():
    return _crop("elements_00", (95, 662, 270, 785))


def lock():
    return _crop("elements_00", (290, 662, 330, 702))


def start_button():
    return _crop("elements_00", (42, 674, 72, 704))


def back_panel():
    return _crop("elements_14", (8, 8, 357, 330))


def tint(im, colour):
    """Recolour a piece cut from the olive cabinet to another cabinet colour,
    keeping its light and shade: each pixel's brightness times the colour."""
    import numpy as np
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]) / 112.0     # the olive's mid-tone is about 112
    out = a.copy()
    for k in range(3):
        out[..., k] = np.clip(lum * colour[k], 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _top_z(y):
    return FRONT_Z + (BACK_Z - FRONT_Z) * (y - FRONT_Y) / (BACK_Y - FRONT_Y)


def darker(c, f):
    return (int(c[0] * f), int(c[1] * f), int(c[2] * f), 255)


def lighter(c, a):
    return tuple(int(c[k] + (255 - c[k]) * a) for k in range(3)) + (255,)


# --------------------------------------------------------------------------- textures
def side_art(cab, accent, accent2, w=640, h=150):
    """The cabinet's side: two stripes running along it that step down in the
    middle, as on the design's side view."""
    im = Image.new("RGBA", (w, h), cab)
    d = ImageDraw.Draw(im)
    for k, (col, y0) in enumerate(((accent, 34), (accent2, 58))):
        t = 12
        a, b = int(w * 0.38), int(w * 0.52)
        drop = 40
        pts = [(0, y0), (a, y0), (b, y0 + drop), (w, y0 + drop),
               (w, y0 + drop + t), (b - 6, y0 + drop + t), (a - 6, y0 + t), (0, y0 + t)]
        d.polygon(pts, fill=col)
    return im


def front_panel(cab, w=330, h=150):
    """The front below the playfield: the coin door in the middle, the start
    button and the lock either side, on the cabinet's colour."""
    im = Image.new("RGBA", (w, h), cab)
    door = coin_door()
    k = (h * 0.82) / door.height
    door = door.resize((int(door.width * k), int(door.height * k)), Image.LANCZOS)
    im.alpha_composite(door, ((w - door.width) // 2, (h - door.height) // 2))
    btn = start_button().resize((26, 26), Image.LANCZOS)
    im.alpha_composite(btn, (22, 28))
    lk = lock().resize((34, 34), Image.LANCZOS)
    im.alpha_composite(lk, (w - 52, 20))
    return im


def backglass_face(art, cab=None):
    """The backbox's front: the backglass art over the speaker panel."""
    w, h = 400, 400
    im = Image.new("RGBA", (w, h), (30, 30, 36, 255))
    sp = speaker_panel()
    if cab is not None:
        sp = tint(sp, cab)
    sp = sp.resize((w, int(w * 64 / 285)), Image.LANCZOS)
    gh = h - sp.height
    a = art.resize((w - 24, gh - 24), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w - 5, gh - 5], fill=(24, 24, 28, 255))
    im.alpha_composite(a, (12, 12))
    im.alpha_composite(sp, (0, gh))
    return im, gh / float(h)


# Playfield layout, in the playfield picture's own pixels (256 x 512, the
# player at the bottom). Shared by every table, so one ball path fits all.
PF_W, PF_H = 256, 512
BUMPERS = [(92, 150), (164, 150), (128, 205)]
FLIPPERS = [(74, 424, "elements_02"), (182, 424, "elements_03")]   # where each flipper's pivot sits
# The pivot - the dark dot on the round end - as a share of each sprite's
# width and height (measured on reference/pinball_parts/elements_02/03).
FLIPPER_PIVOT = {"elements_02": (0.204, 0.163), "elements_03": (0.790, 0.163)}
FLIPPER_SWING = 50                                                   # degrees, up toward the ball
PLUNGER_X = 232


def _sprite(name, width):
    im = part(name)
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 90 else 0).getbbox())
    return im.resize((width, max(1, int(im.height * width / im.width))), Image.LANCZOS)


def playfield(field, accent, accent2, ball=None, flip=(False, False), lit=()):
    """The playfield, looked straight down on. ball: (x, y) or None; flip:
    (left up, right up); lit: indices of bumpers lit."""
    im = Image.new("RGBA", (PF_W, PF_H), field)
    d = ImageDraw.Draw(im)
    # a soft lighter middle
    for k in range(10):
        f = k / 10.0
        d.ellipse([PF_W * (0.1 + 0.03 * k), PF_H * (0.12 + 0.03 * k), PF_W * (0.85 - 0.03 * k), PF_H * (0.85 - 0.03 * k)],
                  fill=lighter(field, 0.02 + 0.012 * k))
    dark = darker(field, 0.45)
    # the top arch and the outer rails
    d.arc([10, 8, PF_W - 10, 220], 180, 360, fill=(30, 30, 36, 255), width=10)
    d.arc([10, 8, PF_W - 10, 220], 180, 360, fill=RAIL, width=6)
    for x in (10, PF_W - 10):
        d.line([(x, 114), (x, PF_H - 10)], fill=(30, 30, 36, 255), width=10)
        d.line([(x, 114), (x, PF_H - 10)], fill=RAIL, width=6)
    # the plunger lane, up the right
    d.line([(PLUNGER_X - 12, 130), (PLUNGER_X - 12, PF_H - 10)], fill=(30, 30, 36, 255), width=7)
    d.line([(PLUNGER_X - 12, 130), (PLUNGER_X - 12, PF_H - 10)], fill=RAIL, width=4)
    d.rectangle([PLUNGER_X - 6, PF_H - 46, PLUNGER_X + 6, PF_H - 12], fill=STEEL, outline=(30, 30, 36, 255), width=2)
    # inlane guides and slingshots
    for sx in (-1, 1):
        cx = PF_W / 2 + sx * 0
        x_out = 30 if sx < 0 else PLUNGER_X - 30
        d.line([(x_out, 300), (x_out, 400), (PF_W / 2 + sx * 52, 432)], fill=(30, 30, 36, 255), width=7)
        d.line([(x_out, 300), (x_out, 400), (PF_W / 2 + sx * 52, 432)], fill=RAIL, width=4)
        tri = [(x_out + sx * -14, 330), (x_out + sx * -14, 392), (PF_W / 2 + sx * 30, 404)]
        tri = [(PF_W / 2 + sx * (abs(p[0] - PF_W / 2)), p[1]) for p in tri]
        d.polygon(tri, fill=(236, 236, 240, 255), outline=(30, 30, 36, 255))
        d.line([tri[1], tri[2]], fill=accent2, width=4)
    # inserts down the middle: a column of round lamps and arrows either side
    for k in range(5):
        y = 250 + k * 24
        col = (accent, accent2, (90, 160, 230, 255), (236, 196, 76, 255), (120, 210, 120, 255))[k]
        d.ellipse([PF_W / 2 - 8, y - 8, PF_W / 2 + 8, y + 8], fill=col, outline=(30, 30, 36, 255), width=2)
    for k, name in enumerate(("elements_17", "elements_18", "elements_19")):
        s = _sprite(name, 20)
        im.alpha_composite(s, (int(PF_W / 2 - 56 + k * 46), 222))
    star = _sprite("elements_20", 22)
    for x in (54, PF_W - 76):
        im.alpha_composite(star, (int(x), 262))
    # the drain gap
    d.rectangle([PF_W / 2 - 26, PF_H - 10, PF_W / 2 + 26, PF_H], fill=(20, 20, 24, 255))
    # pop bumpers (lit ones glow)
    bumper = _sprite("elements_12", 46)
    for i, (bx, by) in enumerate(BUMPERS):
        if i in lit:
            glow = Image.new("RGBA", (90, 90))
            gd = ImageDraw.Draw(glow)
            for r in range(40, 18, -3):
                gd.ellipse([45 - r, 45 - r, 45 + r, 45 + r], fill=(255, 230, 140, int(12 + (40 - r) * 3)))
            im.alpha_composite(glow, (bx - 45, by - 45))
        b = ImageEnhance.Brightness(bumper).enhance(1.35) if i in lit else bumper
        im.alpha_composite(b, (bx - b.width // 2, by - b.height // 2))
    # Flippers: at rest angled down to the drain; up, swung about their pivot
    # dot toward the ball - the left one anticlockwise, the right one clockwise.
    for (px, py, name), up in zip(FLIPPERS, flip):
        s = _sprite(name, 50)
        fx, fy = FLIPPER_PIVOT[name]
        pvx, pvy = fx * s.width, fy * s.height
        r = int(max(math.hypot(x - pvx, y - pvy) for x in (0, s.width) for y in (0, s.height))) + 2
        pad = Image.new("RGBA", (2 * r, 2 * r))
        pad.alpha_composite(s, (int(round(r - pvx)), int(round(r - pvy))))     # pivot at the centre
        if up:
            pad = pad.rotate(FLIPPER_SWING if name == "elements_02" else -FLIPPER_SWING, resample=Image.BICUBIC)
        im.alpha_composite(pad, (int(px - r), int(py - r)))
    if ball:
        b = _sprite("elements_08", 15)
        im.alpha_composite(b, (int(ball[0] - b.width / 2), int(ball[1] - b.height / 2)))
    # the glass over it: a faint diagonal glint
    glint = Image.new("RGBA", (PF_W, PF_H))
    ImageDraw.Draw(glint).polygon([(40, 0), (110, 0), (PF_W, 330), (PF_W, 420)], fill=(255, 255, 255, 18))
    im.alpha_composite(glint)
    return im


# --------------------------------------------------------------------------- the model
def model(spec, field_pic, glass_pic):
    cab, accent, accent2 = spec["cab"], spec["accent"], spec["accent2"]
    s = []
    e = 0.003
    # Legs: angled a little outward, a bolt plate at the top, a levelling foot.
    for sx in (-1, 1):
        for y in (-0.84, 0.54):
            top = (sx * (W - 0.05), y, LEG_Z + 0.02)
            foot = (sx * (W + 0.01), y, 0.03)
            s.append(rod(top, foot, 0.028, STEEL))
            s.append(box(sx * W - 0.012 if sx > 0 else -W - 0.012, sx * W + 0.012 if sx > 0 else -W + 0.012,
                         y - 0.05, y + 0.05, LEG_Z - 0.12, LEG_Z + 0.02, STEEL_DK))
            s.append(cyl((foot[0], foot[1], 0.0), (foot[0], foot[1], 0.03), 0.045, STEEL_DK, 10))
    # The body, its top sloping up to the back.
    s.append(hexa([(-W, FRONT_Y, LEG_Z), (W, FRONT_Y, LEG_Z), (W, BACK_Y, LEG_Z), (-W, BACK_Y, LEG_Z),
                   (-W, FRONT_Y, FRONT_Z), (W, FRONT_Y, FRONT_Z), (W, BACK_Y, BACK_Z), (-W, BACK_Y, BACK_Z)], cab))
    # Side art on both sides.
    art = side_art(cab, accent, accent2)
    for sx in (-1, 1):
        x = sx * (W + e)
        if sx > 0:
            q = ((x, FRONT_Y, FRONT_Z), (x, BACK_Y, BACK_Z), (x, BACK_Y, LEG_Z), (x, FRONT_Y, LEG_Z))
            s.append(tex_quad(q[0], q[1], q[2], q[3], art, "sideR"))
        else:
            q = ((x, BACK_Y, BACK_Z), (x, FRONT_Y, FRONT_Z), (x, FRONT_Y, LEG_Z), (x, BACK_Y, LEG_Z))
            s.append(tex_quad(q[0], q[1], q[2], q[3], art.transpose(Image.FLIP_LEFT_RIGHT), "sideL"))
    # The front panel with the coin door.
    s.append(tex_quad((-W, FRONT_Y - e, FRONT_Z - 0.04), (W, FRONT_Y - e, FRONT_Z - 0.04),
                      (W, FRONT_Y - e, LEG_Z), (-W, FRONT_Y - e, LEG_Z), front_panel(cab), "front"))
    # The steel trim round the playfield, the lockdown bar, and the playfield under glass.
    t = 0.045
    for sx in (-1, 1):
        x0, x1 = (W - t, W + 0.008) if sx > 0 else (-W - 0.008, -W + t)
        s.append(hexa([(x0, FRONT_Y, FRONT_Z), (x1, FRONT_Y, FRONT_Z), (x1, BOX_Y0, _top_z(BOX_Y0)), (x0, BOX_Y0, _top_z(BOX_Y0)),
                       (x0, FRONT_Y, FRONT_Z + 0.025), (x1, FRONT_Y, FRONT_Z + 0.025), (x1, BOX_Y0, _top_z(BOX_Y0) + 0.025),
                       (x0, BOX_Y0, _top_z(BOX_Y0) + 0.025)], STEEL))
    s.append(box(-W - 0.008, W + 0.008, FRONT_Y - 0.01, FRONT_Y + 0.06, FRONT_Z - 0.04, FRONT_Z + 0.03, RAIL))
    fy0, fy1 = FRONT_Y + 0.06, BOX_Y0
    s.append(tex_quad((-W + t, fy1, _top_z(fy1) + 0.004), (W - t, fy1, _top_z(fy1) + 0.004),
                      (W - t, fy0, _top_z(fy0) + 0.004), (-W + t, fy0, _top_z(fy0) + 0.004), field_pic, "field"))
    # The plunger knob, out of the front on the player's right.
    s.append(rod((0.30, FRONT_Y, 0.62), (0.30, FRONT_Y - 0.06, 0.62), 0.012, RAIL))
    s.append(cyl((0.30, FRONT_Y - 0.06, 0.62), (0.30, FRONT_Y - 0.09, 0.62), 0.03, darker(cab, 0.6), 10))
    # The backbox: the backglass and speaker panel on its front, vents and door on its back.
    s.append(box(-BOX_W, BOX_W, BOX_Y0, BOX_Y1, BOX_Z0, BOX_Z1, cab))
    s.append(box(-BOX_W - 0.01, BOX_W + 0.01, BOX_Y0 - 0.01, BOX_Y1 + 0.01, BOX_Z1 - 0.04, BOX_Z1, lighter(cab, 0.15)))
    face, _ = backglass_face(glass_pic, cab)
    s.append(tex_quad((-BOX_W + 0.02, BOX_Y0 - e, BOX_Z1 - 0.05), (BOX_W - 0.02, BOX_Y0 - e, BOX_Z1 - 0.05),
                      (BOX_W - 0.02, BOX_Y0 - e, BOX_Z0 + 0.02), (-BOX_W + 0.02, BOX_Y0 - e, BOX_Z0 + 0.02), face, "glass"))
    bp = tint(back_panel(), cab)
    s.append(tex_quad((BOX_W - 0.02, BOX_Y1 + e, BOX_Z1 - 0.05), (-BOX_W + 0.02, BOX_Y1 + e, BOX_Z1 - 0.05),
                      (-BOX_W + 0.02, BOX_Y1 + e, BOX_Z0 + 0.02), (BOX_W - 0.02, BOX_Y1 + e, BOX_Z0 + 0.02), bp, "back"))
    return s


def build(name, spec, out, size_origin=None):
    """All four facings of one table. Returns (size, origin) for the frames."""
    field = playfield(spec["field"], spec["accent"], spec["accent2"])
    solids = model(spec, field, spec["glass"])
    if size_origin is None:
        size, origin, off, ds = fitness.fit_canvas([solids])
        size_origin = (size, origin, off, ds)
    size, origin = size_origin[0], size_origin[1]
    for f in FACINGS:
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "%s_%s.png" % (name, f)))
    return solids, size_origin


# The ball's run, in playfield pixels: launched up the plunger lane, round the
# arch, off the bumpers and down to the flippers. Eight frames.
BALL_PATH = [(PLUNGER_X, 380), (PLUNGER_X, 140), (150, 40), (92, 120), (150, 175), (128, 240), (100, 360), (120, 420)]
LIT = [(), (), (), (0,), (1, 2), (2,), (), ()]
FLIP = [(False, False), (False, False), (False, False), (False, False), (False, False), (False, False), (False, False), (True, False)]


def build_frames(name, spec, solids, size_origin, out, stem):
    """The play animation for every facing: the playfield redrawn per frame,
    and the backglass brightening on alternate frames."""
    size, origin = size_origin[0], size_origin[1]
    face, _ = backglass_face(spec["glass"], spec["cab"])
    bright = ImageEnhance.Brightness(face).enhance(1.25)
    for i in range(len(BALL_PATH)):
        pf = playfield(spec["field"], spec["accent"], spec["accent2"], BALL_PATH[i], FLIP[i], LIT[i])
        overlay = {"field": pf, "glass": bright if i % 2 == 0 else face}
        for f in FACINGS:
            img = fitness.render(solids, f, size, origin, overlay=overlay, up=RW_UP)
            img.save(os.path.join(out, "%s%s_%d.png" % (stem, f.capitalize(), i)))
