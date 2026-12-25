"""The film title and the closing card: 1920s theatre lettering in gold, letters rising one by one, then a sweep of light."""
import numpy as np, cv2
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920; FT = lambda s: ImageFont.truetype('title.ttf', s)
ez = lambda x: 1-(1-min(1, max(0, x)))**3
def back(x): x = min(1, max(0, x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def gold(m, y0, y1):
    """Metal look: pale at the top, a dark horizon line just under the middle, warm at the foot."""
    u = np.clip((np.arange(H)-y0)/(y1-y0), 0, 1); k = [0, .40, .52, .56, .80, 1]; c = np.array([(255, 250, 222), (255, 222, 128), (240, 176, 58), (196, 118, 30), (250, 196, 84), (255, 236, 176)])/255
    return np.stack([np.interp(u, k, c[:, i]) for i in (2, 1, 0)], 1)[:, None].repeat(W, 1).astype('f4')
@lru_cache(None)
def glyphs(s, size, y, sp, depth):
    f = FT(size); L_ = [f.getlength(c)+sp for c in s]; x = W/2-(sum(L_)-sp)/2; assert x > 85, (s, 'too wide', x); o = []; bb = f.getbbox('N', anchor='ls'); G_ = gold(None, y+bb[1], y+bb[3])
    for c, w in zip(s, L_):
        if c != ' ':
            m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x, y), c, font=f, anchor='ls', fill=255); face = np.array(m).astype('f4')/255
            m = Image.new('L', (W, H)); d_ = ImageDraw.Draw(m); [d_.text((x, y+k), c, font=f, anchor='ls', fill=255, stroke_width=max(3, size//26), stroke_fill=255) for k in range(0, depth+1, 2)]; side = np.array(m).astype('f4')/255
            sh = cv2.GaussianBlur(np.roll(side, depth+6, 0), (0, 0), 14)*.6
            hi = np.clip(face-np.roll(face, 3, 0), 0, 1)[..., None]*.6; col = G_*(1-hi)+hi      # lit top edge
            a = np.clip(sh+side*(1-sh), 0, 1); rgb = np.where(side[..., None] > 0, np.array([.10, .055, .23], 'f4'), 0)*side[..., None]; rgb = rgb*(1-face[..., None])+col*face[..., None]
            o.append((x+w/2, rgb.astype('f4'), np.maximum(a, face).astype('f4'), face))      # premultiplied colour, cover, face
        x += w
    return o
def put(im, spr, cx, cy, sc, dy, al, glow):
    _, rgb, a, face = spr; M = np.float32([[sc, 0, cx*(1-sc)], [0, sc, cy*(1-sc)+dy]]); w_ = lambda z: cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_LINEAR)
    im = im*(1-w_(a)[..., None]*al)+w_(rgb)*al; return im+(w_(face)*glow)[..., None]*np.array([.75, .92, 1.0], 'f4')*al if glow is not None else im
_yy, _xx = np.mgrid[0:H, 0:W].astype('f4')
def line(im, y, half0, half1, u, th=4, dia=True):
    """Two gold rules growing outward from the words, each ending in a small diamond."""
    lay = Image.new('L', (W, H)); d_ = ImageDraw.Draw(lay); h = half0+(half1-half0)*u
    if u <= 0: return im
    for s in (-1, 1):
        x0, x1 = sorted((W/2+s*half0, W/2+s*h)); d_.rectangle([x0, y-th//2, x1, y+th//2], fill=255); d_.rectangle([x0, y+th//2+6, x1, y+th//2+7], fill=200); q = W/2+s*h; d_.polygon([(q-11, y+3), (q, y-8), (q+11, y+3), (q, y+14)], fill=255)
    m = np.array(lay).astype('f4')[..., None]/255; sh = cv2.GaussianBlur(np.roll(m[..., 0], 5, 0), (0, 0), 6)[..., None]*.7; return (im*(1-sh))*(1-m)+np.array([.38, .78, 1.0], 'f4')*m
def words(im, s, size, y, sp, depth, t, t0, step, sweep):
    band = None
    if sweep is not None and 0 < sweep < 1: c = -250+(W+500)*sweep; band = np.exp(-((_xx+.45*(_yy-y)-c)/70)**2)*.85
    for k, g in enumerate(glyphs(s, size, y, sp, depth)):
        u = (t-t0-k*step)/.30
        if u > 0: im = put(im, g, g[0], y-size*.35, .72+.28*back(u), 70*(1-ez(u)), min(1, u*2.2), band)
    return im
DIM = np.exp(-((_yy-1330)/360)**2)[..., None]
def film_title(im, t, left):
    """t = seconds since the title started, left = seconds until the cut."""
    im = im*(1-.62*DIM*ez(t/.35)); im = words(im, 'DEAR', 92, 1190, 16, 6, t, .02, .035, None); im = line(im, 1155, 205, 400, ez((t-.10)/.45))
    im = words(im, 'NEW YORK', 166, 1362, 1, 12, t, .16, .045, (t-.85)/.60); im = line(im, 1446, 150, 400, ez((t-.45)/.45)); return words(im, 'PART 1', 62, 1467, 9, 5, t, .52, .025, None)
def end_card(im, t):
    g = np.exp(-((_xx-W/2)/520)**2-((_yy-880)/260)**2)[..., None]*np.array([.05, .10, .19], 'f4')*ez(t/.5); im = im+g
    im = line(im, 735, 0, 330, ez(t/.5)); im = words(im, 'TO BE', 96, 870, 12, 6, t, 0, .02, None); im = words(im, 'CONTINUED', 134, 1006, 2, 10, t, .08, .022, (t-.50)/.55); return line(im, 1085, 0, 330, ez((t-.10)/.5))
