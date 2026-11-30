"""The pinball tables, modelled in 3D and drawn from RimWorld's camera.

The hand-drawn face-on view (generate_textures.pinball_south) is still drawn,
but now only as a source of pictures: its playfield, its backglass with the
score reels, and its apron are cut out and laid on the faces of a simple 3D
cabinet. Every facing is a render of that one model (fitness.render), so the
cabinet's width, length and height, and the backbox standing at the back,
agree from all four sides, and its slant matches the rest of the furniture.

The play animation is drawn the same way: each face-on frame is cut up the
same way and laid on the same faces, with the rest of the cabinet hiding
whatever it would hide, so the ball and the flashing lamps land exactly on
the playfield and the backglass in every view.

Model coordinates are tiles, facing south: x across (the player's right is
+x), y along the cabinet (the player at the south end, -y; the backbox at
+y), z up. The 1x2 footprint is x -0.5..0.5, y -1..1.
"""

import os

from PIL import Image

import fitness
from fitness import box, tex_quad, FACINGS

# The canvas comes from fitness.fit_canvas (RimWorld's projection: see
# fitness.RW_K); build() prints the drawSize and drawOffset the defs carry.
UP = fitness.RW_UP
_CANVAS = {}


def _canvas(solids):
    if "fit" not in _CANVAS:
        size, origin, off, ds = fitness.fit_canvas([solids])
        print("  pinball: canvas %dx%d, drawSize %.4g, drawOffset %.4f" % (size[0], size[1], ds, off))
        _CANVAS["fit"] = (size, origin)
    return _CANVAS["fit"]


HALF_W = 0.47                     # the cabinet, nearly a tile wide
FRONT_Y, BACK_Y = -0.95, 0.72
LEG_Z = 0.48                      # underside of the cabinet
FRONT_Z, BACK_Z = 0.83, 0.92      # its top, sloping up to the back
BOX_Y0, BOX_Y1 = 0.68, 0.97       # the backbox, standing on the back
BOX_Z0, BOX_Z1 = 0.91, 1.88
STEEL = (158, 164, 174, 255)
STEEL_DK = (100, 106, 118, 255)
CHROME = (212, 214, 222, 255)


def _top_z(y):
    return FRONT_Z + (BACK_Z - FRONT_Z) * (y - FRONT_Y) / (BACK_Y - FRONT_Y)


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def _crops(south):
    """The pictures cut from a face-on drawing: playfield, backglass, apron.
    Boxes are in the face-on canvas's own pixels (see pinball_south)."""
    import generate_textures as g
    lock = g.PB_LOCKBAR + g.PB_S_RISE
    cab_bot = g.PB_CAB_BOT + g.PB_S_RISE
    return {
        "field": south.crop((24, g.PB_BOX_BOT, 136, lock)),
        "glass": south.crop((10, g.PB_BOX_TOP + g.PB_LID, 150, g.PB_BOX_BOT)),
        "apron": south.crop((16, lock + 10, 144, cab_bot)),
    }


