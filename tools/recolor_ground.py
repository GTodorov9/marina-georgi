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
w = np.exp(-(d / 8) ** 2 / 2) / (1 + np.exp(-(L - 60) / 4)) * np.clip((C - 11) / 8, 0, 1) / (1 + np.exp((C - 41) / 2))
k = 1 - .96 * w
res = np.stack([L + w * (tL - L) * .88, A * k + w * ta, B * k + w * tb], -1)
# the mountain (a low-chroma grey shape behind the cathedral): lift it and cool it a little so it sits back in the haze
H_, W_ = L.shape; yy, xx = np.mgrid[0:H_, 0:W_]
mt = (np.clip((yy - 440) / 20, 0, 1) * np.clip((700 - yy) / 50, 0, 1)            # rows of the mountain
      * np.clip((C - 0) / 1, 0, 1) * np.clip((16 - C) / 4, 0, 1)                 # greys only
      * np.clip((L - 62) / 4, 0, 1) * np.clip((84 - L) / 3, 0, 1)                # its tone range
      * (1 - np.clip((xx - 520) / 10, 0, 1) * np.clip((622 - xx) / 10, 0, 1)))   # not the lighthouse
res[..., 0] += mt * 6.5
res[..., 1] = res[..., 1] * (1 - mt * .6) + mt * 1.0
res[..., 2] = res[..., 2] * (1 - mt * .8) - mt * 2.5
rgb = (lab2rgb(res) * 255).round().astype(np.uint8)
# the ground itself becomes transparent, so the card's one paper colour shows through on both sides
alpha = (255 * (1 - np.clip(w * 1.18, 0, 1))).round().astype(np.uint8)
# carry the sea down to the foot of the painting (where the sand used to be), so the art reaches the card's bottom edge
from PIL import ImageFilter
patch = rgb[1052:1098, 325:462]
patch = np.concatenate([patch, patch[:, ::-1]], 1)                      # mirror sideways: seamless
patch = np.concatenate([patch] * 3, 1)[:, :W_]
rows = H_ - 1100
strip = np.concatenate([patch[::-1], patch], 0)                          # mirror downwards: no stretching
sea = np.concatenate([strip] * (rows // strip.shape[0] + 1), 0)[:rows]
sea = np.asarray(Image.fromarray(sea).filter(ImageFilter.GaussianBlur(.8))).astype(float)
wa = np.clip((np.arange(rows) - 2) / 14, 0, 1)[:, None]            # fades in under the real waterline
# the lace ornament at the foot goes too: it sat on the sand and would float on the water
orn = (np.clip((xx - 318) / 14, 0, 1) * np.clip((520 - xx) / 14, 0, 1) * np.clip((yy - 1102) / 10, 0, 1))
alpha[:] = (alpha * (1 - orn)).round().astype(np.uint8)
wa_full = np.zeros(H_); wa_full[1100:] = np.clip((np.arange(H_ - 1100) - 2) / 14, 0, 1)
a_ = alpha[1100:].astype(float) / 255
top = rgb[1100:].astype(float)
oa = a_ + (1 - a_) * wa
mix = (top * a_[..., None] + sea * ((1 - a_) * wa)[..., None]) / np.maximum(oa, 1e-6)[..., None]
rgb[1100:] = mix.round().astype(np.uint8); alpha[1100:] = (oa * 255).round().astype(np.uint8)
Image.fromarray(np.dstack([rgb, alpha]), 'RGBA').save(out, quality=92, exact=True)
print('#%02x%02x%02x' % tuple(rgb[0, rgb.shape[1] // 2]))
