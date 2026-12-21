"""Build print/roses.webp: painted rose sprays for two opposite corners of the 130x180 mm card back."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
R = __file__.rsplit('/tools/', 1)[0]
S = 12                      # px per mm
W, H = 130 * S, 180 * S
random.seed(4)
def leaf(d, x, y, ang, ln, col):
    wd = ln * .36; pts = []
    for t in [i / 16 for i in range(17)]:
        pts.append((t * ln, math.sin(t * math.pi) ** .8 * wd))
    for t in [i / 16 for i in range(16, -1, -1)]:
        pts.append((t * ln, -math.sin(t * math.pi) ** .8 * wd))
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    d.polygon(P, fill=col)
    d.line([(x, y), (x + ln * ca, y + ln * sa)], fill=(96, 112, 84, 150), width=2)
def sprig(d, x, y, ang, length, n, bend):
    pts = [(x, y)]; a = ang
    for i in range(n):
        a += bend; step = length / n
        x += math.cos(a) * step; y += math.sin(a) * step; pts.append((x, y))
        size = (1 - i / (n + 1.5)) * length * .2 + 14
        g = random.randint(-10, 10)
        col = (134 + g, 152 + g, 118 + g, random.randint(170, 215))
        leaf(d, x, y, a + (1 if i % 2 else -1) * random.uniform(.6, .95), size, col)
    leaf(d, x, y, a, length * .12 + 14, (140, 158, 124, 200))
    d.line(pts, fill=(120, 110, 84, 190), width=3, joint='curve')
def corner():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = (17 * S, 17 * S)
    for ang, ln, n, b in [(-.1, 66 * S, 10, .012), (.3, 30 * S, 5, -.06), (1.67, 78 * S, 11, -.012), (1.28, 32 * S, 5, .06), (.8, 22 * S, 4, 0), (3.3, 12 * S, 3, 0), (-1.9, 12 * S, 3, 0)]:
        sprig(d, c[0], c[1], ang, ln, n, b)
    L = L.filter(ImageFilter.GaussianBlur(1.1))
    def put(path, wmm, xmm, ymm, rot):
        im = Image.open(R + '/' + path).convert('RGBA')
        w = int(wmm * S); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        L.alpha_composite(im, (int(xmm * S), int(ymm * S)))
    put('assets/hero/rose-r.webp', 15, 31, 1, 25)
    put('assets/hero/rose-r.webp', 13, 1, 36, -40)
    put('assets/hero/rose-l.webp', 18, 20, 13, -115)
    put('assets/rose.webp', 30, 0, 1, 18)
    return L
c = corner()
out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(c); out.alpha_composite(c.rotate(180))
out.save(R + '/print/roses.webp', quality=90)
