"""The full-size cocktail tables (1x2), drawn from the owner's reference cabinets.

The references (reference/cocktail_south.png, reference/cocktail_east.png)
are keyed off their green, given a subtle stripe in each game's colour just
inside the wood's edge, have our games put on their screens - turned with
the table as the 3D tables turn theirs - and are scaled so the screen is the
size of the compact tables' screen. The compact tables (1x1, cocktail3d.py)
stay as they are, so saves keep theirs.

Writes the textures - each table's four facings with its attract screen,
and its play and title frames as screen-only overlays per facing - and a
comparison sheet in preview_out/cocktail/. Run by generate_textures.py
("cocktailfull"), or on its own:

    python3 Source/TextureGen/cocktail_ref.py        (from the repo root)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_textures as g  # noqa: E402

REF = os.path.join(HERE, "reference")
OUT = os.path.join(HERE, "preview_out", "cocktail")
TEX = os.path.join(HERE, "..", "..", "Textures", "EntertainingIdeas", "Buildings")
S = 128                                   # px a tile
OUR_SCREEN = 100 / 160.0 * S              # our screen across, on the 3D tables' top: 80 px
GAMES = {                                 # table: (screen drawer, the trim colour the table has now)
    "CocktailArcade": (g.draw_drill_screen, (214, 70, 62)),
    "CocktailClimb": (g.draw_climb_screen, (96, 170, 226)),
    "CocktailInfest": (g.draw_infest_screen, g.INF_GREEN[:3]),
}
TURN = {"south": 0, "east": 90, "north": 180, "west": -90}    # as the 3D tables turn their top
STRIPE_INSET, STRIPE_WIDTH, STRIPE_STRENGTH = 24, 12, 0.68    # at the references' 1024 px
LINER_WIDTH, LINER_DARKEN = 4, 0.22                           # a very faint dark line just inside it


def key(path):
    """Green off, and the green tinge out of the antialiased edge."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, gr, b = a[..., 0], a[..., 1], a[..., 2]
    green = gr - np.maximum(r, b)
    alpha = np.clip((110 - green) / 80.0, 0, 1)
    gr = np.where(alpha < 1, np.minimum(gr, np.maximum(r, b)), gr)
    return np.dstack([r, gr, b, alpha * 255]).clip(0, 255).astype(np.uint8)


def _erode(mask, n):
    """Shrink a 0/255 mask by about n px, alternating square and cross steps
    so the corners stay rounded."""
    m = Image.fromarray(mask)
    for i in range(n):
        if i % 2:
            m = m.filter(ImageFilter.MinFilter(3))
        else:
            a = np.asarray(m)
            c = a.copy()
            c[1:] = np.minimum(c[1:], a[:-1]); c[:-1] = np.minimum(c[:-1], a[1:])
            c[:, 1:] = np.minimum(c[:, 1:], a[:, :-1]); c[:, :-1] = np.minimum(c[:, :-1], a[:, 1:])
            m = Image.fromarray(c)
    return np.asarray(m)


def wood_top(a):
    """The light wood of the tabletop, its holes (the screen's surround) filled."""
    r, gr, b, al = [a[..., k].astype(int) for k in range(4)]
    wood = (al > 250) & (r > 120) & (r < 215) & (gr > 70) & (gr < 160) & (b > 30) & (b < 115) & (r > gr) & (gr > b)
    m = Image.fromarray((wood * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))      # close the grain's speckle
    outside = m.copy()
    ImageDraw.floodfill(outside, (0, 0), 128)                                    # everything reachable from outside
    filled = np.where(np.asarray(outside) == 128, 0, 255).astype(np.uint8)
    return filled


def add_stripe(a, colour):
    """A thin band in the game's colour just inside the wood's edge."""
    top = wood_top(a)
    inner = _erode(top, STRIPE_INSET)
    inside = _erode(inner, STRIPE_WIDTH)
    band = (inner > 0) & (inside == 0)
    liner = (inside > 0) & (_erode(inside, LINER_WIDTH) == 0)
    out = a.copy().astype(np.float32)
    col = np.array(colour, np.float32)
    out[band, :3] = out[band, :3] * (1 - STRIPE_STRENGTH) + col * STRIPE_STRENGTH
    out[liner, :3] = out[liner, :3] * (1 - LINER_DARKEN)
    return out.clip(0, 255).astype(np.uint8)


