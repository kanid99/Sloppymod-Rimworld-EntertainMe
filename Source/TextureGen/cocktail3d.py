"""The cocktail arcade tables, modelled in 3D and drawn from RimWorld's camera.

The flat top-down drawing of each table (generate_textures.cocktail_cabinet)
- the screen with its attract mode, the two control clusters, the coin slot -
is laid on the tabletop of a simple 3D cabinet, and every facing is a render
of that one model, so the table's height and its sides agree from all four
sides. The screen frames are laid on the same tabletop the same way.

Model coordinates are tiles, facing south: x across, y north, z up; the 1x1
footprint is -0.5..0.5 each way. The two seats are at the north and south
ends, where the control clusters are.
"""

import os

from PIL import Image

import fitness
from fitness import box, tex_quad, FACINGS

UP = fitness.RW_UP
_CANVAS = {}


def _canvas(solids):
    """From fitness.fit_canvas; prints the drawSize and drawOffset the defs carry."""
    if "fit" not in _CANVAS:
        size, origin, off, ds = fitness.fit_canvas([solids])
        print("  cocktail: canvas %dx%d, drawSize %.4g, drawOffset %.4f" % (size[0], size[1], ds, off))
        _CANVAS["fit"] = (size, origin)
    return _CANVAS["fit"]

TOP_Z = 0.74                      # the glass, at table height
SLAB = 0.44                       # half-width of the tabletop
BODY = 0.34                       # half-width of the cabinet under it
BODY_COLOUR = (52, 48, 58, 255)


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def model(top_image, trim):
    side = fitness._t_darker(BODY_COLOUR, 0.8)
    s = []
    for x in (-0.28, 0.28):                                   # short legs
        for y in (-0.28, 0.28):
            s.append(box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.0, 0.12, fitness._t_darker(BODY_COLOUR, 0.6)))
    s.append(box(-BODY, BODY, -BODY, BODY, 0.10, TOP_Z - 0.06, side))    # the cabinet
    # trim stripe round it
    s.append(box(-BODY - 0.004, BODY + 0.004, -BODY - 0.004, BODY + 0.004, 0.15, 0.19, trim))
    # A coin door at each seat's end, and side art on the long sides.
    door = fitness._t_darker(side, 0.6)
    for sy in (-1, 1):
        y0, y1 = (BODY, BODY + 0.012) if sy > 0 else (-BODY - 0.012, -BODY)
        s.append(box(-0.08, 0.08, y0, y1, 0.30, 0.56, door))
        y0, y1 = (BODY + 0.012, BODY + 0.018) if sy > 0 else (-BODY - 0.018, -BODY - 0.012)
        for cx in (-0.035, 0.035):
            s.append(box(cx - 0.018, cx + 0.018, y0, y1, 0.46, 0.51, (226, 182, 78, 255)))
    for sx in (-1, 1):                                        # a dark marquee with a lit stripe
        x0, x1 = (BODY, BODY + 0.01) if sx > 0 else (-BODY - 0.01, -BODY)
        s.append(box(x0, x1, -0.20, 0.20, 0.34, 0.58, (20, 20, 26, 255)))
        x0, x1 = (BODY + 0.01, BODY + 0.014) if sx > 0 else (-BODY - 0.014, -BODY - 0.01)
        s.append(box(x0, x1, -0.17, 0.17, 0.43, 0.49, fitness._t_lighter(trim, 0.35)))
    # The tabletop slab, and the flat drawing laid on it.
    s.append(box(-SLAB, SLAB, -SLAB, SLAB, TOP_Z - 0.06, TOP_Z, BODY_COLOUR))
    z = TOP_Z + 0.003
    s.append(tex_quad((-0.5, 0.5, z), (0.5, 0.5, z), (0.5, -0.5, z), (-0.5, -0.5, z), top_image, "top"))
    return s


def build(name, flat_canvas, trim, out):
    solids = model(_image(flat_canvas), trim)
    SIZE, ORIGIN = _canvas(solids)
    for facing in FACINGS:
        fitness.render(solids, facing, SIZE, ORIGIN, up=UP).save(os.path.join(out, "%s_%s.png" % (name, facing)))
    print("  %s_{north,east,south,west}.png  (3D, %dx%d)" % (name, SIZE[0], SIZE[1]))
    return solids


def build_strip(solids, stem, frame_canvases, out):
    """Screen frames laid on the tabletop, one strip per facing."""
    SIZE, ORIGIN = _canvas(solids)
    for i, frame in enumerate(frame_canvases):
        overlay = {"top": _image(frame)}
        for facing in FACINGS:
            img = fitness.render(solids, facing, SIZE, ORIGIN, overlay=overlay, up=UP)
            img.save(os.path.join(out, "%s%s_%d.png" % (stem, facing.capitalize(), i)))
    print("  %s{North,East,South,West}_0..%d.png  (3D, %dx%d)" % (stem, len(frame_canvases) - 1, SIZE[0], SIZE[1]))
