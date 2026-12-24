"""Finish: grade, glow, dust, light burst, captions, then encode with sound. usage: post.py frames_dir out.mp4 [preview frame numbers...]"""
import cv2, sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from timing import *
W, H = 1080, 1920; N = int(round(END*FPS)); D = sys.argv[1]; R = np.random.RandomState(4)
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); vig = 1-.26*np.clip(np.hypot((xx-W/2)/W*1.05, (yy-H/2)/H)*1.35-.35, 0, 1)**1.5; vig = vig[..., None]
G = [cv2.GaussianBlur(R.randn(H//2, W//2).astype('f4'), (0, 0), .8) for _ in range(5)]
smooth = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
nz = lambda s, seed: cv2.resize(cv2.GaussianBlur(np.random.RandomState(seed).rand(H//4, W//4).astype('f4'), (0, 0), s), (W//4, H//4))
def norm(a): return (a-a.min())/(a.max()-a.min())
NZ = norm(nz(9, 1))*.6+norm(nz(4, 2))*.4
P = [(R.choice([-1, 1])*R.uniform(.25, 1), R.uniform(-.25, .5), R.uniform(.6, 1.4), R.rand()*6.28) for _ in range(34)]
def dust(img, t, t0, cx, cy, amp, life):
    d = t-t0
    if d <= 0 or d > life: return img
    h, w = H//4, W//4; Y, X = np.mgrid[0:h, 0:w].astype('f4'); a = np.zeros((h, w), 'f4'); sp = 1-math.exp(-d*5.5); fade = (1-d/life)**1.6*min(1, d*18)
    for vx, vy, s, ph in P:
        r = (9+34*sp*s)*amp; x = (cx+vx*sp*330*amp)/4; y = (cy-(vy*sp*150+30*d)*amp)/4+4*math.sin(ph); a += .62*np.exp(-((X-x)**2+((Y-y)*1.35)**2)/(2*(r*.62)**2))
    n = np.roll(NZ, (-int(d*26), int(d*9)), (0, 1)); a = (1-np.exp(-a*1.0))*np.clip(.25+1.25*n, 0, 1)*fade*.92; a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    lit = np.array([.70, .79, .87], 'f4')*(1.0+.06*(cy-yy[..., None])/200).clip(.85, 1.1); return img*(1-a)+lit*a
F = lambda s: ImageFont.truetype('font.ttf', s)
def text(s, size, fill, y, stroke=9, rot=0):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size); x = W/2; sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).text((x, y+8), s, font=f, anchor='mm', fill=(20, 10, 20, 150), stroke_width=stroke, stroke_fill=(20, 10, 20, 150))
    d.text((x, y), s, font=f, anchor='mm', fill=fill, stroke_width=stroke, stroke_fill=(36, 22, 30, 255)); s2 = cv2.GaussianBlur(np.array(sh), (0, 0), 9); im = Image.alpha_composite(Image.fromarray(s2), im); return np.array(im).astype('f4')[..., [2, 1, 0, 3]]/255
CY = 250; CAP = []
grp = [([0], 'Oh, good.'), ([2], 'A new problem.'), ([3], 'Is this hell?'), ([4], 'Nope!'), ([5], "It's Ohio!"), ([6], 'Huh.'), ([7], "That wasn't a no.")]
for (ix, s) in grp:
    f, a, b, t0, who, _ = VO[ix[0]]; e = t0+(b-a)
    if ix[0] == 0: e = VO[1][3]+.64
    CAP.append((t0-.03, e+.12, text(s, 92 if who == 'M' else 104, (255, 250, 240, 255) if who == 'M' else (255, 206, 84, 255), CY)))
CAP[0] = (CAP[0][0], 2.0, CAP[0][2]); CAP[3] = (CAP[3][0], CAP[4][0], CAP[3][2])
CAP[2] = (CAP[2][0], CUT["B"][1]-.02, CAP[2][2])  # never hang over the cut to Walter
title = text('Dear Ohio', 168, (255, 244, 220, 255), 1110, 11); TT = SOCKLAND+.50
def over(img, spr, sc, al, cy):
    if al <= 0: return img
    M = np.float32([[sc, 0, W/2*(1-sc)], [0, sc, cy*(1-sc)]]); s = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR); a = s[..., 3:]*al; return img*(1-a)+s[..., :3]*a
def pop(d): return 1-.45*math.exp(-d*19)*math.cos(d*24) if d >= 0 else 0
def frame(f):
    t = f/FPS; im = cv2.imread(f'{D}/f{f:04d}.png').astype('f4')/255; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    im = im+.38*(im-cv2.GaussianBlur(im, (0, 0), 1.5)); im = im.clip(0, 1); night = t < CUT['B'][0]
    if t >= CUT['B'][0] and t < CUT['C'][0]: im = dust(im, t, LAND, 545, 1490, 1.35, 1.9)
    if t >= SOCKLAND: im = dust(im, t, SOCKLAND, 675, 1590, .40, .8)
    l = im@np.array([.114, .587, .299], 'f4'); l = l[..., None]; sat = 1.08 if night else 1.15; im = l+(im-l)*sat
    k = .10 if night else .17; im = im.clip(0, 1); im = im*(1-k)+(im*im*(3-2*im))*k*1.0
    if not night: im = im*1.05*np.array([1.035, 1.005, .985], 'f4')
    else: im = im**.93
    s = cv2.resize(im, (W//4, H//4), interpolation=cv2.INTER_AREA); s = np.clip(s-.70, 0, 1); s = cv2.GaussianBlur(s, (0, 0), 7)+.7*cv2.GaussianBlur(s, (0, 0), 24); im = im+cv2.resize(s, (W, H))*(.55 if night else .28); im = im*vig
    fl = smooth((t-3.24)/.25) if night else math.exp(-(t-CUT['B'][0])*7.5) if t < 4.2 else 0       # galaxy light burst into daylight
    if fl > .004:
        r = np.hypot(xx-W/2, (yy-H*.49))/H; g = np.exp(-(r/(.05+.75*fl))**2)[..., None] if night else 1; im = im*(1-fl*g*.9)+np.array([1.0, .93, .97], 'f4')*fl*g
    im = im+cv2.resize(np.roll(G[f % 5], (f*37 % 200, f*91 % 200), (0, 1)), (W, H))[..., None]*.0085
    for a, b, spr in CAP:
        if a <= t < b: im = over(im, spr, pop(t-a), min(1, (t-a)*18+.35)*min(1, (b-t)*14), CY)
    if t >= TT: d = t-TT; im = over(im, title, pop(d), min(1, d*14+.3), 1110)
    if END-t < .10: im = im*max(0, (END-t)/.10)**.6*1.0
    return (im.clip(0, 1)*255+.5).astype('u1')
if len(sys.argv) > 3:
    A = [cv2.resize(frame(int(x)), (540, 960), interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack(A)); sys.exit()
from multiprocessing import Pool
if __name__ == '__main__':
    p = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i mix.wav -c:v libx264 -preset slow -crf 18 -maxrate 9M -bufsize 18M -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest {sys.argv[2]}', shell=True, stdin=subprocess.PIPE)
    with Pool(4) as q:
        for im in q.imap(frame, range(N), chunksize=4): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