def screen_box(a):
    """The CRT's dark glass: the solid dark block in the middle third."""
    h, w = a.shape[:2]
    rgb = a[..., :3].astype(int)
    # the glass is dark grey (about 35); the outline is near black, so leave it out
    dark = (rgb.max(axis=2) < 70) & (rgb.min(axis=2) > 18) & (a[..., 3] > 250)
    y0, y1, x0, x1 = int(h * 0.2), int(h * 0.66), int(w * 0.25), int(w * 0.75)   # above the cabinet base
    sub = dark[y0:y1, x0:x1]
    rows = np.where(sub.sum(axis=1) > 0.5 * sub.sum(axis=1).max())[0]
    cols = np.where(sub.sum(axis=0) > 0.5 * sub.sum(axis=0).max())[0]
    return x0 + cols[0], y0 + rows[0], x0 + cols[-1] + 1, y0 + rows[-1] + 1


def game_picture(drawer, frame=None, total=16):
    c = g.Canvas(160, 160)
    if frame is None:
        drawer(c, None)
    else:
        drawer(c, frame, total)
    im = Image.frombytes("RGBA", (c.w, c.h), bytes(c.pixels()))
    return im.crop(g.SCREEN)


def put_screen(cab, box, pic, facing, glass_only=False):
    """The game picture on the cabinet's screen. glass_only gives the screen
    alone on a clear canvas the cabinet's size: an animation frame."""
    out = Image.new("RGBA", cab.size) if glass_only else cab.copy()
    x0, y0, x1, y1 = box
    pad = int(0.035 * min(x1 - x0, y1 - y0))
    x0, y0, x1, y1 = x0 + pad, y0 + pad, x1 - pad, y1 - pad
    w, h = x1 - x0, y1 - y0
    pic = pic.rotate(TURN[facing], expand=True)
    k = min(w / pic.width, h / pic.height)
    pic = pic.resize((int(pic.width * k), int(pic.height * k)), Image.NEAREST)
    glass = Image.new("RGBA", (w, h), g.SCREEN_BG)
    glass.alpha_composite(pic, ((w - pic.width) // 2, (h - pic.height) // 2))
    vig = Image.new("RGBA", (w, h))
    vd = ImageDraw.Draw(vig)
    rad = int(0.12 * min(w, h))
    for i in range(10):
        vd.rounded_rectangle([i, i, w - 1 - i, h - 1 - i], radius=rad, outline=(0, 0, 0, 60 - i * 6), width=2)
    glass.alpha_composite(vig)
    shine = Image.new("RGBA", (w, h))
    ImageDraw.Draw(shine).ellipse([-w * 0.3, -h * 0.5, w * 0.6, h * 0.35], fill=(255, 255, 255, 14))
    glass.alpha_composite(shine)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
    out.paste(glass, (x0, y0), mask)
    return out


def to_game_size(im, bbox, scale, n):
    """Crop to the cabinet, scale, and centre on an n px square canvas."""
    im = im.crop(bbox)
    small = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", (n, n))
    canvas.alpha_composite(small, ((n - small.width) // 2, (n - small.height) // 2))
    return canvas


TITLES = {"CocktailArcade": g.draw_drill_title, "CocktailClimb": g.draw_climb_title, "CocktailInfest": g.draw_infest_title}


def build(out=None):
    """Write every full-size table's textures. Returns the def numbers:
    drawSize, damage rects per facing (tiles) and uiIconScale."""
    out = out or os.path.join(HERE, "..", "..", "Textures", "EntertainingIdeas", "Buildings")
    os.makedirs(OUT, exist_ok=True)
    base = {"south": key(os.path.join(REF, "cocktail_south.png")), "east": key(os.path.join(REF, "cocktail_east.png"))}
    boxes = {f: screen_box(a) for f, a in base.items()}
    # The screen across the table (south's width, east's height) the size of the compact tables'.
    scale = {"south": OUR_SCREEN / (boxes["south"][2] - boxes["south"][0]),
             "east": OUR_SCREEN / (boxes["east"][3] - boxes["east"][1])}
    bbox = {f: Image.fromarray(a, "RGBA").getchannel("A").getbbox() for f, a in base.items()}
    ew = base["east"].shape[1]
    bbox["north"], bbox["west"] = bbox["south"], (ew - bbox["east"][2], bbox["east"][1], ew - bbox["east"][0], bbox["east"][3])
    sbox = dict(boxes, north=boxes["south"],
                west=(ew - boxes["east"][2], boxes["east"][1], ew - boxes["east"][0], boxes["east"][3]))
    sc = {f: scale["south" if f in ("south", "north") else "east"] for f in FACINGS}
    # One square canvas for every facing (Graphic_Multi has one drawSize).
    longest = max(max(bbox[f][2] - bbox[f][0], bbox[f][3] - bbox[f][1]) * sc[f] for f in FACINGS)
    n = 32 * -(-(int(longest) + 20) // 32)
    made, numbers = {}, {}
    for name, (drawer, trim) in GAMES.items():
        views = {f: Image.fromarray(add_stripe(base[f], trim), "RGBA") for f in ("south", "east")}
        views["north"] = views["south"]                                  # both ends alike
        views["west"] = views["east"].transpose(Image.FLIP_LEFT_RIGHT)
        stem = name + "Full"
        for f in FACINGS:
            img = to_game_size(put_screen(views[f], sbox[f], game_picture(drawer), f), bbox[f], sc[f], n)
            img.save(os.path.join(out, "%s_%s.png" % (stem, f)))
            made[(name, f)] = img
            for kind, frames, total, draw in (("Screen", 16, 16, drawer), ("Title", 8, 8, TITLES[name])):
                for i in range(frames):
                    glass = put_screen(views[f], sbox[f], game_picture(draw, i, total), f, glass_only=True)
                    to_game_size(glass, bbox[f], sc[f], n).save(
                        os.path.join(out, "%s%s%s_%d.png" % (stem, kind, f.capitalize(), i)))
        frames = []
        for i in range(16):
            im = made[(name, "south")].copy()
            im.alpha_composite(Image.open(os.path.join(out, "%sScreenSouth_%d.png" % (stem, i))))
            frames.append(im)
        frames[0].save(os.path.join(OUT, "%s_play_south.gif" % name), save_all=True, append_images=frames[1:],
                       duration=120, loop=0, disposal=2)
    ds = n / float(S)
    rects = {}
    for f in FACINGS:
        im = made[("CocktailArcade", f)]
        x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()
        rects[f] = tuple(round(v * ds, 2) for v in (x0 / n + 0.01, (n - y1) / n + 0.01, (x1 - x0) / n - 0.02, (y1 - y0) / n - 0.02))
    # RimWorld enlarges the icon by min(drawSize / size) - for a 1x2 placed facing south, ds / 2.
    content = max(made[("CocktailArcade", "south")].getchannel("A").getbbox()[3] -
                  made[("CocktailArcade", "south")].getchannel("A").getbbox()[1], 1) / float(S)
    icon = round(0.95 * ds / (content * (ds / 2.0)), 2)
    numbers.update(drawSize=ds, rects=rects, uiIconScale=icon)
    sheet(made)
    print("  CocktailArcade/Climb/InfestFull + Screen/Title frames per facing  (%dx%d)" % (n, n))
    return numbers


FACINGS = ("south", "east", "north", "west")


def sheet(made):
    """True scale, 128 px a tile: the compact table on its 1x1, the full-size
    one on its 1x2."""
    floor = (78, 58, 42, 255)
    W, H = 4 * 340 + 40, 3 * 370 + 40
    s = Image.new("RGBA", (W, H), (30, 30, 34, 255))
    d = ImageDraw.Draw(s)
    for r, name in enumerate(GAMES):
        y = 10 + r * 370
        d.text((10, y), name + ":  compact (south)  |  full size on a 1x2 (south, east, north)", fill=(255, 220, 120, 255))
        cells = [(Image.open(os.path.join(TEX, name + "_south.png")).convert("RGBA"), "south", "now"),
                 (made[(name, "south")], "south", "new"), (made[(name, "east")], "east", "new"),
                 (made[(name, "north")], "north", "new")]
        for j, (im, f, which) in enumerate(cells):
            c = Image.new("RGBA", (330, 340), floor)
            cd = ImageDraw.Draw(c)
            cx, cy = 165, 170
            w2, h2 = (S, S) if which == "now" else ((S, 2 * S) if f in ("south", "north") else (2 * S, S))
            cd.rectangle([cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2], outline=(255, 255, 255, 150), width=2)
            dy = 0.0434 * S if which == "now" else 0
            c.alpha_composite(im, (cx - im.width // 2, int(cy + dy - im.height / 2)))
            s.paste(c, (10 + j * 340, y + 18))
    s.save(os.path.join(OUT, "sheet.png"))


if __name__ == "__main__":
    print(build())
