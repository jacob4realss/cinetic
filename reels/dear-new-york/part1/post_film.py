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
CY = 1440; CAP = []; HOT = (255, 214, 64, 255); COLD = (255, 252, 246, 255); LEAD = .045
WEAK = {'the', 'a', 'an', 'to', 'by', 'his', 'my', 'your', 'of', 'i', 'and', 'with', 'it', 'what', 'he', 'was', 'you', 'in', 'got', "that's", 'most', 'no', "what's"}
def chunks(i):
    """Phrases of at most 22 letters: break at pauses and commas first, never strand a small word, keep the parts even."""
    w = C[i]['text'].replace('...', '.').split(); T = ALIGN[i]['words']; n = len(w); best = {n: (0, [])}
    for p in range(n-1, -1, -1):
        o = []
        for q in range(p+1, n+1):
            s = ' '.join(w[p:q])
            if len(s) > 22 and q > p+1: break
            if q < n: gap = T[q][0]-T[q-1][1]; c = 0 if w[q-1][-1] in '.?!' else 1 if w[q-1][-1] == ',' or gap > .30 else 4+(6 if w[q-1].lower() in WEAK else 0)
            else: c = 0
            inner = sum(9 for k in range(p, q-1) if w[k][-1] in '.?!' or T[k+1][0]-T[k][1] > .45)      # a new sentence gets its own caption
            o.append((c+inner+((18-len(s))/9)**2*.6+best[q][0], [(p, q)]+best[q][1]))
        best[p] = min(o)
    return [(w[p:q], T[p:q]) for p, q in best[0][1]]
def capsprite(ws, hot):
    f = F(88); g = f.getlength(' '); L_ = [f.getlength(x) for x in ws]; x = W/2-(sum(L_)+g*(len(ws)-1))/2; im = Image.new('RGBA', (W, H)); sh = im.copy(); d = ImageDraw.Draw(im); e = ImageDraw.Draw(sh)
    assert sum(L_)+g*(len(ws)-1) < W-60, ws
    for k, z in enumerate(ws):
        e.text((x, CY+8), z, font=f, anchor='lm', fill=(20, 10, 20, 150), stroke_width=10, stroke_fill=(20, 10, 20, 150)); d.text((x, CY), z, font=f, anchor='lm', fill=HOT if k == hot else COLD, stroke_width=10, stroke_fill=(36, 22, 30, 255)); x += L_[k]+g
    return np.array(Image.alpha_composite(Image.fromarray(cv2.GaussianBlur(np.array(sh), (0, 0), 9)), im)).astype('f4')[..., [2, 1, 0, 3]]/255
_l = []
for i, (n, _, t0) in LINES.items():
    if i not in C: print('MISSING VOICE', i); continue
    for ws, T in chunks(i): _l.append((t0+T[0][0]-LEAD, t0+T[-1][1]+.30, ws, [t0+x[0]-LEAD for x in T]))
_l.sort(key=lambda q: q[0])
for k, (a, b, ws, on) in enumerate(_l):
    if k+1 < len(_l): b = min(b, _l[k+1][0])
    CAP.append((a, b, on, [capsprite(ws, h) for h in range(len(ws))], ws))
F0, F1 = [int(x) for x in os.environ.get('PART', f'0,{N}').split(',')]
title = text('Dear New York', 142, (255, 244, 220, 255), 330, 11); TT = LINES['102'][2]+d('102')+.55; TE = SHOTS['1a'][1]
en_ = lambda n: SHOTS[n][0]/FPS+SHOTS[n][1]
NIGHT = [(SHOTS[x][0]/FPS, en_(y)) for x, y in (('2a', '3d'), ('5a', '5a'), ('6a', '6g'))]
PART2 = text('To be continued...', 118, (255, 244, 220, 255), 900, 10)
def over(img, spr, sc, al, cy):
    if al <= 0: return img
    M = np.float32([[sc, 0, W/2*(1-sc)], [0, sc, cy*(1-sc)]]); s = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR); a = s[..., 3:]*al; return img*(1-a)+s[..., :3]*a
def pop(d): return 1-.16*math.exp(-d*24)*math.cos(d*24) if d >= 0 else 0
def frame(f):
    t = f/FPS
    if SRC[f] is None:
        im = np.zeros((H, W, 3), 'f4')
        for a, b, on, sp, _ in CAP:
            if a <= t+1e-6 < b: im = over(im, sp[max(0, sum(t+1e-6 >= x for x in on)-1)], pop(t-a), 1, CY)
        if t >= CARD: im = over(im, PART2, pop(t-CARD), min(1, (t-CARD)*14+.3), 900)
        return (im.clip(0, 1)*255+.5).astype('u1')
    im = cv2.imread(f'{D}/f{SRC[f]:04d}.png').astype('f4')/255; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = (im+.38*(im-cv2.GaussianBlur(im, (0, 0), 1.5))).clip(0, 1); night = any(a <= t+1e-6 < b for a, b in NIGHT)
    l = (im@np.array([.114, .587, .299], 'f4'))[..., None]; im = l+(im-l)*(1.08 if night else 1.13); k = .10 if night else .15; im = im.clip(0, 1); im = im*(1-k)+(im*im*(3-2*im))*k; im = im**.90 if night else im**.90*1.04*np.array([1.02, 1.0, .985], 'f4')
    s = cv2.resize(im.clip(0, 1.2), (W//4, H//4), interpolation=cv2.INTER_AREA); s = np.clip(s-.72, 0, 1); s = cv2.GaussianBlur(s, (0, 0), 7)+.7*cv2.GaussianBlur(s, (0, 0), 24); im = (im+cv2.resize(s, (W, H))*(.45 if night else .22))*vig
    im = im+cv2.resize(np.roll(G[f % 5], (f*37 % 200, f*91 % 200), (0, 1)), (W, H))[..., None]*.0085
    for a, b, on, sp, _ in CAP:
        if a <= t+1e-6 < b: im = over(im, sp[max(0, sum(t+1e-6 >= x for x in on)-1)], pop(t-a), 1, CY)
    if TT <= t < TE: e = t-TT; im = over(im, title, pop(e), min(1, e*14+.3), 330)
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