def model(colours, pictures):
    cab, cab_dark, field, accent, accent2, glass, motif = colours
    W = HALF_W
    s = []
    # Legs at the corners, and their levelling feet.
    for x in (-0.41, 0.41):
        for y in (-0.87, 0.66):
            s.append(box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.03, LEG_Z + 0.01, STEEL))
            s.append(box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 0.03, STEEL_DK))
    # The cabinet: a box with its top sloping up toward the backbox.
    s.append(fitness.hexa([(-W, FRONT_Y, LEG_Z), (W, FRONT_Y, LEG_Z), (W, BACK_Y, LEG_Z), (-W, BACK_Y, LEG_Z),
                           (-W, FRONT_Y, FRONT_Z), (W, FRONT_Y, FRONT_Z), (W, BACK_Y, BACK_Z), (-W, BACK_Y, BACK_Z)],
                          cab))
    # Side art: two of the table's colours run along each side.
    for sx in (-1, 1):
        x0, x1 = (W, W + 0.006) if sx > 0 else (-W - 0.006, -W)
        s.append(box(x0, x1, -0.72, 0.52, LEG_Z + 0.05, LEG_Z + 0.08, accent))
        s.append(box(x0, x1, -0.50, 0.36, LEG_Z + 0.10, LEG_Z + 0.115, accent2))
        # flipper buttons
        bx0, bx1 = (W, W + 0.02) if sx > 0 else (-W - 0.02, -W)
        s.append(box(bx0, bx1, -0.80, -0.75, FRONT_Z - 0.09, FRONT_Z - 0.04, accent2))
    # The playfield under glass, laid on the sloping top.
    fy0, fy1 = -0.87, BOX_Y0
    s.append(tex_quad((-0.39, fy1, _top_z(fy1) + 0.004), (0.39, fy1, _top_z(fy1) + 0.004),
                      (0.39, fy0, _top_z(fy0) + 0.004), (-0.39, fy0, _top_z(fy0) + 0.004),
                      pictures["field"], "field"))
    # The lockbar across the front of it.
    s.append(box(-W, W, FRONT_Y, -0.87, FRONT_Z, FRONT_Z + 0.03, CHROME))
    # The apron, the front face: coin door, slots and the shooter knob.
    s.append(tex_quad((-W, FRONT_Y - 0.002, FRONT_Z), (W, FRONT_Y - 0.002, FRONT_Z),
                      (W, FRONT_Y - 0.002, LEG_Z), (-W, FRONT_Y - 0.002, LEG_Z),
                      pictures["apron"], "apron"))
    # The shooter rod and knob stand out of the front on the player's right.
    s.append(box(0.32, 0.34, -1.0, FRONT_Y, 0.60, 0.62, CHROME))
    s.append(box(0.30, 0.36, -1.04, -1.0, 0.58, 0.64, accent))
    # The backbox, with the backglass on its front.
    s.append(box(-W - 0.01, W + 0.01, BOX_Y0, BOX_Y1, BOX_Z0, BOX_Z1, cab))
    # A band of the table's colours round the backbox, and a lighter lid.
    for z0, z1, colour in ((BOX_Z0 + 0.30, BOX_Z0 + 0.36, accent), (BOX_Z0 + 0.37, BOX_Z0 + 0.39, accent2)):
        s.append(box(-W - 0.016, W + 0.016, BOX_Y0 + 0.004, BOX_Y1 + 0.006, z0, z1, colour))
    s.append(box(-W - 0.012, W + 0.012, BOX_Y0 - 0.002, BOX_Y1 + 0.002, BOX_Z1 - 0.06, BOX_Z1,
                 fitness._t_lighter(cab, 0.18)))
    s.append(tex_quad((-W + 0.005, BOX_Y0 - 0.002, BOX_Z1 - 0.02), (W - 0.005, BOX_Y0 - 0.002, BOX_Z1 - 0.02),
                      (W - 0.005, BOX_Y0 - 0.002, BOX_Z0 + 0.01), (-W + 0.005, BOX_Y0 - 0.002, BOX_Z0 + 0.01),
                      pictures["glass"], "glass"))
    return s


def build(name, colours, south_canvas, out):
    """All four facings of one table."""
    solids = model(colours, _crops(_image(south_canvas)))
    SIZE, ORIGIN = _canvas(solids)
    for facing in FACINGS:
        fitness.render(solids, facing, SIZE, ORIGIN, up=UP).save(os.path.join(out, "%s_%s.png" % (name, facing)))
    print("  %s_{north,east,south,west}.png  (3D, %dx%d)" % (name, SIZE[0], SIZE[1]))


def build_frames(colours, south_canvas, frame_canvases, stems, out):
    """The play animation for every facing, from face-on frames."""
    solids = model(colours, _crops(_image(south_canvas)))
    SIZE, ORIGIN = _canvas(solids)
    for i, frame in enumerate(frame_canvases):
        pieces = _crops(_image(frame))
        overlay = {"field": pieces["field"], "glass": pieces["glass"]}
        for facing in FACINGS:
            img = fitness.render(solids, facing, SIZE, ORIGIN, overlay=overlay, up=UP)
            img.save(os.path.join(out, "%s_%d.png" % (stems[facing], i)))
    print("  play frames for every facing  (3D, %dx%d)" % SIZE)
