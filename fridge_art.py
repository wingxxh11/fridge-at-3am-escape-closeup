#!/usr/bin/env python3
"""Fridge at 3 A.M. — "The Great Escape, close-up". PIL vector shapes, 2x supersample."""
import math
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample
W = 1024

def canvas():
    return Image.new("RGB", (W * S, W * S), (10, 16, 32))

def sc(v):
    return v * S

def box(d, xy, **kw):
    d.rounded_rectangle([sc(xy[0]), sc(xy[1]), sc(xy[2]), sc(xy[3])],
                        radius=sc(kw.pop("radius", 6)), **kw)

def ell(d, xy, **kw):
    d.ellipse([sc(xy[0]), sc(xy[1]), sc(xy[2]), sc(xy[3])], **kw)

def line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width))

def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)

def bg_gradient(img):
    px = img.load()
    top, bot = (26, 38, 68), (8, 12, 26)
    for y in range(W * S):
        t = y / (W * S)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        for x in range(0, W * S, 8):
            for dx in range(8):
                px[x + dx, y] = c
    return img

def glow(img, cx, cy, r, color=(255, 214, 130), strength=90):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 24
    for i in range(steps, 0, -1):
        rr = r * i / steps
        v = int(strength * (1 - i / steps) ** 1.6)
        c = tuple(min(255, int(color[j] * v / 255)) for j in range(3))
        ell(d, (cx - rr, cy - rr, cx + rr, cy + rr), fill=c)
    layer = layer.filter(ImageFilter.GaussianBlur(sc(18)))
    from PIL import ImageChops
    return ImageChops.add(img, layer)

def bulb(d, cx, cy):
    line(d, [(cx, 0), (cx, cy - 26)], (200, 205, 220), 5)
    box(d, (cx - 12, cy - 30, cx + 12, cy - 12), fill=(120, 128, 150), radius=3)
    ell(d, (cx - 30, cy - 14, cx + 30, cy + 42), fill=(255, 226, 150))
    ell(d, (cx - 30, cy - 14, cx + 30, cy + 42), outline=(240, 200, 110), width=sc(3))

def clock(d, cx, cy, r):
    ell(d, (cx - r, cy - r, cx + r, cy + r), fill=(238, 240, 245), outline=(40, 48, 70), width=sc(6))
    for k in range(12):
        a = k * math.pi / 6
        x1, y1 = cx + (r - 12) * math.sin(a), cy - (r - 12) * math.cos(a)
        x2, y2 = cx + (r - 22) * math.sin(a), cy - (r - 22) * math.cos(a)
        line(d, [(x1, y1), (x2, y2)], (70, 78, 100), 4)
    line(d, [(cx, cy), (cx, cy - r * 0.55)], (30, 36, 54), 7)          # minute -> 12
    line(d, [(cx, cy), (cx + r * 0.5, cy)], (30, 36, 54), 9)           # hour -> 3
    ell(d, (cx - 7, cy - 7, cx + 7, cy + 7), fill=(200, 60, 60))

def face(d, cx, cy, s=1.0, mood="determined", look=(0, 0)):
    ex, ey = sc(16 * s), sc(4 * s)
    r = 5.5 * s
    for sgn in (-1, 1):
        exx = cx + sgn * 16 * s + look[0]
        eyy = cy + look[1]
        ell(d, (exx - r, eyy - r, exx + r, eyy + r), fill=(28, 30, 40))
    if mood == "determined":
        line(d, [(cx - 26 * s, cy - 16 * s), (cx - 6 * s, cy - 9 * s)], (28, 30, 40), max(2, int(4 * s)))
        line(d, [(cx + 26 * s, cy - 16 * s), (cx + 6 * s, cy - 9 * s)], (28, 30, 40), max(2, int(4 * s)))
        line(d, [(cx - 10 * s, cy + 20 * s), (cx + 10 * s, cy + 20 * s)], (28, 30, 40), max(2, int(4 * s)))
    elif mood == "worried":
        ell(d, (cx - 7 * s, cy + 12 * s, cx + 7 * s, cy + 26 * s), fill=(28, 30, 40))
        line(d, [(cx - 26 * s, cy - 10 * s), (cx - 6 * s, cy - 17 * s)], (28, 30, 40), max(2, int(4 * s)))
        line(d, [(cx + 26 * s, cy - 10 * s), (cx + 6 * s, cy - 17 * s)], (28, 30, 40), max(2, int(4 * s)))
    elif mood == "sleepy":
        for sgn in (-1, 1):
            exx = cx + sgn * 16 * s
            d.arc([sc(exx - 8 * s), sc(cy - 4 * s), sc(exx + 8 * s), sc(cy + 8 * s)], 10, 170,
                  fill=(28, 30, 40), width=sc(max(2, int(4 * s))))
        ell(d, (cx - 6 * s, cy + 14 * s, cx + 6 * s, cy + 24 * s), fill=(28, 30, 40))
    elif mood == "caught":
        for sgn in (-1, 1):
            exx = cx + sgn * 16 * s
            ell(d, (exx - 9 * s, cy - 10 * s, exx + 9 * s, cy + 10 * s), fill=(255, 255, 255))
            ell(d, (exx - r, cy - r, exx + r, cy + r), fill=(28, 30, 40))
        ell(d, (cx - 8 * s, cy + 14 * s, cx + 8 * s, cy + 30 * s), fill=(28, 30, 40))
    elif mood == "happy":
        d.arc([sc(cx - 14 * s), sc(cy + 2 * s), sc(cx + 14 * s), sc(cy + 26 * s)], 15, 165,
              fill=(28, 30, 40), width=sc(max(2, int(4 * s))))

