#!/usr/bin/env python3
"""Vignette 1200x630 pour un article : python3 tools/cover.py photo.jpg "Titre" sortie.jpg [bandeau]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 630
photo, title, out = sys.argv[1], sys.argv[2], sys.argv[3]
tag = sys.argv[4] if len(sys.argv) > 4 else "ACTUALITÉS FBM"
im = Image.open(photo).convert("RGB")
s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
im = ImageEnhance.Brightness(im).enhance(0.75)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for y in range(H):
    a = int(max(0, (y - 200) / (H - 200)) * 235)
    d.line([(0, y), (W, y)], fill=(6, 40, 18, a))
im = Image.alpha_composite(im.convert("RGBA"), ov); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 10], fill=(11, 110, 52)); d.rectangle([0, 10, W, 16], fill=(250, 204, 21))
f = ImageFont.truetype(os.path.join(D, "fonts/BarlowCondensed-Bold.ttf"), 66)
st = ImageFont.truetype(os.path.join(D, "fonts/BarlowCondensed-Bold.ttf"), 30)
words, lines, cur = title.split(), [], ""
for w in words:
    t = (cur + " " + w).strip()
    if d.textlength(t, font=f) > W - 120 and cur: lines.append(cur); cur = w
    else: cur = t
lines.append(cur); lines = lines[:3]
y = H - 60 - len(lines) * 72
tw = d.textlength(tag, font=st); d.rounded_rectangle([60, y - 56, 60 + tw + 32, y - 12], 20, fill=(250, 204, 21))
d.text((76, y - 52), tag, font=st, fill=(13, 58, 23))
for l in lines:
    d.text((60, y), l, font=f, fill="white"); y += 72
logo = os.path.join(D, "..", "img", "logo.png")
if os.path.exists(logo):
    lg = Image.open(logo).convert("RGBA"); lg = lg.resize((110, int(lg.height * 110 / lg.width)))
    d.rounded_rectangle([W - 160, 36, W - 30, 36 + lg.height + 20], 18, fill="white"); im.alpha_composite(lg, (W - 150, 46))
im.convert("RGB").save(out, quality=88)
