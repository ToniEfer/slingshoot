#!/usr/bin/env python3
"""Wycina ciała niebieskie z layout/planety.ai (warstwa 'planety') do img/bodies/<id>.webp.
Użycie: python3 tools/extract_bodies.py [planety.ai]   Wymaga: pymupdf, pillow, numpy, scipy."""
import sys, os, numpy as np, pymupdf as fitz
from PIL import Image, ImageDraw
from scipy import ndimage
src = sys.argv[1] if len(sys.argv) > 1 else 'layout/planety.ai'; Z = 4
d = fitz.open(src)
for i, c in enumerate(d.layer_ui_configs()):
    d.set_layer_ui_config(i, action=0 if c['text'] == 'planety' else 2)
pix = d[0].get_pixmap(matrix=fitz.Matrix(Z, Z), alpha=True)
im = Image.frombytes('RGBA', (pix.width, pix.height), pix.samples)
ROUND = {'mercury':(218,708,113,113),'venus':(414,708,113,113),'earth':(609,707,115,115),'mars':(805,708,114,114),'jupiter':(1001,708,114,113),
 'uranus':(1393,708,113,113),'neptune':(1589,708,112,112),'moon':(1289,137,107,107),'triton':(1439,140,109,108),'titan':(1585,139,107,107),
 'callisto':(1135,281,110,110),'io':(1288,284,110,109),'ganymede':(1438,282,110,111)}
crop = lambda b: im.crop((b[0]*Z, b[1]*Z, (b[0]+b[2])*Z, (b[1]+b[3])*Z))
os.makedirs('img/bodies', exist_ok=True)
def save(c, k, mx): c.thumbnail((mx, mx), Image.LANCZOS); c.save(f'img/bodies/{k}.webp', 'WEBP', quality=88, method=6)
for k, b in ROUND.items():
    c = crop(b); a = np.array(c); m = Image.new('L', c.size, 0); ImageDraw.Draw(m).ellipse((2, 2, c.width-3, c.height-3), fill=255)
    a[:, :, 3] = np.minimum(a[:, :, 3], np.array(m)); save(Image.fromarray(a), k, 180)
a = np.array(crop((1110,675,288,173))); lab, n = ndimage.label(a[:, :, 3] > 10)
keep = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n+1))))
a[:, :, 3] = np.where(ndimage.binary_dilation(lab == keep, iterations=3), a[:, :, 3], 0); c = Image.fromarray(a); save(c.crop(c.getbbox()), 'saturn', 360)
a = np.array(crop((88,198,382,382))).astype(float); a[:, :, 3] = np.minimum(a[:, :, 3], np.clip(a[:, :, :3].max(2)/255*1.3, 0, 1)*255)
save(Image.fromarray(a.astype(np.uint8)), 'sun', 320)
c = crop((1581,286,115,108)); save(c.crop(c.getbbox()), 'asteroid', 180)
print('OK', len(os.listdir('img/bodies')))