def limb(d, pts, w=9):
    line(d, pts, (30, 32, 44), w)

# ---------------------------------------------------------------- candidate A2
def scene_a2():
    img = bg_gradient(canvas())
    img = glow(img, 210, 120, 340)
    d = ImageDraw.Draw(img)
    # fridge interior panel
    box(d, (28, 28, 996, 996), outline=(70, 86, 122), width=sc(6), radius=18)
    # shelves
    box(d, (48, 296, 976, 324), fill=(122, 142, 178), radius=8)
    box(d, (48, 296, 976, 306), fill=(168, 186, 218), radius=4)
    box(d, (48, 884, 976, 914), fill=(122, 142, 178), radius=8)
    box(d, (48, 884, 976, 894), fill=(168, 186, 218), radius=4)
    # door open bottom-left + light wedge
    poly(d, [(48, 555), (300, 630), (300, 884), (48, 884)], fill=(246, 214, 140))
    poly(d, [(48, 555), (300, 630), (300, 884), (48, 884)], outline=(190, 150, 80), width=sc(5))
    line(d, [(90, 640), (255, 685)], (210, 170, 95), 6)   # door inner shelf line
    line(d, [(90, 760), (255, 790)], (210, 170, 95), 6)
    ell(d, (268, 752, 292, 776), fill=(120, 90, 40))  # door knob
    poly(d, [(300, 690), (575, 884), (300, 884)], fill=(255, 232, 170))
    # jars top-left (muted)
    for (x, c) in [(110, (140, 170, 205)), (225, (150, 190, 160))]:
        box(d, (x, 205, x + 80, 296), fill=c, radius=10)
        box(d, (x - 4, 188, x + 84, 208), fill=(90, 104, 138), radius=6)
    # egg waving on top shelf
    ell(d, (395, 168, 475, 296), fill=(246, 238, 220), outline=(210, 198, 168), width=sc(3))
    limb(d, [(468, 215), (512, 175)])
    face(d, 435, 228, 0.9, "happy")
    # pickle jar anchor top-right
    box(d, (745, 150, 885, 296), fill=(196, 222, 190), radius=12)
    box(d, (738, 128, 892, 152), fill=(196, 84, 74), radius=7)
    ell(d, (778, 168, 838, 286), fill=(96, 176, 96), outline=(70, 140, 70), width=sc(3))
    face(d, 808, 212, 0.85, "determined")
    # rope path points (drawn after bodies, hands grip it)
    rope = [(770, 250), (585, 355), (400, 520), (305, 690)]
    # CHEESE huge center, gripping rope
    cx, cy = 520, 500
    poly(d, [(cx - 190, cy + 95), (cx + 190, cy + 95), (cx, cy - 120)], fill=(250, 196, 64),
         outline=(214, 150, 40), width=sc(5))
    for (hx, hy, hr) in [(cx - 95, cy + 45, 22), (cx + 80, cy + 30, 17), (cx - 10, cy + 70, 13), (cx + 30, cy - 45, 12)]:
        ell(d, (hx - hr, hy - hr, hx + hr, hy + hr), fill=(232, 164, 48))
    # olive bedroll strapped near apex (escape gear)
    box(d, (cx - 78, cy - 96, cx + 6, cy - 62), fill=(122, 150, 84), radius=17)
    line(d, [(cx - 60, cy - 96), (cx - 60, cy - 62)], (84, 106, 54), 6)
    line(d, [(cx - 16, cy - 96), (cx - 16, cy - 62)], (84, 106, 54), 6)
    # arms up gripping rope at (585,355) area
    limb(d, [(cx - 55, cy - 45), (cx + 38, cy - 148)], 11)
    limb(d, [(cx + 55, cy - 60), (cx + 78, cy - 138)], 11)
    ell(d, (cx + 30, cy - 158, cx + 52, cy - 136), fill=(30, 32, 44))
    ell(d, (cx + 68, cy - 148, cx + 90, cy - 126), fill=(30, 32, 44))
    # legs kicking below
    limb(d, [(cx - 70, cy + 95), (cx - 105, cy + 150)], 11)
    limb(d, [(cx + 60, cy + 95), (cx + 100, cy + 140)], 11)
    face(d, cx, cy + 5, 1.5, "determined")
    # SAUSAGE on rope below-left
    sx, sy = 362, 662
    box(d, (sx - 42, sy - 105, sx + 42, sy + 105), fill=(206, 76, 66), radius=42)
    box(d, (sx - 42, sy - 105, sx + 42, sy + 105), outline=(168, 54, 46), width=sc(4), radius=42)
    limb(d, [(sx - 18, sy - 82), (sx + 42, sy - 150)], 10)
    limb(d, [(sx + 24, sy - 85), (sx + 62, sy - 142)], 10)
    ell(d, (sx + 34, sy - 160, sx + 56, sy - 138), fill=(30, 32, 44))
    ell(d, (sx + 54, sy - 152, sx + 76, sy - 130), fill=(30, 32, 44))
    limb(d, [(sx - 15, sy + 105), (sx - 45, sy + 155)], 10)
    limb(d, [(sx + 18, sy + 105), (sx + 55, sy + 148)], 10)
    face(d, sx, sy - 30, 1.1, "worried")
    # rope over bodies (hands already at grip points)
    line(d, rope, (232, 196, 130), 15)
    line(d, rope, (196, 158, 92), 5)
    ell(d, (748, 232, 792, 268), fill=(210, 170, 100))  # knot
    limb(d, [(828, 232), (782, 248)])  # pickle arm to knot
    # cracker landing pad
    box(d, (350, 862, 470, 884), fill=(232, 196, 130), radius=6)
    for gx in range(368, 462, 22):
        ell(d, (gx, 868, gx + 8, 876), fill=(196, 158, 92))
    # MILK guard bottom-right asleep in chair
    mx, my = 790, 740
    box(d, (mx - 78, my + 60, mx + 78, my + 82), fill=(110, 84, 60), radius=6)   # chair seat
    box(d, (mx + 55, my - 30, mx + 78, my + 82), fill=(110, 84, 60), radius=6)  # chair back
    box(d, (mx - 62, my - 95, mx + 62, my + 68), fill=(244, 246, 250), radius=8)
    poly(d, [(mx - 62, my - 95), (mx + 62, my - 95), (mx + 30, my - 140), (mx - 30, my - 140)], fill=(226, 232, 242))
    box(d, (mx - 14, my - 158, mx + 14, my - 138), fill=(70, 110, 190), radius=4)
    box(d, (mx - 62, my + 5, mx + 62, my + 38), fill=(70, 110, 190), radius=3)
    face(d, mx - 6, my - 42, 1.15, "sleepy")
    # guard cap tilted on head
    poly(d, [(mx - 58, my - 128), (mx + 30, my - 140), (mx + 22, my - 116), (mx - 50, my - 106)], fill=(60, 90, 160))
    box(d, (mx - 58, my - 112, mx + 30, my - 102), fill=(45, 68, 128), radius=3)
    # flashlight dropped on dark floor right of chair, small glow pool
    ell(d, (mx + 96, my + 118, mx + 196, my + 142), fill=(255, 240, 190))
    box(d, (mx + 104, my + 112, mx + 150, my + 130), fill=(200, 70, 60), radius=4)
    ell(d, (mx + 146, my + 110, mx + 162, my + 132), fill=(255, 240, 170))
    # Zzz bubbles
    for (zx, zy, zr) in [(mx + 95, my - 130, 13), (mx + 125, my - 168, 18), (mx + 162, my - 212, 24)]:
        ell(d, (zx - zr, zy - zr, zx + zr, zy + zr), outline=(180, 196, 230), width=sc(4))
    bulb(d, 210, 105)
    clock(d, 880, 95, 62)
    return img.resize((W, W), Image.LANCZOS)


def render(path):
    scene_a2().save(path)

if __name__ == "__main__":
    render("entry.png")
