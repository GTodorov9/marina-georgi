"""Recolour the peach ground of assets/hero.webp to another soft tone for the printed card.
usage: recolor_ground.py OUT.webp L a b   (target ground colour in CIE Lab)"""
import sys
import numpy as np
from PIL import Image
M = np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .0721750], [.0193339, .1191920, .9503041]])
Mi = np.linalg.inv(M); wp = np.array([.95047, 1, 1.08883])
def rgb2lab(c):
    l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    xyz = np.einsum('...j,ij->...i', l, M) / wp
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def lab2rgb(L):
    fy = (L[..., 0] + 16) / 116; f = np.stack([fy + L[..., 1] / 500, fy, fy - L[..., 2] / 200], -1)
    xyz = np.where(f ** 3 > .008856, f ** 3, (f - 16 / 116) / 7.787) * wp
    l = np.clip(np.einsum('...j,ij->...i', xyz, Mi), 0, 1)
    return np.where(l <= .0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - .055)
out, tL, ta, tb = sys.argv[1], *map(float, sys.argv[2:5])
a = np.asarray(Image.open(__file__.rsplit('/tools/', 1)[0] + '/assets/hero.webp').convert('RGB')).astype(np.float64) / 255
lab = rgb2lab(a); L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]; C = np.hypot(A, B); h = np.degrees(np.arctan2(B, A))
# weight: how much a pixel belongs to the peach ground (hue 44-80 deg, light, moderate chroma;
# low-chroma greys such as the mountain and the lighthouse are left alone)
d = np.maximum(0, np.maximum(44 - h, h - 80))
w = np.exp(-(d / 8) ** 2 / 2) / (1 + np.exp(-(L - 64) / 4)) * np.clip((C - 11) / 8, 0, 1) / (1 + np.exp((C - 37) / 2.5))
k = 1 - .9 * w
res = np.stack([L + w * (tL - L) * .75, A * k + w * ta, B * k + w * tb], -1)
rgb = (lab2rgb(res) * 255).round().astype(np.uint8)
Image.fromarray(rgb).save(out, quality=92)
print('#%02x%02x%02x' % tuple(rgb[0, rgb.shape[1] // 2]))
