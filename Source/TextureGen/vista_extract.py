"""Cut the owner's chosen vista panel design (reference/vista_option_b.png)
into its front, side and back views (reference/vista_parts/), keyed off the
green. Needs numpy, Pillow and scipy."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "reference")
OUT = os.path.join(REF, "vista_parts")


def key(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip((110 - green) / 80.0, 0, 1)
    g = np.where(alpha < 1, np.minimum(g, np.maximum(r, b)), g)
    return Image.fromarray(np.dstack([r, g, b, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA")


def main():
    os.makedirs(OUT, exist_ok=True)
    im = key(os.path.join(REF, "vista_option_b.png"))
    a = np.asarray(im)[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=6))
    boxes = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h * w > 5000:
            boxes.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    boxes.sort()
    for name, box in zip(("front", "side", "back"), boxes):
        im.crop(box).save(os.path.join(OUT, name + ".png"))
        print(name, box, (box[2] - box[0], box[3] - box[1]))


if __name__ == "__main__":
    main()
