"""Before/after sheet for the vista panels on a drawn wall, at their in-game
offsets: python3 Source/TextureGen/vista_sheet.py OLD_DIR '{json offsets}'.
OLD_DIR holds the previous textures (VistaPanel*_{facing}.png and the
VistaPanel3Day_2 frame) - the 0.9.114 3D panels; offsets are what
vista3d.build printed, per size."""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "..", "Textures", "EntertainingIdeas", "Buildings")
OUT = os.path.join(HERE, "preview_out", "vista")
T = 96                                    # px a tile on the sheet
FLOOR, WALL_TOP, WALL_FACE = (92, 70, 50, 255), (46, 40, 36, 255), (120, 84, 60, 255)


def south_wall(w_tiles=5):
    """A floor with a wall along the top: its top, then its 0.36-tile face."""
    c = Image.new("RGBA", (int(w_tiles * T), int(2.4 * T)), FLOOR)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, c.width, int(0.64 * T)], fill=WALL_TOP)
    d.rectangle([0, int(0.64 * T), c.width, int(1.0 * T)], fill=WALL_FACE)
    for x in range(0, c.width, 24):
        d.line([(x, int(0.64 * T)), (x, int(1.0 * T))], fill=(100, 70, 50, 255), width=1)
    d.line([(0, int(1.0 * T)), (c.width, int(1.0 * T))], fill=(20, 18, 16, 255), width=2)
    return c, (c.width / 2.0, 1.5 * T)        # the cell the panel hangs from, under the wall


def west_wall(h_tiles=4):
    c = Image.new("RGBA", (int(2.4 * T), int(h_tiles * T)), FLOOR)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, int(1.0 * T), c.height], fill=WALL_TOP)
    d.line([(int(1.0 * T), 0), (int(1.0 * T), c.height)], fill=(20, 18, 16, 255), width=2)
    return c, (1.5 * T, c.height / 2.0)


def place(scene, img, w, h, cell, off):
    im = img.resize((max(1, int(w * T)), max(1, int(h * T))), Image.LANCZOS)
    cx, cy = cell[0] + off[0] * T, cell[1] - off[1] * T
    scene.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def main(old_dir, new):
    os.makedirs(OUT, exist_ok=True)
    rows = []
    # The current (0.9.114) panels: square 3D renders at these sizes and offsets.
    old = {1: (1.75, {"South": (0, 0.7241), "East": (-0.5, -0.0159)}),
           2: (2.75, {"South": (0.5, 0.7241), "East": (-0.5, 0.4841)}),
           3: (3.75, {"South": (0, 0.7241), "East": (-0.5, -0.0159)})}
    for tiles in (1, 2, 3):
        name = "VistaPanel%d" % tiles
        ds, offs = new[str(tiles)]
        lat = 0.5 if tiles == 2 else 0.0
        cells = []
        for label, which in (("before", "old"), ("new: day", "Day"), ("new: night", "Night"), ("new: power off", None)):
            sc, cell = south_wall()
            if which == "old":
                im = Image.open(os.path.join(old_dir, name + "_south.png")).convert("RGBA")
                place(sc, im, old[tiles][0], old[tiles][0], cell, old[tiles][1]["South"])
            else:
                im = Image.open(os.path.join(TEX, name + "_south.png")).convert("RGBA")
                if which:
                    im.alpha_composite(Image.open(os.path.join(TEX, "%s%s_2.png" % (name, which))).convert("RGBA"))
                place(sc, im, ds, ds, cell, offs["South"])
            cells.append((label, sc))
        for label, which in (("before, west wall", "old"), ("new, west wall", "new")):
            sc, cell = west_wall()
            if which == "old":
                place(sc, Image.open(os.path.join(old_dir, name + "_east.png")).convert("RGBA"), old[tiles][0], old[tiles][0], cell, old[tiles][1]["East"])
            else:
                place(sc, Image.open(os.path.join(TEX, name + "_east.png")).convert("RGBA"), ds, ds, cell, offs["East"])
            cells.append((label, sc))
        rows.append((name, cells))
    W = sum(c.width + 10 for _, c in rows[0][1]) + 10
    H = sum(max(c.height for _, c in r) + 30 for _, r in rows) + 10
    s = Image.new("RGBA", (W, H), (30, 30, 34, 255))
    d = ImageDraw.Draw(s)
    y = 6
    for name, cells in rows:
        x = 10
        d.text((x, y), name, fill=(255, 220, 120, 255))
        for label, c in cells:
            d.text((x, y + 12), label, fill=(210, 210, 210, 255))
            s.paste(c, (x, y + 26))
            x += c.width + 10
        y += max(c.height for _, c in cells) + 30
    s.save(os.path.join(OUT, "sheet.png"))


if __name__ == "__main__":
    main(sys.argv[1], json.loads(sys.argv[2]))
