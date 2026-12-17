"""Brewed to Perfection: a sleepy owl barista's first crooked-heart latte.

Programmatic storybook illustration drawn with Pillow at 3x supersampling,
then downscaled to a clean 1024x1024 PNG at /output/entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersampling factor
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (255, 233, 201))
d = ImageDraw.Draw(img, "RGBA")

INK = (74, 44, 32, 255)    # warm storybook outline


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def smooth(pts, closed=True, samples=10):
    """Catmull-Rom spline through pts -> dense polyline."""
    if len(pts) < 3:
        return pts
    ext = ([pts[-1]] + list(pts) + [pts[0], pts[1]]) if closed else \
        ([pts[0]] + list(pts) + [pts[-1], pts[-1]])
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(pts[-1])
    return out


def shape(pts, fill, outline=INK, width=6, closed=True):
    sp = smooth(pts, closed)
    d.polygon([P(x, y) for x, y in sp], fill=fill)
    if outline and width:
        d.line([P(x, y) for x, y in sp], fill=outline,
               width=int(width * S), joint="curve")


def ellipse(cx, cy, rx, ry, fill, outline=INK, width=6, rot=0):
    if rot:
        pts = []
        for a in range(0, 360, 6):
            t = math.radians(a)
            x, y = rx * math.cos(t), ry * math.sin(t)
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            pts.append((cx + x * c - y * s, cy + x * s + y * c))
        d.polygon([P(x, y) for x, y in pts], fill=fill)
        if outline and width:
            d.line([P(x, y) for x, y in pts + [pts[0]]], fill=outline,
                   width=int(width * S), joint="curve")
    else:
        d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
                  outline=outline, width=int(width * S) if width else 1)


def stroke(pts, fill, width, closed=False):
    sp = smooth(pts, closed, samples=14)
    d.line([P(x, y) for x, y in sp], fill=fill, width=int(width * S),
           joint="curve")
    for x, y in (sp[0], sp[-1]):          # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def soft_shadow(cx, cy, rx, ry, alpha=70):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
               fill=(90, 45, 25, alpha))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              layer.filter(ImageFilter.GaussianBlur(14 * S))).convert("RGB"),
              (0, 0))
    globals()["d"] = ImageDraw.Draw(img, "RGBA")


def vgrad(top, bottom):
    for y in range(H * S):
        t = y / (H * S)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W * S, y)], fill=c + (255,))


def glow(cx, cy, r, color, alpha):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    blurred = layer.filter(ImageFilter.GaussianBlur(60 * S))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, blurred).convert("RGB"), (0, 0))
    globals()["d"] = ImageDraw.Draw(img, "RGBA")


# ---------------------------------------------------------------- background
def background():
    vgrad((255, 238, 205), (250, 199, 141))
    glow(300, 250, 330, (255, 214, 130), 120)

    # arched morning window, upper left
    shape([(70, 540), (70, 250), (120, 130), (235, 70), (350, 130),
           (400, 250), (400, 540)], (255, 248, 220, 255), width=9)
    shape([(92, 522), (92, 258), (136, 152), (235, 96), (334, 152),
           (378, 258), (378, 522)], (183, 226, 235, 255), outline=None)
    ellipse(300, 205, 52, 52, (255, 205, 92, 255), outline=None)   # sun
    ellipse(300, 205, 72, 72, (255, 220, 140, 90), outline=None)
    shape([(92, 522), (92, 430), (180, 385), (270, 435), (378, 395),
           (378, 522)], (150, 198, 150, 255), outline=None)        # hills
    stroke([(235, 96), (235, 522)], (255, 248, 220, 255), 14)      # mullions
    stroke([(92, 330), (378, 330)], (255, 248, 220, 255), 14)
    # (no curtains: they read as ears behind the owl)

    # shelf with jars, upper right (kept quiet)
    d.rounded_rectangle(box(640, 238, 975, 262), radius=10 * S,
                        fill=(160, 102, 66, 255), outline=INK, width=5 * S)
    for jx, jc, jh in ((690, (245, 222, 179, 255), 78),
                       (775, (196, 222, 210, 255), 96),
                       (862, (248, 203, 173, 255), 70),
                       (935, (222, 205, 235, 255), 88)):
        d.rounded_rectangle(box(jx - 30, 238 - jh, jx + 30, 240),
                            radius=12 * S, fill=jc, outline=INK, width=5 * S)
        d.rounded_rectangle(box(jx - 34, 238 - jh - 16, jx + 34, 238 - jh + 6),
                            radius=8 * S, fill=(160, 102, 66, 255),
                            outline=INK, width=5 * S)
        ellipse(jx, 238 - jh / 2, 13, 16, (255, 255, 255, 110), outline=None)

    glow(560, 190, 130, (255, 214, 130), 40)

    # bunting across the top
    cols = [(233, 128, 106, 255), (250, 196, 110, 255), (120, 190, 175, 255),
            (245, 170, 190, 255), (160, 200, 235, 255)]
    pts = [(x, 26 + 46 * math.sin(math.pi * x / W)) for x in range(0, W + 1, 64)]
    stroke(pts, (150, 100, 70, 255), 4)
    for i in range(9):
        x = 70 + i * 112
        y = 26 + 46 * math.sin(math.pi * x / W)
        shape([(x - 34, y), (x + 34, y + 4), (x, y + 66)],
              cols[i % len(cols)], width=5)

    # counter
    d.rectangle(box(0, 792, W, H), fill=(172, 112, 72, 255))
    d.rectangle(box(0, 762, W, 800), fill=(205, 145, 94, 255),
                outline=INK, width=6 * S)
    for wy in (848, 918, 982):
        stroke([(0, wy), (340, wy - 8), (700, wy + 6), (W, wy - 4)],
               (140, 88, 55, 160), 5)
    for wx in (150, 520, 880):
        ellipse(wx, 885, 34, 10, (140, 88, 55, 120), outline=None)


# ---------------------------------------------------------------------- owl
BROWN = (166, 106, 66, 255)
BROWN_D = (128, 78, 46, 255)
CREAM = (255, 240, 214, 255)
APRON = (64, 150, 145, 255)
APRON_D = (46, 118, 114, 255)


def feather_tuft(cx, cy, ang, length, width, fill):
    a = math.radians(ang)
    tip = (cx + length * math.cos(a), cy + length * math.sin(a))
    px, py = -math.sin(a) * width, math.cos(a) * width
    mid = (cx + length * 0.55 * math.cos(a) + px * 0.4,
           cy + length * 0.55 * math.sin(a) + py * 0.4)
    shape([(cx - px, cy - py), mid, tip,
           (cx + length * 0.5 * math.cos(a) - px * 0.5,
            cy + length * 0.5 * math.sin(a) - py * 0.5),
           (cx + px, cy + py)], fill, width=6)


def owl():
    soft_shadow(385, 800, 240, 34, 80)

    # ruffled ear tufts + stray head feathers (behind body)
    feather_tuft(258, 352, -122, 72, 48, BROWN_D)
    feather_tuft(512, 352, -58, 72, 48, BROWN_D)
    feather_tuft(335, 278, -102, 62, 28, BROWN)
    feather_tuft(425, 270, -70, 68, 28, BROWN_D)
    feather_tuft(382, 264, -86, 54, 24, BROWN)

    # round body, leaning earnestly toward the mug
    ellipse(385, 548, 228, 288, BROWN, width=8, rot=3)
    # speckled wing-side shading
    ellipse(215, 600, 62, 150, BROWN_D, outline=None, rot=12)
    ellipse(560, 590, 52, 135, (150, 94, 56, 255), outline=None, rot=-10)
    for sx, sy in ((205, 500), (190, 575), (215, 650), (575, 520), (585, 600)):
        stroke([(sx - 16, sy), (sx, sy + 14), (sx + 16, sy)],
               (110, 66, 38, 170), 6)

    # cream belly
    ellipse(385, 668, 150, 168, CREAM, width=6)

    # apron: bib, straps, skirt, pocket, stitched heart
    shape([(300, 545), (470, 545), (512, 800), (470, 838), (300, 838),
           (258, 800)], APRON, width=7)
    stroke([(312, 548), (330, 478)], APRON_D, 26)
    stroke([(458, 548), (440, 478)], APRON_D, 26)
    stroke([(262, 640), (508, 640)], APRON_D, 10)
    shape([(262, 640), (214, 612), (210, 664)], APRON_D, width=6)   # waist bow
    shape([(262, 640), (222, 676), (252, 700)], APRON_D, width=6)
    ellipse(262, 640, 15, 15, APRON_D, width=5)
    d.rounded_rectangle(box(330, 700, 442, 792), radius=18 * S,
                        fill=APRON_D, outline=INK, width=6 * S)
    stroke([(330, 728), (442, 728)], (255, 240, 214, 200), 5)
    heart(386, 762, 26, (255, 214, 150, 255), crooked=0.25, squash=1.0)
    ellipse(472, 592, 27, 27, (255, 214, 150, 255), width=5)   # badge
    ellipse(472, 592, 12, 16, (120, 72, 40, 255), outline=None, rot=25)
    stroke([(466, 580), (478, 604)], (255, 240, 214, 255), 4)
    # a milk drip already on the apron: first-day evidence
    ellipse(300, 668, 13, 19, (255, 252, 244, 255), width=4)
    ellipse(322, 706, 8, 11, (255, 252, 244, 255), width=4)

    # face discs
    ellipse(300, 425, 112, 118, CREAM, width=6)
    ellipse(472, 425, 112, 118, CREAM, width=6)
    ellipse(386, 500, 74, 62, CREAM, outline=None)

    # blush
    ellipse(232, 505, 40, 24, (244, 150, 140, 150), outline=None)
    ellipse(542, 505, 40, 24, (244, 150, 140, 150), outline=None)

    # right eye: wide, earnest, locked onto the mug below-right
    ellipse(472, 428, 52, 58, (255, 252, 246, 255), width=6)
    ellipse(490, 448, 34, 38, (232, 150, 52, 255), width=5)
    ellipse(498, 456, 19, 22, (52, 32, 24, 255), outline=None)
    ellipse(490, 444, 8, 10, (255, 255, 255, 255), outline=None)
    stroke([(428, 372), (472, 352), (518, 368)], INK, 11)      # raised brow

    # left eye: half-shut, lid drooping, pupil peeking out underneath
    ellipse(300, 428, 52, 58, (255, 252, 246, 255), width=6)
    ellipse(312, 452, 32, 34, (232, 150, 52, 255), width=5)
    ellipse(318, 462, 17, 19, (52, 32, 24, 255), outline=None)
    shape([(244, 420), (262, 368), (330, 362), (358, 408), (350, 436),
           (300, 450), (256, 438)], (205, 152, 104, 255), width=6)  # heavy lid
    stroke([(268, 402), (302, 390), (338, 400)], (160, 108, 66, 255), 6)
    stroke([(252, 434), (300, 454), (350, 432)], INK, 12)      # lash line
    for lx, ly in ((266, 442), (334, 442)):                     # corner lashes
        stroke([(lx, ly), (lx - 8 if lx < 300 else lx + 8, ly + 14)], INK, 7)
    stroke([(258, 356), (304, 344), (348, 356)], INK, 10)      # droopy brow

    # tiny beak, parted in a yawn of concentration
    shape([(356, 492), (416, 492), (386, 532)], (244, 150, 60, 255), width=6)
    ellipse(386, 516, 17, 12, (146, 64, 52, 255), width=4)
    ellipse(386, 522, 10, 6, (240, 130, 140, 255), outline=None)

    # left wing clutching the apron, nervous
    ellipse(222, 672, 58, 118, BROWN_D, width=7, rot=24)
    for i in range(3):
        stroke([(252 + i * 16, 742 - i * 6), (272 + i * 16, 716 - i * 8)],
               (96, 58, 34, 255), 6)

    # feet peeking onto the counter
    for fx in (300, 468):
        ellipse(fx, 862, 46, 20, (244, 150, 60, 255), width=6)
        for t in (-22, 0, 22):
            stroke([(fx + t, 850), (fx + t, 868)], INK, 5)

    # floating Zzz drifting from the droopy side
    for zx, zy, zs, za in ((128, 300, 30, 255), (92, 232, 42, 220),
                           (52, 148, 56, 185)):
        col = (64, 130, 140, za)
        stroke([(zx, zy), (zx + zs, zy), (zx, zy + zs), (zx + zs, zy + zs)],
               col, 11)


def heart(cx, cy, r, fill, crooked=1.0, squash=0.46):
    """Parametric heart, sheared and lopsided: one fat lobe, one shy lobe,
    tail curling off to the side -- the gag of the picture."""
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        if x < 0:
            x *= 1 + 0.26 * crooked       # fat left lobe
        else:
            x *= 1 - 0.22 * crooked       # shy right lobe
        y = -y
        x += crooked * 0.17 * y           # shear: the whole heart leans
        if y > 6:
            x += crooked * (y - 6) * 0.34  # tail curls sideways
        pts.append((cx + x * r / 16, cy + y * r / 16 * squash))
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    return pts


# ------------------------------------------------------- pitcher, mug, milk
def pitcher_and_mug():
    # right wing reaching out, holding the pitcher (drawn first, jug on top)
    stroke([(540, 585), (598, 512), (640, 472)], INK, 76)
    stroke([(540, 585), (598, 512), (640, 472)], BROWN, 62)
    for i in range(3):                     # feather fingers gripping
        stroke([(622 + i * 15, 452 + i * 12), (650 + i * 15, 468 + i * 12)],
               (96, 58, 34, 255), 7)

    # stainless milk pitcher, tilted mid-pour
    shape([(618, 420), (700, 392), (748, 448), (742, 545), (688, 592),
           (622, 560), (600, 478)], (205, 216, 224, 255), width=7)
    shape([(700, 392), (790, 442), (748, 460)], (225, 234, 240, 255), width=7)
    ellipse(662, 408, 52, 20, (240, 246, 250, 255), width=6, rot=-18)
    ellipse(662, 408, 38, 13, (255, 252, 244, 255), outline=None, rot=-18)
    stroke([(630, 462), (642, 540)], (255, 255, 255, 150), 11)  # steel shine
    stroke([(612, 470), (566, 500), (580, 552), (626, 552)],
           (150, 164, 176, 255), 17)                            # handle
    stroke([(612, 470), (566, 500), (580, 552), (626, 552)], INK, 3)

    # the milk stream: a wobbly white ribbon from spout to coffee
    stream = [(786, 452), (788, 526), (770, 600), (754, 660)]
    stroke(stream, (214, 196, 170, 255), 21)
    stroke(stream, (255, 252, 244, 255), 15)
    for dx, dy, dr in ((798, 500, 9), (736, 560, 7), (792, 610, 8),
                       (722, 636, 6)):
        ellipse(dx, dy, dr, dr + 4, (255, 252, 244, 255), width=3)

    # big ceramic mug in the foreground
    soft_shadow(752, 952, 215, 30, 85)
    shape([(566, 682), (938, 682), (922, 900), (880, 948), (624, 948),
           (582, 900)], (250, 244, 230, 255), width=8)
    shape([(580, 690), (924, 690), (922, 732), (582, 732)],
           (233, 128, 106, 255), outline=None)                  # coral band
    stroke([(582, 732), (922, 732)], INK, 6)
    # handle
    stroke([(932, 742), (1002, 782), (996, 862), (924, 888)], INK, 44)
    stroke([(932, 742), (1002, 782), (996, 862), (924, 888)],
           (250, 244, 230, 255), 30)
    # little painted sun on the mug
    ellipse(752, 838, 40, 40, (250, 196, 110, 255), width=5)
    for a in range(0, 360, 45):
        t = math.radians(a)
        stroke([(752 + 52 * math.cos(t), 838 + 52 * math.sin(t)),
                (752 + 70 * math.cos(t), 838 + 70 * math.sin(t))],
               (233, 150, 80, 255), 8)
    ellipse(738, 830, 6, 8, INK, outline=None)
    ellipse(766, 830, 6, 8, INK, outline=None)
    stroke([(738, 848), (752, 858), (766, 848)], INK, 5)

    # coffee surface with the hilariously crooked heart
    ellipse(752, 682, 186, 58, (122, 72, 40, 255), width=8)
    ellipse(752, 682, 168, 48, (146, 90, 50, 255), outline=None)
    heart(742, 682, 112, (214, 168, 116, 255), crooked=1.0, squash=0.62)
    heart(740, 678, 106, (255, 248, 232, 255), crooked=1.0, squash=0.62)
    heart(726, 668, 58, (250, 232, 200, 150), crooked=1.0, squash=0.62)
    ellipse(872, 706, 20, 9, (255, 248, 232, 255), outline=None)  # stray blob
    ellipse(622, 660, 13, 6, (255, 248, 232, 255), outline=None)
    # ripple where the stream lands
    for rr in (26, 44):
        d.arc(box(752 - rr, 682 - rr * 0.32, 752 + rr, 682 + rr * 0.32),
              start=15, end=165, fill=(255, 240, 214, 200), width=4 * S)

    # foam splat + drip escaping down the mug: comedy evidence
    ellipse(640, 760, 17, 24, (255, 252, 244, 255), width=4)
    ellipse(612, 806, 10, 14, (255, 252, 244, 255), width=4)
    ellipse(560, 966, 34, 12, (255, 252, 244, 255), width=4)
    ellipse(618, 978, 16, 8, (255, 252, 244, 255), outline=None)

    # steam curls rising past the pitcher
    for sx, sy, ph in ((640, 620, 0), (852, 606, 2)):
        pts = [(sx + 22 * math.sin(ph + i * 0.9), sy - i * 30)
               for i in range(5)]
        stroke(pts, (255, 255, 255, 115), 9)

    # proud sparkles around the crooked heart
    for sx, sy, sr in ((548, 612, 20), (958, 622, 24), (906, 540, 16)):
        shape([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28),
               (sx + sr, sy), (sx + sr * 0.28, sy + sr * 0.28),
               (sx, sy + sr), (sx - sr * 0.28, sy + sr * 0.28),
               (sx - sr, sy), (sx - sr * 0.28, sy - sr * 0.28)],
              (255, 205, 92, 255), width=4)


def main():
    background()
    owl()
    pitcher_and_mug()
    glow(512, 470, 560, (255, 220, 160), 36)   # morning warmth over all
    out = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
