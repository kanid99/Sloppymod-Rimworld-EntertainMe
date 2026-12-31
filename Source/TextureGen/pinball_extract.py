"""Cut the owner's pinball sheets (reference/pinball_sheet.png,
reference/pinball_elements.png) into separate keyed pieces in
reference/pinball_parts/, and a numbered contact sheet to name them by.
Needs numpy, Pillow and scipy."""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "reference")
PARTS = os.path.join(REF, "pinball_parts")


def key(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip((110 - green) / 80.0, 0, 1)
    g = np.where(alpha < 1, np.minimum(g, np.maximum(r, b)), g)
    return Image.fromarray(np.dstack([r, g, b, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA")


def pieces(im, min_area=400):
    a = np.asarray(im)[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=4))
    out = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h * w >= min_area:
            out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return sorted(out, key=lambda b: (b[1] // 120, b[0]))


def main():
    os.makedirs(PARTS, exist_ok=True)
    tiles = []
    for sheet in ("pinball_sheet", "pinball_elements"):
        im = key(os.path.join(REF, sheet + ".png"))
        for k, box in enumerate(pieces(im)):
            p = im.crop(box)
            name = "%s_%02d.png" % (sheet.split("_")[1], k)
            p.save(os.path.join(PARTS, name))
            tiles.append((name, p, box))
    cols, cell = 8, 170
    rows = -(-len(tiles) // cols)
    c = Image.new("RGBA", (cols * cell, rows * (cell + 16)), (40, 40, 46, 255))
    d = ImageDraw.Draw(c)
    for i, (name, p, box) in enumerate(tiles):
        x, y = (i % cols) * cell, (i // cols) * (cell + 16)
        t = p.copy(); t.thumbnail((cell - 10, cell - 10))
        c.alpha_composite(t, (x + 5, y + 16))
        d.text((x + 4, y + 2), name[:-4], fill=(255, 220, 120, 255))
    c.save(os.path.join(PARTS, "_contact.png"))
    print(len(tiles), "pieces")


if __name__ == "__main__":
    main()
