"""Finish: grade, glow, dust, light burst, captions, then encode with sound. usage: post_film.py frames_dir sound.wav out.mp4 [preview frame numbers...]"""
import cv2, sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from plan import *
W, H = 1080, 1920; N = TOTAL; D = sys.argv[1]; R = np.random.RandomState(4)
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); vig = 1-.26*np.clip(np.hypot((xx-W/2)/W*1.05, (yy-H/2)/H)*1.35-.35, 0, 1)**1.5; vig = vig[..., None]
G = [cv2.GaussianBlur(R.randn(H//2, W//2).astype('f4'), (0, 0), .8) for _ in range(5)]
F = lambda s: ImageFont.truetype('font.ttf', s)
def text(s, size, fill, y, stroke=9, rot=0):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size); x = W/2; sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).text((x, y+8), s, font=f, anchor='mm', fill=(20, 10, 20, 150), stroke_width=stroke, stroke_fill=(20, 10, 20, 150))
    d.text((x, y), s, font=f, anchor='mm', fill=fill, stroke_width=stroke, stroke_fill=(36, 22, 30, 255)); s2 = cv2.GaussianBlur(np.array(sh), (0, 0), 9); im = Image.alpha_composite(Image.fromarray(s2), im); return np.array(im).astype('f4')[..., [2, 1, 0, 3]]/255
CY = 1440; CAP = []; COL = dict(M=(255, 250, 240, 255), X=(255, 250, 240, 255), W=(255, 206, 84, 255), N=(196, 226, 255, 255), B=(255, 178, 150, 255), T=(178, 226, 178, 255), G=(240, 190, 235, 255))
def chunks(i):
    """Split a line into short captions at the pauses, never more than about 20 letters."""
    w = C[i]['text'].replace('...', '.').split(); T = C[i]['words']; out = []; cur = []
    for k, x in enumerate(w):
        cur.append(k); s = ' '.join(w[q] for q in cur); nx = w[k+1] if k+1 < len(w) else ''
        if k == len(w)-1 or x[-1] in '.?!' or (x[-1] == ',' and len(s) > 9) or len(s)+1+len(nx) > 21: out.append(cur); cur = []
    if len(out) > 1 and len(out[-1]) == 1 and len(w[out[-1][0]]) < 5 and w[out[-2][-1]][-1] not in '.?!,': out[-2:] = [out[-2][:-1], out[-2][-1:]+out[-1]]
    return [(' '.join(w[k] for k in c), T[c[0]][0], T[c[-1]][1]) for c in out if c]
for i, (n, _, t0) in LINES.items():
    if i not in C: print('MISSING VOICE', i); continue
    q = chunks(i); end = (SHOTS[n][0]/FPS+SHOTS[n][1])
    for k, (s, u, v) in enumerate(q): b = t0+q[k+1][1]-.02 if k+1 < len(q) and q[k+1][1]-v < .5 else t0+v+.22; CAP.append((t0+max(0, u)-.03, min(b, end-.02), text(s, 84, COL[C[i]['who']], CY)))
F0, F1 = [int(x) for x in os.environ.get('PART', f'0,{N}').split(',')]
title = text('Dear New York', 142, (255, 244, 220, 255), 330, 11); TT = LINES['102'][2]+d('102')+.55; TE = SHOTS['1a'][1]
en_ = lambda n: SHOTS[n][0]/FPS+SHOTS[n][1]
NIGHT = [(SHOTS['2a'][0]/FPS, en_('3d')), (SHOTS['5a'][0]/FPS, en_('5j')), (SHOTS['6a'][0]/FPS, en_('6o'))]
def over(img, spr, sc, al, cy):
    if al <= 0: return img
    M = np.float32([[sc, 0, W/2*(1-sc)], [0, sc, cy*(1-sc)]]); s = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR); a = s[..., 3:]*al; return img*(1-a)+s[..., :3]*a
def pop(d): return 1-.45*math.exp(-d*19)*math.cos(d*24) if d >= 0 else 0
def frame(f):
    t = f/FPS; im = cv2.imread(f'{D}/f{f:04d}.png').astype('f4')/255; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = (im+.38*(im-cv2.GaussianBlur(im, (0, 0), 1.5))).clip(0, 1); night = any(a <= t+1e-6 < b for a, b in NIGHT)
    l = (im@np.array([.114, .587, .299], 'f4'))[..., None]; im = l+(im-l)*(1.08 if night else 1.13); k = .10 if night else .15; im = im.clip(0, 1); im = im*(1-k)+(im*im*(3-2*im))*k; im = im**.90 if night else im**.90*1.04*np.array([1.02, 1.0, .985], 'f4')
    s = cv2.resize(im.clip(0, 1.2), (W//4, H//4), interpolation=cv2.INTER_AREA); s = np.clip(s-.72, 0, 1); s = cv2.GaussianBlur(s, (0, 0), 7)+.7*cv2.GaussianBlur(s, (0, 0), 24); im = (im+cv2.resize(s, (W, H))*(.45 if night else .22))*vig
    im = im+cv2.resize(np.roll(G[f % 5], (f*37 % 200, f*91 % 200), (0, 1)), (W, H))[..., None]*.0085
    for a, b, spr in CAP:
        if a <= t < b: im = over(im, spr, pop(t-a), min(1, (t-a)*18+.35)*min(1, (b-t)*14), CY)
    if TT <= t < TE: e = t-TT; im = over(im, title, pop(e), min(1, e*14+.3), 330)
    if N/FPS-t < .25: im = im*max(0, (N/FPS-t)/.25)**.8
    if t < .2: im = im*min(1, .35+t*3.3)
    return (im.clip(0, 1)*255+.5).astype('u1')
if len(sys.argv) > 4:
    A = [cv2.resize(frame(int(x)), (540, 960), interpolation=cv2.INTER_AREA) for x in sys.argv[4:]]; cv2.imwrite(sys.argv[3], np.hstack(A)); sys.exit()
from multiprocessing import Pool
if __name__ == '__main__':
    p = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i {sys.argv[2]} -c:v libx264 -preset slow -crf 18 -maxrate 9M -bufsize 18M -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest {sys.argv[3]}', shell=True, stdin=subprocess.PIPE)
    with Pool(4) as q:
        for im in q.imap(frame, range(F0, F1), chunksize=4): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
