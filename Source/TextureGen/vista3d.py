"""The vista panels, modelled in 3D from the owner's design: the view behind
the glass of a bolted steel frame that stands out from the wall on mounting
tabs, its power cable running into the wall (fitness.render, RW_UP).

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


# The owner's frame design (reference/vista_parts/front.png, cut by
# vista_extract.py): its ends - bolted corners, mounting tabs, the two lights -
# are kept whole and only the plain middle is stretched to the panel's width.
FRAME_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference", "vista_parts", "front.png")
LEFT_END, RIGHT_END = 170, 480          # px of the design: the stretch runs between these
SCREEN = (70, 94, 70, 94)               # glass inset: left, top, right, bottom margins, px
SCREEN_R = 14
BODY = (36, 410)                        # the frame's body, top to bottom, px (tabs stand beyond it)
TABS = (145, 525)                       # the mounting tabs' centres across the design, px
STEEL = (138, 142, 150, 255)
STEEL_DK = (92, 96, 106, 255)
CABLE = (52, 54, 60, 255)


def frame_texture(width_over_height):
    """The design stretched to a panel of this shape, its glass cut out.
    Returns the picture and where the glass is in it (x0, y0, x1, y1)."""
    from PIL import ImageDraw
    src = Image.open(FRAME_PATH).convert("RGBA")
    h = src.height
    w = max(int(round(h * width_over_height)), LEFT_END + (src.width - RIGHT_END) + 8)
    out = Image.new("RGBA", (w, h))
    out.paste(src.crop((0, 0, LEFT_END, h)), (0, 0))
    right = src.crop((RIGHT_END, 0, src.width, h))
    out.paste(right, (w - right.width, 0))
    mid = src.crop((LEFT_END, 0, RIGHT_END, h)).resize((w - LEFT_END - right.width, h), Image.LANCZOS)
    out.paste(mid, (LEFT_END, 0))
    l, t, r, b = SCREEN
    glass = (l, t, w - r, h - b)
    mask = Image.new("L", (w, h), 255)
    ImageDraw.Draw(mask).rounded_rectangle(glass, radius=SCREEN_R, fill=0)
    out.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(out.getchannel("A")),
                                                             __import__("numpy").asarray(mask))))
    return out, glass, w


def model(tiles, picture):
    W = tiles / 2.0 - 0.02
    tex, glass, tw = frame_texture(2 * W / H)
    th = tex.height
    k = 2 * W / float(tw)                    # model tiles per design px, across

    def X(px):
        return -W + px * k

    def Z(py):
        return H - py * (H / float(th))
    e = 0.002
    yf = -DEPTH
    s = []
    # The body behind the frame, standing out from the wall.
    s.append(box(-W + 0.01, W - 0.01, yf, 0.0, Z(BODY[1]), Z(BODY[0]), STEEL))
    # The mounting tabs, top and bottom, fixed to the wall.
    for px in TABS:
        x = X(px if px < LEFT_END else tw - (669 - px))      # the right tab moves with the right end
        for z0, z1 in ((Z(BODY[0]) - 0.01, Z(4)), (Z(th - 4), Z(BODY[1]) + 0.01)):
            s.append(box(x - 0.035, x + 0.035, -0.025, 0.0, z0, z1, STEEL_DK))
    # The view, behind the glass, and the frame in front of it.
    gx0, gy0, gx1, gy1 = glass
    s.append(tex_quad((X(gx0 - 6), yf - e, Z(gy0 - 6)), (X(gx1 + 6), yf - e, Z(gy0 - 6)),
                      (X(gx1 + 6), yf - e, Z(gy1 + 6)), (X(gx0 - 6), yf - e, Z(gy1 + 6)), picture, "pic"))
    s.append(tex_quad((-W, yf - 2 * e, H), (W, yf - 2 * e, H), (W, yf - 2 * e, 0.0), (-W, yf - 2 * e, 0.0), tex, "frame"))
    # The power cable, out of the wall and into the top of the panel.
    cx = X(tw - 669 + 590) if tiles > 1 else X(tw * 0.8)
    top = Z(BODY[0])
    s.append(fitness.rod((cx, 0.0, top + 0.16), (cx, -0.035, top + 0.16), 0.012, CABLE))
    s.append(fitness.rod((cx, -0.035, top + 0.16), (cx, -0.035, top), 0.012, CABLE))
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
