#!/usr/bin/env python3
"""Decode .svga files (zlib+protobuf wire), validate, render sample frames like a player,
and build portfolio upload assets (cover, previews on dark bg)."""
import io, os, struct, zlib, json
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(BASE)

def read_varint(data, pos):
    result = shift = 0
    while True:
        b = data[pos]; pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80): break
        shift += 7
    return result, pos

def parse_fields(data):
    pos, fields = 0, []
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        field, wt = tag >> 3, tag & 7
        if wt == 0:
            v, pos = read_varint(data, pos)
        elif wt == 5:
            v = struct.unpack("<f", data[pos:pos+4])[0]; pos += 4
        elif wt == 2:
            ln, pos = read_varint(data, pos)
            v = data[pos:pos+ln]; pos += ln
        else:
            raise ValueError(f"bad wire type {wt}")
        fields.append((field, wt, v))
    return fields

def decode_svga(path):
    raw = open(path, "rb").read()
    assert raw[0] == 0x78, f"not zlib: {raw[:2].hex()}"
    msg = zlib.decompress(raw)
    movie = {"version": None, "params": {}, "images": {}, "sprites": []}
    for field, wt, v in parse_fields(msg):
        if field == 1: movie["version"] = v.decode()
        elif field == 2:
            for f2, _, v2 in parse_fields(v):
                movie["params"][f2] = v2
        elif field == 3:
            key = val = None
            for f2, _, v2 in parse_fields(v):
                if f2 == 1: key = v2.decode()
                elif f2 == 2: val = v2
            movie["images"][key] = val
        elif field == 4:
            sprite = {"imageKey": None, "frames": []}
            for f2, _, v2 in parse_fields(v):
                if f2 == 1: sprite["imageKey"] = v2.decode()
                elif f2 == 2:
                    fr = {}
                    for f3, _, v3 in parse_fields(v2):
                        if f3 == 1: fr["alpha"] = v3
                        elif f3 == 2:
                            fr["layout"] = {f4: v4 for f4, _, v4 in parse_fields(v3)}
                        elif f3 == 3:
                            fr["transform"] = {f4: v4 for f4, _, v4 in parse_fields(v3)}
                    sprite["frames"].append(fr)
            movie["sprites"].append(sprite)
    return raw, movie

def render_frame(movie, idx, bg=(16, 13, 24, 255)):
    W = int(movie["params"][1]); H = int(movie["params"][2])
    canvas = Image.new("RGBA", (W, H), bg)
    cache = {}
    for sp in movie["sprites"]:
        fr = sp["frames"][idx]
        alpha = fr.get("alpha", 1)
        if alpha < 0.02: continue
        key = sp["imageKey"]
        if key not in cache:
            cache[key] = Image.open(io.BytesIO(movie["images"][key])).convert("RGBA")
        img = cache[key]
        tr = fr["transform"]; sx, sy = tr.get(1, 1), tr.get(4, 1)
        tx, ty = tr.get(5, 0), tr.get(6, 0)
        nw, nh = max(1, round(img.width * sx)), max(1, round(img.height * sy))
        layer = img.resize((nw, nh), Image.LANCZOS) if (nw, nh) != img.size else img.copy()
        if alpha < 1:
            layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
        canvas.alpha_composite(layer, (round(tx), round(ty)))
    return canvas

report = {}
for name, frame_idx in [("luxury-entrance.svga", 95), ("avatar-frame-vip.svga", 30),
                        ("level-badge-50.svga", 30)]:
    path = os.path.join(BASE, name)
    raw, movie = decode_svga(path)
    W, H, fps, nframes = (movie["params"][1], movie["params"][2],
                          movie["params"][3], movie["params"][4])
    assert movie["version"] == "2.0.0"
    img_info = {}
    for k, data in movie["images"].items():
        assert data[:8] == b"\x89PNG\r\n\x1a\n", k
        im = Image.open(io.BytesIO(data)); im.load()
        img_info[k] = f"{im.width}x{im.height} {im.mode} {len(data)}B"
    for sp in movie["sprites"]:
        assert sp["imageKey"] in movie["images"], sp["imageKey"]
        assert len(sp["frames"]) == nframes, (sp["imageKey"], len(sp["frames"]))
        for fr in sp["frames"]:
            assert 0 <= fr["alpha"] <= 1
    rendered = render_frame(movie, frame_idx)
    out_png = os.path.join(BASE, f"verify-{name.replace('.svga','')}-frame{frame_idx}.png")
    rendered.convert("RGB").save(out_png)
    report[name] = {"bytes": len(raw), "magic": raw[:2].hex(), "version": movie["version"],
                    "canvas": f"{W:.0f}x{H:.0f}", "fps": fps, "frames": nframes,
                    "duration_s": round(nframes / fps, 2), "sprites": len(movie["sprites"]),
                    "images": img_info, "render_check": os.path.basename(out_png)}
    print(name, json.dumps(report[name], ensure_ascii=False))

# ---- portfolio assets ----
def font(sz): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
def arfont(sz): return ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf", sz)

# cover 1280x720: entrance still left/center + frame & badge right column
still = Image.open(os.path.join(SRC, "preview-still.png")).convert("RGBA").resize((1280, 640), Image.LANCZOS)
cover = Image.new("RGBA", (1280, 720), (10, 8, 16, 255)); cover.alpha_composite(still, (0, 0)); d = ImageDraw.Draw(cover, "RGBA")
d.rectangle([0, 648, 1280, 720], fill=(10, 8, 16, 215))
d.text((36, 684), "SVGA  •  Voice-Chat Entrance  •  Avatar Frame  •  Level Badge",
       font=font(30), fill=(255, 232, 190, 255), anchor="lm")
fr_img = Image.open(os.path.join(BASE, "avatar-frame-vip.png")).resize((210, 210), Image.LANCZOS)
cover.alpha_composite(fr_img, (1030, 24))
bd_img = Image.open(os.path.join(BASE, "level-badge-50.png")).resize((320, 128), Image.LANCZOS)
cover.alpha_composite(bd_img, (928, 250))
cover.convert("RGB").save(os.path.join(BASE, "portfolio-cover-1280x720.jpg"), quality=90)

# frame preview on dark with neutral silhouette placeholder
prev = Image.new("RGBA", (640, 640), (18, 15, 28, 255)); pd = ImageDraw.Draw(prev)
pd.ellipse([170, 170, 470, 470], fill=(52, 48, 70, 255))
pd.ellipse([270, 215, 370, 330], fill=(150, 145, 170, 255))       # head silhouette
pd.pieslice([205, 320, 435, 520], 180, 360, fill=(150, 145, 170, 255))  # shoulders
prev.alpha_composite(Image.open(os.path.join(BASE, "avatar-frame-vip.png")).resize((640, 640), Image.LANCZOS))
prev.convert("RGB").save(os.path.join(BASE, "portfolio-avatar-frame-preview.jpg"), quality=90)

# badge preview
bp = Image.new("RGBA", (800, 360), (18, 15, 28, 255))
bp.alpha_composite(Image.open(os.path.join(BASE, "level-badge-50.png")).resize((720, 288), Image.LANCZOS), (40, 36))
bp.convert("RGB").save(os.path.join(BASE, "portfolio-level-badge-preview.jpg"), quality=90)

with open(os.path.join(BASE, "verification.json"), "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=2)
print("portfolio assets done")
