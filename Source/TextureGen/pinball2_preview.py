"""Preview of the rebuilt pinball tables: renders every table's facings into
preview_out/pinball/ with a comparison sheet, and one table's play frames.
Touches nothing the game loads."""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_textures as g  # noqa: E402
import pinball2_3d as p2  # noqa: E402
import pinball3d  # noqa: E402

OUT = os.path.join(HERE, "preview_out", "pinball")
TEX = os.path.join(HERE, "..", "..", "Textures", "EntertainingIdeas", "Buildings")


def our_glass(colours):
    """Our own tables' backglass art, from their face-on drawing."""
    south = g.pinball_south(*colours)
    return pinball3d._crops(pinball3d._image(south))["glass"]


def sheet_glass(n):
    return p2.part("sheet_%02d" % n).crop((34, 72, 331, 252))


OURS = [
    ("PinballClassic", ((178, 52, 48, 255), (126, 36, 34, 255), (28, 62, 96, 255), (232, 198, 78, 255), (214, 76, 62, 255), (46, 40, 72, 255), g.motif_classic)),
    ("PinballBoomalope", ((96, 142, 72, 255), (66, 100, 52, 255), (34, 58, 38, 255), (248, 176, 54, 255), (226, 106, 44, 255), (40, 56, 34, 255), g.motif_boomalope)),
    ("PinballMechRampage", ((96, 102, 114, 255), (64, 70, 80, 255), (30, 32, 40, 255), (214, 74, 62, 255), (236, 154, 60, 255), (34, 38, 48, 255), g.motif_mech)),
    ("PinballArchotech", ((74, 58, 112, 255), (48, 38, 78, 255), (22, 20, 38, 255), (126, 232, 226, 255), (186, 138, 246, 255), (30, 24, 56, 255), g.motif_archotech)),
]


def specs():
    out = []
    for name, c in OURS:
        out.append((name, dict(cab=c[0], field=c[2], accent=c[3], accent2=c[4], glass=our_glass(c))))
    out += [
        ("PinballSpaceExplorer", dict(cab=(112, 114, 100, 255), field=(84, 104, 128, 255), accent=(224, 160, 64, 255),
                                      accent2=(200, 96, 56, 255), glass=p2.part("elements_23"))),
        ("PinballReconAdventure", dict(cab=(176, 84, 54, 255), field=(190, 146, 98, 255), accent=(232, 186, 84, 255),
                                       accent2=(120, 50, 36, 255), glass=sheet_glass(1))),
        ("PinballRetroArcade", dict(cab=(84, 108, 140, 255), field=(28, 32, 60, 255), accent=(222, 190, 90, 255),
                                    accent2=(206, 70, 74, 255), glass=sheet_glass(2))),
    ]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    so = None
    made = {}
    for name, spec in specs():
        solids, so = p2.build(name, spec, OUT, so)
        made[name] = (spec, solids)
        print(name, flush=True)
    print("canvas", so[0], "drawSize %.4g drawOffset %.4f" % (so[3], so[2]))
    spec, solids = made["PinballSpaceExplorer"]
    p2.build_frames("PinballSpaceExplorer", spec, solids, so, OUT, "PinballSpaceExplorerPlay")
    frames = [Image.open(os.path.join(OUT, "PinballSpaceExplorer_south.png")).convert("RGBA") for _ in range(8)]
    for i, fr in enumerate(frames):
        fr.alpha_composite(Image.open(os.path.join(OUT, "PinballSpaceExplorerPlaySouth_%d.png" % i)))
    frames[0].save(os.path.join(OUT, "play_south.gif"), save_all=True, append_images=frames[1:], duration=160, loop=0, disposal=2)
    sheet(so)


def sheet(so):
    S = 128
    ds, off = so[3], so[2]
    floor = (78, 58, 42, 255)
    names = [n for n, _ in specs()]
    cw, ch = 300, 440
    s = Image.new("RGBA", (5 * cw + 20, (len(names) + 1) * (ch + 22) + 10), (30, 30, 34, 255))
    d = ImageDraw.Draw(s)

    def cell(path, fw, fh, dsz, offz):
        c = Image.new("RGBA", (cw - 10, ch), floor)
        cd = ImageDraw.Draw(c)
        cx, cy = (cw - 10) // 2, int(ch * 0.62)
        cd.rectangle([cx - fw * S / 2, cy - fh * S / 2, cx + fw * S / 2, cy + fh * S / 2], outline=(255, 255, 255, 150), width=2)
        im = Image.open(path).convert("RGBA")
        k = dsz * S / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        c.alpha_composite(im, (cx - im.width // 2, int(cy - offz * S - im.height / 2)))
        return c
    y = 6
    d.text((10, y), "NOW: PinballClassic (south, east, north, west)", fill=(255, 220, 120, 255))
    for j, f in enumerate(("south", "east", "north", "west")):
        fw, fh = (1, 2) if f in ("south", "north") else (2, 1)
        s.paste(cell(os.path.join(TEX, "PinballClassic_%s.png" % f), fw, fh, 3.0, 0.1753), (10 + j * cw, y + 16))
    for r, n in enumerate(names):
        y = 6 + (r + 1) * (ch + 22)
        d.text((10, y), "NEW: %s (south, east, north, west)" % n, fill=(255, 220, 120, 255))
        for j, f in enumerate(("south", "east", "north", "west")):
            fw, fh = (1, 2) if f in ("south", "north") else (2, 1)
            s.paste(cell(os.path.join(OUT, "%s_%s.png" % (n, f)), fw, fh, ds, off), (10 + j * cw, y + 16))
    s.save(os.path.join(OUT, "sheet.png"))


if __name__ == "__main__":
    main()


# The game's textures: each new-style table's four facings and its play
# frames per facing, written under these names (generate_textures "pinballnew").
STEMS = {"PinballClassic": "PinballClassicNew", "PinballBoomalope": "PinballBoomalopeNew",
         "PinballMechRampage": "PinballMechRampageNew", "PinballArchotech": "PinballArchotechNew",
         "PinballSpaceExplorer": "PinballSpaceExplorer", "PinballReconAdventure": "PinballReconAdventure",
         "PinballRetroArcade": "PinballRetroArcade"}


def build_textures(out=TEX):
    so = None
    for name, spec in specs():
        stem = STEMS[name]
        solids, so = p2.build(stem, spec, out, so)
        p2.build_frames(stem, spec, solids, so, out, stem + "Play")
        print("  %s + %sPlay frames" % (stem, stem), flush=True)
    print("  canvas %s, drawSize %.4g, drawOffset %.4f" % (so[0], so[3], so[2]))
    return so
