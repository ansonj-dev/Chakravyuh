#!/usr/bin/env python3
"""UI art for the scene: asura portraits (cropped from the roster concept art), glyph badge icons, ornate panel frame, vignette."""
import math, os, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'Images', 'ui')
REF = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ref/Chakravyuh_25_Asuras'
FONT = os.path.join(ROOT, 'assets', 'fonts', 'YatraOne_400Regular.ttf')
os.makedirs(OUT + '/portraits', exist_ok=True)

# --- portraits ---------------------------------------------------------------------------------
for f in sorted(glob.glob(REF + '/[A-Y]_*.png')):
    L = os.path.basename(f)[0]
    im = Image.open(f).convert('RGB')
    w, h = im.size
    box = (int(w * 0.36), 0, int(w * 0.36) + h, h)
    p = im.crop(box).resize((176, 176), Image.LANCZOS)
    p.save(f'{OUT}/portraits/{L}.jpg', quality=84)
poster = glob.glob(REF + '/00_full_roster_poster.png')
if poster:
    Image.open(poster[0]).convert('RGB').resize((1024, int(1024 * 1199 / 1312)), Image.LANCZOS).save(OUT + '/roster.jpg', quality=82)

# --- badge icons -------------------------------------------------------------------------------
def badge(name, glyph, c0, c1, S=128):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:S, 0:S]
    t = np.clip((yy / S) * 0.9 + (xx / S) * 0.1, 0, 1)[..., None]
    col = np.array(c0) * (1 - t) + np.array(c1) * t
    r = np.hypot(xx - S / 2 + .5, yy - S / 2 + .5)
    disc = (r < S / 2 - 6)
    arr = np.zeros((S, S, 4), np.uint8)
    arr[..., :3] = np.clip(col * (0.65 + 0.35 * (1 - r / (S / 2))[..., None]), 0, 255).astype(np.uint8)
    arr[..., 3] = (disc * 255).astype(np.uint8)
    im = Image.fromarray(arr, 'RGBA')
    d = ImageDraw.Draw(im)
    d.ellipse([3, 3, S - 4, S - 4], outline=(255, 214, 110, 255), width=5)
    d.ellipse([11, 11, S - 12, S - 12], outline=(255, 244, 200, 120), width=2)
    f = ImageFont.truetype(FONT, int(S * 0.58))
    d.text((S / 2 + 2, S / 2 + 4), glyph, font=f, fill=(0, 0, 0, 150), anchor='mm')
    d.text((S / 2, S / 2 + 2), glyph, font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(40, 10, 50, 255))
    im.save(f'{OUT}/{name}.png')
ICONS = {
    'astra': ('अ', (255, 170, 40), (240, 50, 60)), 'burst': ('च', (255, 210, 70), (255, 110, 20)),
    'conch': ('श', (90, 210, 255), (60, 90, 255)), 'vajra': ('व', (255, 244, 130), (255, 170, 0)),
    'kavacha': ('क', (90, 255, 180), (20, 150, 110)), 'surya': ('स', (255, 190, 70), (255, 50, 120)),
    'amrit': ('ॐ', (255, 130, 210), (170, 60, 255)),
    'b_agni': ('अ', (255, 140, 40), (200, 30, 30)), 'b_vayu': ('व', (120, 230, 255), (40, 120, 255)),
    'b_prana': ('प', (255, 120, 150), (190, 30, 90)), 'b_naga': ('न', (120, 255, 140), (20, 130, 70)),
    'b_shankh': ('श', (200, 220, 255), (90, 100, 230)), 'b_kavach': ('क', (255, 220, 100), (190, 120, 20)),
    'b_lakshmi': ('ल', (255, 200, 240), (220, 90, 190)), 'b_rakta': ('र', (255, 90, 90), (110, 10, 30)),
    'b_bana': ('ब', (210, 160, 255), (100, 50, 200)),
    # Armoury weapons
    'w_dhanush': ('ध', (170, 255, 120), (40, 140, 60)), 'w_gada': ('ग', (255, 190, 90), (170, 80, 20)),
    'w_trishul': ('त', (140, 210, 255), (40, 80, 200)), 'w_chakra': ('च', (255, 230, 120), (220, 120, 20)),
}
for k, (g, a, b) in ICONS.items():
    badge('icon_' + k, g, a, b)

# --- ornate panel (9-slice friendly), 256x256, corners 48px ----------------------------------------
S = 256
im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
# ancient palette: deep maroon field, antique bronze rim (#B8862B), dark brown inner line, gold studs
yy, xx = np.mgrid[0:S, 0:S]
t = (yy / S)[..., None]
field = np.array([58, 16, 18]) * (1 - t) + np.array([34, 12, 8]) * t     # maroon -> deep brown
arr = np.zeros((S, S, 4), np.uint8)
arr[..., :3] = field.astype(np.uint8)
mask = Image.new('L', (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([4, 4, S - 5, S - 5], radius=22, fill=222)
arr[..., 3] = np.array(mask)
im = Image.fromarray(arr, 'RGBA')
d = ImageDraw.Draw(im)
d.rounded_rectangle([4, 4, S - 5, S - 5], radius=22, outline=(184, 134, 43, 255), width=4)
d.rounded_rectangle([11, 11, S - 12, S - 12], radius=16, outline=(42, 22, 8, 230), width=3)
d.rounded_rectangle([14, 14, S - 15, S - 15], radius=14, outline=(130, 86, 30, 150), width=1)
for cx, cy in [(10, 10), (S - 11, 10), (10, S - 11), (S - 11, S - 11)]:
    d.polygon([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)], fill=(214, 164, 70, 255), outline=(42, 22, 8, 255))
im.save(OUT + '/panel.png')
# highlighted variant (secondary buttons, boon cards): brighter gold rim
im2 = im.copy(); d2 = ImageDraw.Draw(im2)
d2.rounded_rectangle([4, 4, S - 5, S - 5], radius=22, outline=(236, 190, 96, 255), width=5)
im2.save(OUT + '/panel_hi.png')

# --- vignette ----------------------------------------------------------------------------------------
W, H = 512, 288
yy, xx = np.mgrid[0:H, 0:W]
d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
a = np.clip((d - 0.62) / 0.55, 0, 1) ** 1.6 * 150
arr = np.zeros((H, W, 4), np.uint8)
arr[..., 0], arr[..., 1], arr[..., 2] = 30, 10, 6
arr[..., 3] = a.astype(np.uint8)
Image.fromarray(arr, 'RGBA').save(OUT + '/vignette.png')
print('ui art done', len(os.listdir(OUT)))
