#!/usr/bin/env python3
"""Build real SVGA 2.x files (zlib-compressed protobuf MovieEntity) + PNG assets.
No third-party protobuf needed: minimal wire encoder for the svga.proto schema.
Schema (com.opensource.svga):
 MovieEntity{version=1, params=2, images=3 map<string,bytes>, sprites=4}
 MovieParams{viewBoxWidth=1f, viewBoxHeight=2f, fps=3i, frames=4i}
 SpriteEntity{imageKey=1, frames=2, matteKey=3}
 FrameEntity{alpha=1f, layout=2, transform=3}
 Layout{x=1f,y=2f,width=3f,height=4f}  Transform{a=1,b=2,c=3,d=4,tx=5,ty=6 floats}
Convention: layout=(0,0,w,h), transform carries position/scale.
"""
import math, os, random, struct, zlib, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(BASE)
OUT = BASE
os.makedirs(OUT, exist_ok=True)
random.seed(7)

# ---------- protobuf wire encoder ----------
def varint(n):
    out = b""
    while True:
        b = n & 0x7F; n >>= 7
        if n: out += bytes([b | 0x80])
        else: out += bytes([b]); break
    return out
def tag(field, wt): return varint((field << 3) | wt)
def f_float(field, v): return tag(field, 5) + struct.pack("<f", float(v))
def f_int(field, v): return tag(field, 0) + varint(int(v))
def f_bytes(field, data): return tag(field, 2) + varint(len(data)) + data
def f_str(field, s): return f_bytes(field, s.encode("utf-8"))

def frame_msg(alpha, w, h, tx, ty, sx=1.0, sy=1.0):
    layout = f_float(1, 0) + f_float(2, 0) + f_float(3, w) + f_float(4, h)
    trans = (f_float(1, sx) + f_float(2, 0) + f_float(3, 0) + f_float(4, sy)
             + f_float(5, tx) + f_float(6, ty))
    return f_float(1, max(0.0, min(1.0, alpha))) + f_bytes(2, layout) + f_bytes(3, trans)

def build_svga(path, W, H, fps, nframes, images, sprites):
    """images: {key: PIL Image}; sprites: [(key, [(alpha,tx,ty,sx,sy), ...nframes])]"""
    params = f_float(1, W) + f_float(2, H) + f_int(3, fps) + f_int(4, nframes)
    msg = f_str(1, "2.0.0") + f_bytes(2, params)
    for key, img in images.items():
        buf = io.BytesIO()
        out_img = img
        if img.width * img.height > 60000:  # PNG-8 palette: big size win, alpha kept
            out_img = img.quantize(256, method=Image.FASTOCTREE)
        out_img.save(buf, "PNG", optimize=True)
        entry = f_str(1, key) + f_bytes(2, buf.getvalue())
        msg += f_bytes(3, entry)
    for key, frames in sprites:
        assert len(frames) == nframes, (key, len(frames), nframes)
        w, h = images[key].size
        sp = f_str(1, key)
        for (alpha, tx, ty, sx, sy) in frames:
            sp += f_bytes(2, frame_msg(alpha, w, h, tx, ty, sx, sy))
        msg += f_bytes(4, sp)
    data = zlib.compress(msg, 9)
    with open(path, "wb") as fh: fh.write(data)
    return len(data)

