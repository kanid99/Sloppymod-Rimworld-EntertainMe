"""The vista panels, modelled in 3D: the picture set in a bevelled frame that
stands out from the wall, with a small ledge under it (fitness.render, RW_UP).

Facing south the frame is seen from the room, the picture inside it; the
day-cycle frames are laid on that picture. Facing east or west the panel is
on a wall running away from the camera, so it is edge-on: the frame's edge
along the wall. Facing north it is on the far side of the wall and only the
frame's top shows over it - the flat peek drawn by save_wall_piece, kept as
it was.

Model coordinates are tiles: the picture lies in the wall's plane (y = 0),
the frame stands out toward the room (-y), z up. Each panel's offsets are
worked out so the picture sits on the wall's face exactly where the flat
panel's strip did; build() returns them for the defs.
"""

import os

from PIL import Image

import fitness
from fitness import box, tex_quad, FACINGS, RW_UP, S

H = 0.36 / RW_UP[2]              # a face this tall shows 0.36 of a tile, like the wall's
DEPTH = 0.07                     # how far the frame stands out
BAR = 0.06
BEZEL = (104, 110, 124, 255)        # the light grey of the flat panels' rim
LIP = (150, 156, 170, 255)
LEDGE = (70, 74, 86, 255)
# Where the flat panels drew their strip: picture centre, from the cell.
FLAT_SOUTH_Z = 0.74
FLAT_EAST_X = -0.66
WALL_FACE_X = 0.5                # the wall's face beside the cell, east or west


def _image(canvas):
    return Image.frombytes("RGBA", (canvas.w, canvas.h), bytes(canvas.pixels()))


def _scene(canvas):
    """The picture inside the drawn bezel."""
    return _image(canvas).crop((12, 12, canvas.w - 12, 84))


def model(tiles, picture):
    W = tiles / 2.0 - 0.02
    e = 0.001
    s = [tex_quad((-W + BAR, -e, H - BAR), (W - BAR, -e, H - BAR), (W - BAR, -e, BAR), (-W + BAR, -e, BAR),
                  picture, "pic")]
    s.append(box(-W, W, -DEPTH, 0.0, H - BAR, H, LIP))                # top rail, its top catching the light
    s.append(box(-W, W, -DEPTH, 0.0, 0.0, BAR, BEZEL))                # bottom rail
    s.append(box(-W, -W + BAR, -DEPTH, 0.0, 0.0, H, BEZEL))
    s.append(box(W - BAR, W, -DEPTH, 0.0, 0.0, H, BEZEL))
    s.append(box(-W - 0.02, W + 0.02, -DEPTH - 0.02, 0.0, -0.03, 0.0, LEDGE))
    return s


def _screen(origin, size, p, facing):
    """Where a model point lands, in tiles from the canvas centre (x, north)."""
    t = fitness.turn(p, facing)
    px = origin[0] + t[0] * S
    py = origin[1] - (RW_UP[1] * t[1] + RW_UP[2] * t[2]) * S
    return (px - size[0] / 2.0) / S, (size[1] / 2.0 - py) / S


def build(tiles, name, base_canvas, frame_canvases, north_flat, out, lateral):
    """base_canvas: the panel's own (lights-down) picture canvas; frame_canvases:
    {stem: [canvas, ...]} for the day cycle; north_flat: the flat north peek
    (a PIL image at 128 px a tile); lateral: the def's sideways shift for a
    panel wider than its cell, as (south x, east z)."""
    solids = model(tiles, _scene(base_canvas))
    size, origin, _, ds = fitness.fit_canvas([solids])
    for f in ("south", "east", "west"):
        fitness.render(solids, f, size, origin, up=RW_UP).save(os.path.join(out, "%s_%s.png" % (name, f)))
    north = Image.new("RGBA", size)
    north.alpha_composite(north_flat, ((size[0] - north_flat.width) // 2, (size[1] - north_flat.height) // 2))
    north.save(os.path.join(out, "%s_north.png" % name))
    for stem, canvases in frame_canvases.items():
        for i, c in enumerate(canvases):
            img = fitness.render(solids, "south", size, origin, up=RW_UP, overlay={"pic": _scene(c)})
            img.save(os.path.join(out, "%s_%d.png" % (stem, i)))
    # Offsets: the picture's centre where the flat strip's centre was; edge-on,
    # the wall's plane on the wall's face.
    centre = (0.0, 0.0, H / 2.0)
    sx, sz = _screen(origin, size, centre, "south")
    ex, ez = _screen(origin, size, centre, "east")
    wx, wz = _screen(origin, size, centre, "west")
    lat_s, lat_e = lateral
    offsets = {
        "South": (lat_s - sx, FLAT_SOUTH_Z - sz),
        "North": (-lat_s, -0.46),
        "East": (-WALL_FACE_X - ex, lat_e - ez),
        "West": (WALL_FACE_X - wx, -lat_e - wz),
    }
    print("  %s_{north,east,south,west} + day frames  (3D, %dx%d)" % (name, size[0], size[1]))
    return ds, offsets