# ---------- helpers ----------
def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)
def arfont(sz):
    for p in ["/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
              "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return font(sz)
def clamp01(v): return max(0.0, min(1.0, v))
def ease_out_cubic(t): return 1 - (1 - t) ** 3
def ease_out_back(t, s=0.9): return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2

GOLD = (255, 196, 86); GOLD_L = (255, 232, 190); DARK = (14, 12, 20)

# ================= 1) LUXURY ENTRANCE SVGA =================
W, H, FPS, DUR = 1080, 720, 30, 4.5
N = int(FPS * DUR); FLOOR = 545
car = Image.open(os.path.join(SRC, "car-cutout.png")).convert("RGBA")
cw, ch = car.size  # 880x254

# reflection: flipped, vertical fade
refl = car.transpose(Image.FLIP_TOP_BOTTOM)
grad = Image.linear_gradient("L").resize((cw, ch)).point(lambda v: int((255 - v) * 0.16))
refl.putalpha(ImageChops.multiply(refl.split()[3], grad))

# soft gold glow ellipse
glow = Image.new("RGBA", (920, 300), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([10, 10, 910, 290], fill=(255, 180, 60, 80))
glow = glow.filter(ImageFilter.GaussianBlur(45))

# particle dot
dot = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
ImageDraw.Draw(dot).ellipse([7, 7, 17, 17], fill=(255, 215, 130, 255))
dot = dot.filter(ImageFilter.GaussianBlur(2.5))

# speed streak (gradient line)
streak = Image.new("RGBA", (340, 6), (0, 0, 0, 0))
sp = streak.load()
for x in range(340):
    a = int(200 * (x / 340) ** 1.5)
    for y in range(6): sp[x, y] = (255, 205, 110, a)
streak = streak.filter(ImageFilter.GaussianBlur(1.2))

# floor line
floor = Image.new("RGBA", (960, 4), (0, 0, 0, 0))
fp = floor.load()
for x in range(960):
    a = int(150 * math.sin(math.pi * x / 960))
    for y in range(4): fp[x, y] = (255, 200, 110, a)

# VIP plate
pw, ph = 560, 92
plate = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); pd = ImageDraw.Draw(plate)
pd.rounded_rectangle([1, 1, pw - 2, ph - 2], 45, fill=DARK + (225,), outline=GOLD + (255,), width=3)
pd.rounded_rectangle([18, 18, 128, ph - 18], 27, fill=GOLD + (255,))
pd.text((73, ph // 2), "VIP", font=font(34), fill=(24, 16, 4, 255), anchor="mm")
pd.text((pw - 34, ph // 2 - 2), "دخول فاخر", font=arfont(40), fill=GOLD_L + (255,),
        anchor="rm", direction="rtl", language="ar")

# title block
title = Image.new("RGBA", (760, 130), (0, 0, 0, 0)); td = ImageDraw.Draw(title)
td.text((380, 34), "L U X U R Y   E N T R A N C E", font=font(40), fill=(255, 222, 160, 255), anchor="mm")
td.line([190, 68, 570, 68], fill=GOLD + (210,), width=3)
td.text((380, 98), "تأثير دخول لتطبيقات الدردشة الصوتية", font=arfont(26),
        fill=(235, 225, 210, 255), anchor="mm", direction="rtl", language="ar")

images = {"car": car, "refl": refl, "glow": glow, "dot": dot,
          "streak": streak, "floor": floor, "plate": plate, "title": title}

def car_pos(t):
    p = clamp01((t - 0.25) / 1.3)
    ex = ease_out_back(p) if p > 0 else 0
    cx = (-cw - 60) + ((W - cw) // 2 - (-cw - 60)) * ex
    bob = math.sin(max(0, t - 1.55) * 2.2) * 2.5 if t > 1.55 else 0
    return p, cx, FLOOR - ch + bob

particles = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.4, 1.4),
              random.uniform(8, 30), random.uniform(0, 6.28)) for _ in range(42)]
streaks = [(random.uniform(180, 520), random.uniform(0.5, 1.0), random.uniform(0, 120)) for _ in range(10)]

sprites = []
# glow (behind car, follows it)
fr = []
for i in range(N):
    t = i / FPS; p, cx, cy = car_pos(t)
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append((0.85 * clamp01(p * 2) * fade, cx - 20, FLOOR - 150, 1, 1))
sprites.append(("glow", fr))
# particles
for (x, y, s, spd, ph_) in particles:
    fr = []
    for i in range(N):
        t = i / FPS
        yy = (y - t * spd) % H; xx = x + math.sin(t * 0.9 + ph_) * 8
        a = max(0.0, 0.35 + 0.3 * math.sin(t * 2 + ph_))
        fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
        fr.append((a * fade, xx, yy, s, s))
    sprites.append(("dot", fr))
# streaks
for (sy, sf, off) in streaks:
    fr = []
    for i in range(N):
        t = i / FPS; p, cx, cy = car_pos(t)
        speed = (1 - p) if 0 < p < 1 else 0
        fr.append((0.75 * speed * sf, cx + cw * 0.15 - 340 - off, sy, 1, 1))
    sprites.append(("streak", fr))
# reflection
fr = []
for i in range(N):
    t = i / FPS; p, cx, cy = car_pos(t)
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append((clamp01(p * 2) * fade, cx, FLOOR + 4, 1, 1))
sprites.append(("refl", fr))
# ghosts
for k, ga in [(70, 0.24), (140, 0.13)]:
    fr = []
    for i in range(N):
        t = i / FPS; p, cx, cy = car_pos(t)
        speed = (1 - p) if 0 < p < 1 else 0
        a = ga if 0 < p < 0.92 else 0
        fr.append((a, cx - k * speed - 10, cy, 1, 1))
    sprites.append(("car", fr))
# car
fr = []
for i in range(N):
    t = i / FPS; p, cx, cy = car_pos(t)
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append(((1 if p > 0 else 0) * fade, cx, cy, 1, 1))
sprites.append(("car", fr))
# floor line
fr = []
for i in range(N):
    t = i / FPS
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append((clamp01(t / 0.8) * fade, (W - 960) // 2, FLOOR + 2, 1, 1))
sprites.append(("floor", fr))
# plate
fr = []
for i in range(N):
    t = i / FPS; pp = ease_out_cubic(clamp01((t - 1.7) / 0.6))
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append((pp * fade, (W - pw) // 2, 600 + (1 - pp) * 46, 1, 1))
sprites.append(("plate", fr))
# title
fr = []
for i in range(N):
    t = i / FPS; tp = clamp01((t - 2.1) / 0.7)
    fade = 1 - clamp01((t - (DUR - 0.35)) / 0.35) * 0.9
    fr.append((tp * fade, (W - 760) // 2, 38, 1, 1))
sprites.append(("title", fr))

size1 = build_svga(os.path.join(OUT, "luxury-entrance.svga"), W, H, FPS, N, images, sprites)
print("luxury-entrance.svga", size1, "sprites", len(sprites))

# ================= 2) AVATAR FRAME =================
S = 512; C = S // 2
frame_img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame_img)
# outer glow ring
glow_ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow_ring).ellipse([C - 218, C - 218, C + 218, C + 218], outline=(255, 190, 70, 160), width=26)
frame_img.alpha_composite(glow_ring.filter(ImageFilter.GaussianBlur(16)))
fd = ImageDraw.Draw(frame_img)
# main gold rings (gradient-ish: layered strokes)
for r, wdt, col in [(212, 22, (184, 124, 28, 255)), (212, 14, (255, 196, 86, 255)),
                    (212, 6, (255, 236, 180, 255)), (186, 4, (255, 210, 110, 255)),
                    (238, 3, (255, 210, 110, 200))]:
    fd.ellipse([C - r, C - r, C + r, C + r], outline=col, width=wdt)
# gems around ring
for k in range(12):
    ang = k * math.pi / 6 + math.pi / 12
    gx, gy = C + 212 * math.cos(ang), C + 212 * math.sin(ang)
    r = 13 if k % 3 == 0 else 8
    fd.polygon([(gx, gy - r), (gx + r * 0.75, gy), (gx, gy + r), (gx - r * 0.75, gy)],
               fill=(255, 240, 200, 255), outline=(170, 110, 20, 255))
    fd.ellipse([gx - 3, gy - 5, gx + 2, gy], fill=(255, 255, 255, 230))
# crown at top
cx0, cy0 = C, 68
crown = [(cx0 - 62, cy0 + 34), (cx0 - 70, cy0 - 26), (cx0 - 34, cy0 + 2), (cx0, cy0 - 44),
         (cx0 + 34, cy0 + 2), (cx0 + 70, cy0 - 26), (cx0 + 62, cy0 + 34)]
fd.polygon(crown, fill=(255, 196, 86, 255), outline=(150, 95, 15, 255))
fd.rounded_rectangle([cx0 - 64, cy0 + 32, cx0 + 64, cy0 + 52], 9, fill=(230, 165, 55, 255),
                     outline=(150, 95, 15, 255))
for dx, col in [(-36, (220, 60, 80, 255)), (0, (60, 180, 220, 255)), (36, (90, 210, 140, 255))]:
    fd.ellipse([cx0 + dx - 9, cy0 + 14, cx0 + dx + 9, cy0 + 32], fill=col, outline=(255, 240, 200, 255))
for dx, dy in [(-70, -34), (0, -54), (70, -34)]:
    fd.ellipse([cx0 + dx - 8, cy0 + dy - 8, cx0 + dx + 8, cy0 + dy + 8],
               fill=(255, 236, 180, 255), outline=(150, 95, 15, 255))
# side wings (simple layered feathers)
for side in (-1, 1):
    for k in range(4):
        y0 = C - 30 + k * 34; ln = 54 - k * 8
        x0 = C + side * 192
        fd.polygon([(x0, y0), (x0 + side * ln, y0 - 20 + k * 7), (x0 + side * (ln - 16), y0 + 12)],
                   fill=(255, 205, 100, 235), outline=(160, 105, 20, 255))
# bottom VIP ribbon
fd.rounded_rectangle([C - 88, S - 78, C + 88, S - 30], 24, fill=DARK + (235,),
                     outline=GOLD + (255,), width=3)
fd.text((C, S - 54), "VIP", font=font(34), fill=GOLD_L + (255,), anchor="mm")
frame_img.save(os.path.join(OUT, "avatar-frame-vip.png"))

# sparkle sprite for animated frame
spark = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); sd = ImageDraw.Draw(spark)
sd.polygon([(32, 2), (38, 26), (62, 32), (38, 38), (32, 62), (26, 38), (2, 32), (26, 26)],
           fill=(255, 240, 195, 255))
spark = spark.filter(ImageFilter.GaussianBlur(0.8))
NF2 = 60
sprites2 = []
fr = []
for i in range(NF2):
    s = 1 + 0.012 * math.sin(i / NF2 * math.pi * 4)
    fr.append((1, C - C * s, C - C * s, s, s))
sprites2.append(("frame", fr))
for k in range(8):
    ang0 = k * math.pi / 4
    fr = []
    for i in range(NF2):
        ang = ang0 + i / NF2 * math.pi * 2
        x = C + 212 * math.cos(ang) - 32; y = C + 212 * math.sin(ang) - 32
        a = 0.35 + 0.65 * abs(math.sin(i / NF2 * math.pi * 4 + k))
        s = 0.55 + 0.45 * abs(math.sin(i / NF2 * math.pi * 4 + k * 1.3))
        fr.append((a, C + (x - C) , C + (y - C), s, s))  # tx,ty top-left approx (scale from origin)
        # correct centering under scale: recompute
        fr[-1] = (a, (C + 212 * math.cos(ang)) - 32 * s, (C + 212 * math.sin(ang)) - 32 * s, s, s)
    sprites2.append(("spark", fr))
size2 = build_svga(os.path.join(OUT, "avatar-frame-vip.svga"), S, S, 30, NF2,
                   {"frame": frame_img, "spark": spark}, sprites2)
print("avatar-frame-vip.svga", size2)

# ================= 3) LEVEL BADGE =================
BW, BH = 640, 256
badge = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); bd = ImageDraw.Draw(badge)
# shield/star medallion left
mx, my, mr = 128, 128, 104
bd.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(20, 16, 26, 255), outline=GOLD + (255,), width=6)
bd.ellipse([mx - mr + 16, my - mr + 16, mx + mr - 16, my + mr - 16], outline=(255, 220, 150, 220), width=3)
# star
pts = []
for k in range(10):
    ang = -math.pi / 2 + k * math.pi / 5
    rr = 62 if k % 2 == 0 else 27
    pts.append((mx + rr * math.cos(ang), my - 16 + rr * math.sin(ang)))
bd.polygon(pts, fill=GOLD + (255,), outline=(150, 95, 15, 255))
bd.text((mx, my + 62), "50", font=font(44), fill=GOLD_L + (255,), anchor="mm")
# pill body
bd.rounded_rectangle([196, 58, BW - 16, BH - 58], 70, fill=DARK + (240,), outline=GOLD + (255,), width=4)
bd.text((432, 104), "LEVEL 50", font=font(56), fill=GOLD_L + (255,), anchor="mm")
bd.text((432, 162), "المستوى الذهبي", font=arfont(34), fill=(235, 220, 195, 255),
        anchor="mm", direction="rtl", language="ar")
badge.save(os.path.join(OUT, "level-badge-50.png"))

# shine sweep sprite
shine = Image.new("RGBA", (180, BH), (0, 0, 0, 0)); shp = shine.load()
for x in range(180):
    a = int(110 * math.sin(math.pi * x / 180))
    for y in range(BH): shp[x, y] = (255, 240, 200, a)
shine = shine.rotate(18, expand=True, resample=Image.BICUBIC)
NF3 = 60
sprites3 = [[("badge", [(1, 0, 0, 1, 1)] * NF3)][0]]
fr = []
for i in range(NF3):
    p = (i / NF3 * 1.6) % 1.0
    x = -260 + p * (BW + 420)
    fr.append((0.55 * math.sin(math.pi * p), x, -60, 1, 1))
sprites3.append(("shine", fr))
# sparkles on medallion
for k, (sx0, sy0) in enumerate([(60, 50), (196, 66), (84, 206)]):
    fr = []
    for i in range(NF3):
        a = abs(math.sin(i / NF3 * math.pi * 4 + k * 2.1))
        s = 0.4 + 0.6 * a
        fr.append((a, sx0 - 32 * s, sy0 - 32 * s, s, s))
    sprites3.append(("spark", fr))
size3 = build_svga(os.path.join(OUT, "level-badge-50.svga"), BW, BH, 30, NF3,
                   {"badge": badge, "shine": shine, "spark": spark}, sprites3)
print("level-badge-50.svga", size3)
print("done")
