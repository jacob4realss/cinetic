"""2.5D puppet renderer: turns still key art into moving shots.
All rig coordinates are in source-art pixels (941 x 1679)."""
import cv2, numpy as np, soundfile as sf, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SW, SH, K = 1080, 1920, 60, 941, 1679, 3
rad = np.deg2rad
def ease(t): t = np.clip(t, 0, 1); return t*t*t*(t*(6*t-15)+10)
def seg(t, a, b): return ease((t-a)/(b-a))
def spring(t, f=2.2, d=5): return 0 if t < 0 else 1-np.exp(-d*t)*np.cos(2*np.pi*f*t)
def wob(t, s, f=1.0): return (np.sin(t*f*1.7+s)+.6*np.sin(t*f*2.9+s*2.3)+.35*np.sin(t*f*5.3+s*.7))/1.95

# ---------- timeline ----------
VO = {  # clip: (file, start, speaker, caption)
 'n1': ('n1_bm_george', .10, 'N', None), 'm1': ('m1_am_puck', 3.24, 'M', None),
 'n2': ('n2_bm_george', 4.50, 'N', None), 'm2': ('m2_am_puck', 6.52, 'M', None),
 'm3': ('m3_am_puck', 8.42, 'M', None), 'w1': ('w1_af_sky', 9.22, 'W', None), 'm4': ('m4_am_puck', 10.12, 'M', None)}
S1, S2, S3, S4, END = 0, 4.44, 6.42, 8.22, 11.3
CAP = [(.10, 1.02, 'N', 'This is Milo.'), (1.12, 3.16, 'N', 'He is being arrested\nby a horse.'),
 (3.24, 4.42, 'M', "We've both said things."), (4.50, 6.40, 'N', 'Yesterday,\nhe was on a couch.'),
 (6.52, 7.62, 'M', 'Oh, good.\nA new problem.'), (8.42, 9.16, 'M', 'Is this hell?'),
 (9.22, 10.06, 'W', "It's Ohio!"), (10.12, 11.3, 'M', "That wasn't a no.")]
def envelope(name):
    a, sr = sf.read(f'vo/{VO[name][0]}.wav'); n = sr//FPS
    e = np.array([np.sqrt(np.mean(a[i*n:(i+1)*n]**2)) for i in range(len(a)//n)]); e /= np.percentile(e, 95)
    g = np.exp(-.5*(np.arange(-4, 5)/1.7)**2); return np.clip(np.convolve(e, g/g.sum(), 'same'), 0, 1.1)
ENV = {k: envelope(k) for k in ('m1', 'm2', 'm3', 'w1', 'm4')}
def talk(t, *names):
    v = 0
    for n in names:
        i = int((t-VO[n][1])*FPS)
        if 0 <= i < len(ENV[n]): v = max(v, ENV[n][i])
    return v
def blink(t, *times):
    k = 0
    for b in times:
        d = t-b
        if 0 <= d < .30: k = max(k, ease(d/.08) if d < .08 else 1 if d < .12 else 1-ease((d-.12)/.18))
    return k

# ---------- warps (backward maps on X,Y in art space) ----------
def spin_about(X, Y, cx, cy, deg, sx, sy, px=None, py=None, tx=0, ty=0):
    """Soft rigid handle: centre/size of influence, rotation about pivot, translation."""
    px, py = (cx if px is None else px), (cy if py is None else py)
    r2 = ((X-cx)/sx)**2+((Y-cy)/sy)**2; w = np.exp(-r2**1.5)
    a = rad(-deg)*w; c, s = np.cos(a), np.sin(a); dx, dy = X-px-tx*w, Y-py-ty*w
    return px+c*dx-s*dy, py+s*dx+c*dy
def roi(X, Y, x0, y0, x1, y1):
    m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    if not m.any(): return None
    r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]; return slice(r[0], r[-1]+1), slice(c[0], c[-1]+1)
def lid(X, Y, shade, e, k):
    if k < .01: return
    cx, cy, a, hu, hl, th, m = e; R = roi(X, Y, cx-a-m-9, cy-a-m-hu, cx+a+m+9, cy+a+hl)
    if R is None: return
    x, y = X[R], Y[R]; c, s = np.cos(rad(th)), np.sin(rad(th))
    u, v = c*(x-cx)+s*(y-cy), -s*(x-cx)+c*(y-cy)
    q = np.sqrt(np.clip(1-(u/a)**2, 0, 1)); side = np.clip((1-abs(u/a))*6, 0, 1)
    top, bot = -hu*q, hl*q; b = top-m; edge = top+(bot-top)*k*side
    cover = (v > b) & (v < edge) & (abs(u) < a)
    nv = np.where(cover, b+(v-b)*(top-b-1.5)/(edge-b+1e-3), v)
    X[R] = cx+c*u-s*nv; Y[R] = cy+s*u+c*nv
    line = np.exp(-((v-edge)/(1.1+.035*a))**2)*side*(abs(u) < a)
    form = np.where(cover, .10*np.clip((v-top)/(hu+hl), 0, 1), 0)
    shade[R] *= 1-np.clip(line*.62*min(1, k*3)+form, 0, .85)
def jaw(X, Y, paint, m, gap):
    """Open a closed mouth along a curve: (cx,cy,half width,angle,bow,falloff)."""
    if gap < .3: return
    cx, cy, a, th, bow, L = m; R = roi(X, Y, cx-a*2, cy-a*1.5, cx+a*2, cy+a*3+L)
    if R is None: return
    x, y = X[R], Y[R]; c, s = np.cos(rad(th)), np.sin(rad(th))
    u, v = c*(x-cx)+s*(y-cy), -s*(x-cx)+c*(y-cy); n = u/a
    line = bow*(1-n**2); g = gap*np.clip(1-n**2, 0, 1)**.8; wide = gap*np.exp(-(n/1.25)**4)
    d = v-line; up = .22*g
    nv = np.where(d > g-up, v-(wide-.22*wide)*np.exp(-np.clip(d-g+up, 0, None)/L), v)
    inside = np.clip((d+up)*1.2, 0, 1)*np.clip((g-up-d)*1.2, 0, 1)*(abs(n) < 1)
    nv = np.where(d < -up, v+.22*wide*np.exp(-np.clip(-up-d, 0, None)/(L*.35)), nv)
    X[R] = cx+c*u-s*nv; Y[R] = cy+s*u+c*nv
    p = np.clip((d+up)/(g+1e-3), 0, 1)
    teeth = np.clip((.36-p)*14, 0, 1)*np.clip((.86-abs(n))*8, 0, 1); tongue = np.clip((p-.68)*6, 0, 1)
    col = np.array([18, 14, 38.])*(1-tongue[..., None])+np.array([62, 58, 140.])*tongue[..., None]
    col = col*(1-teeth[..., None])+np.array([186, 212, 226.])*teeth[..., None]
    paint.append((R, inside[..., None], col))
def lips(X, Y, m, s):
    """Scale an already open mouth: upper lip fixed, lower lip travels."""
    cx, cy, a, th, bow, h, L = m; R = roi(X, Y, cx-a*2, cy-a*1.6, cx+a*2, cy+a*1.6+h+L*2)
    if R is None: return
    x, y = X[R], Y[R]; c, si = np.cos(rad(th)), np.sin(rad(th))
    u, v = c*(x-cx)+si*(y-cy), -si*(x-cx)+c*(y-cy); n = np.clip(u/a, -1.6, 1.6)
    U = bow*np.clip(1-n**2, -.4, 1); hh = h*np.exp(-(n/.95)**4); d = v-U
    nv = np.where(d <= 0, v, np.where(d < hh*s, U+d/s, v+(1-s)*hh*np.exp(-np.clip(d-hh*s, 0, None)/L)))
    X[R] = cx+c*u-si*nv; Y[R] = cy+si*u+c*nv
def swirl(X, Y, cx, cy, rx, ry, ang, sh):
    R = roi(X, Y, cx-rx*1.3, cy-ry*1.3, cx+rx*1.3, cy+ry*1.3)
    if R is None: return
    u, v = (X[R]-cx)/rx, (Y[R]-cy)/ry; r = np.hypot(u, v); w = np.clip((.97-r)*9, 0, 1)
    c, s = np.cos(ang), np.sin(ang); nu, nv = c*u-s*v, s*u+c*v
    sh[R] *= 1-.86*np.exp(-((r-.97)/np.where(r < .97, .13, .055))**2)
    X[R] = np.where(r < .97, cx+rx*(u+(nu-u)*(w > .5)), X[R]); Y[R] = np.where(r < .97, cy+ry*(v+(nv-v)*(w > .5)), Y[R])

# ---------- particles / light ----------
RNG = np.random.RandomState(4)
MOTE = RNG.rand(70, 6); STAR = RNG.rand(90, 6); GSTAR = RNG.rand(260, 6)
def dot(img, x, y, r, col, a):
    R = int(r*3)+2; x0, y0 = int(x)-R, int(y)-R
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0+2*R, W), min(y0+2*R, H)
    if xa >= xb or ya >= yb or a < .01: return
    g = np.exp(-((np.arange(xa, xb)-x)[None]**2+(np.arange(ya, yb)-y)[:, None]**2)/(r*r))
    img[ya:yb, xa:xb] += g[..., None]*np.array(col, 'f4')*a
def motes(img, t, col, amt, z):
    for a, b, c, d, e, f in MOTE:
        s = .4+c*1.3; x = ((a+t*.018*s+.012*np.sin(t*1.3+d*9))%1)*W*1.1-50; y = ((b-t*.022*s+.01*np.sin(t+e*9))%1)*H
        dot(img, x, y, (1.3+c*c*7)*z, col, amt*(.35+.65*np.sin(t*(1+f*2)+d*20)**2)*(1-.75*c))
yy, xx = np.mgrid[0:H, 0:W].astype('f4')
VIG = 1-.34*np.clip((((xx-W/2)/(W*.62))**2+((yy-H*.47)/(H*.60))**2)-.45, 0, 1)
def galaxy(t, zoom):
    n = 540; y, x = np.mgrid[0:960, 0:540].astype('f4'); x = (x-270)/480/zoom; y = (y-480)/480/zoom*1.25
    r = np.hypot(x, y)+1e-4; th = np.arctan2(y, x)+t*2.6
    arm = .5+.5*np.cos(2*th-5.2*np.log(r)); arm = arm**2.2; core = np.exp(-(r/.13)**1.4); fall = np.exp(-(r/.62)**2)
    n1 = .5+.5*np.sin(th*7+r*31)*np.sin(r*47-th*3)
    v, te, go = np.array([210, 70, 150.]), np.array([225, 190, 60.]), np.array([90, 190, 255.])
    mix = np.clip(r*1.7, 0, 1)[..., None]
    im = (go*(1-mix)+v*mix)*(arm*fall*(.65+.5*n1))[..., None]*1.25+te*((1-arm)*fall*.33)[..., None]+np.array([200, 235, 255.])*core[..., None]*1.4
    im = cv2.resize(im.astype('f4'), (W, H), interpolation=cv2.INTER_CUBIC)
    for A, B, c, d, e, f in GSTAR:
        rr = .05+A*1.5; an = B*6.283+t*(1.1+.8/(rr+.3)); q = rr*zoom*960
        dot(im, W/2+q*np.cos(an), H/2+q*np.sin(an)/1.25, 1.6+5*c**4, ((255, 225, 190), (240, 170, 250), (170, 220, 255))[int(d*3)], .5+.6*e)
    return im

# ---------- captions ----------
def font(sz):
    f = ImageFont.truetype('fonts/f.ttf', sz)
    try: f.set_variation_by_axes([100, 650])
    except Exception: pass
    return f
COL = {'N': (255, 255, 255), 'M': (255, 205, 66), 'W': (150, 222, 255)}
_cap = {}
def caption(img, t):
    for a, b, who, s in CAP:
        if a-.02 <= t < b:
            if s not in _cap:
                im = Image.new('RGBA', (W, 300)); d = ImageDraw.Draw(im); f = font(76)
                d.multiline_text((W/2+0, 154), s, font=f, anchor='mm', align='center', fill=(0, 0, 0, 150), stroke_width=12, stroke_fill=(0, 0, 0, 150), spacing=8)
                sh = cv2.GaussianBlur(np.array(im), (0, 0), 7); im = Image.fromarray(sh); d = ImageDraw.Draw(im)
                d.multiline_text((W/2, 150), s, font=f, anchor='mm', align='center', fill=COL[who]+(255,), stroke_width=5, stroke_fill=(24, 16, 12, 255), spacing=8)
                _cap[s] = np.array(im).astype('f4')
            c = _cap[s]; p = min(1, (t-a+.02)/.16); sc = .86+.14*spring(t-a+.02, 2.6, 13)
            M = np.float32([[sc, 0, W/2*(1-sc)], [0, sc, 150*(1-sc)]]); c = cv2.warpAffine(c, M, (W, 300))
            y0 = 1345; al = c[..., 3:]/255*min(1, p*1.5); img[y0:y0+300] = img[y0:y0+300]*(1-al)+c[..., 2::-1]*al

# ---------- shots ----------
EYE = {'h1': (336, 361, 21, 11, 12, -23, 13), 'h2': (402, 338, 21, 10, 11, -17, 13),
 'hh1': (624, 181, 24, 17, 14, 18, 9), 'hh2': (757, 229, 24, 15, 19, 14, 9),
 'c1': (437, 275, 17, 10, 11, 0, 8), 'c2': (491, 274, 17, 10, 11, 3, 8),
 'g1': (357, 847, 84, 74, 66, -20, 26), 'g2': (608, 756, 72, 60, 58, 6, 22),
 's1': (229, 544, 21, 17, 17, -24, 7), 's2': (282, 513, 17, 15, 16, -10, 7),
 'w1': (733, 784, 19, 14, 15, 14, 7), 'w2': (798, 799, 22, 14, 16, 14, 7)}
_art = {}
def art(n):
    if n not in _art:
        d = cv2.imread(f'depth/{n}.png', -1).astype('f4')/65535
        d = cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9))), (0, 0), 7); _art.clear(); _art[n] = (cv2.imread(f'hi/{n}.png'), d)
    return _art[n]
def cam(n, cx, cy, z, roll=0, px=0, py=0):
    """Framing plus depth parallax: near pixels slide more than far ones."""
    q = SW/W/z; hw, hh = W*q/2, H*q/2; cx = np.clip(cx, hw, SW-hw); cy = np.clip(cy, hh, SH-hh)
    a = rad(roll); c, s = np.cos(a), np.sin(a); dx, dy = (xx-W/2)*q, (yy-H/2)*q
    X, Y = cx+c*dx-s*dy, cy+s*dx+c*dy; D = art(n)[1]
    for _ in range(2):
        d = cv2.remap(D, X.astype('f4') if _ == 0 else X2, Y.astype('f4') if _ == 0 else Y2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)-.5
        X2, Y2 = (X-px*d).astype('f4'), (Y-py*d).astype('f4')
    return X2, Y2
def sample(n, X, Y, shade, paint):
    im = cv2.remap(art(n)[0], (X*K+1).astype('f4'), (Y*K+1).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype('f4')
    im *= shade[..., None]
    for R, a, col in paint: im[R] = im[R]*(1-a)+col*a
    return im
def shot1(t):
    pull = seg(t, 1.72, 2.42); z = 2.75*(1.045/2.75)**pull*(1+.05*seg(t, 0, 1.7)*(1-pull)+.04*seg(t, 2.4, 4.6)*pull)
    cx = 372+(470-372)*pull; cy = 400+(790-400)*pull-20*seg(t, 2.6, 4.4)
    X, Y = cam('horse', cx, cy, z, .5*wob(t, 1, .5), 26*np.sin(t*.8-1.4), 5*wob(t, 3, .7))
    tug = spring(t-.75, 2.4, 5)*np.exp(-max(0, t-.75)*1.6)+.9*spring(t-2.5, 2.4, 5)*np.exp(-max(0, t-2.5)*1.3)+.12*np.sin(t*2)
    yes = talk(t, 'm1')
    X, Y = spin_about(X, Y, 690, 230, 2.6*tug+.8*wob(t, 5), 230, 300, 760, 560, 0, -4*tug)
    X, Y = spin_about(X, Y, 880, 95, 9*np.exp(-((t-3.0)/.09)**2)-7*np.exp(-((t-3.2)/.09)**2), 45, 60, 845, 160)
    X, Y = spin_about(X, Y, 540, 480, 0, 95, 110, tx=5*tug, ty=-9*tug)
    X, Y = spin_about(X, Y, 450, 720, 0, 260, 300, tx=2.5*tug, ty=-3.5*tug-1.6*np.sin(t*2.6))
    X, Y = spin_about(X, Y, 128, 655, 3.2*wob(t, 2, 1.5)+3*tug, 85, 105, 180, 770)
    X, Y = spin_about(X, Y, 785, 635, -3.2*wob(t, 7, 1.5)-3*tug, 85, 105, 745, 735)
    X, Y = spin_about(X, Y, 350, 330, 1.8*wob(t, 4, .8)-2.6*tug+3.5*seg(t, 3.1, 3.35)*(1-.4*seg(t, 4, 4.4)), 150, 160, 410, 480, ty=-1.5*yes)
    sh = np.ones((H, W), 'f4'); P = []
    k = blink(t, .62, 2.62, 3.12, 4.2);
    lid(X, Y, sh, EYE['h1'], max(k, .10*yes)); lid(X, Y, sh, EYE['h2'], max(k, .10*yes))
    kh = max(blink(t, 2.95), .42*seg(t, 3.3, 3.5)); lid(X, Y, sh, EYE['hh1'], kh); lid(X, Y, sh, EYE['hh2'], kh)
    jaw(X, Y, P, (399, 415, 28, -30, 4.5, 17), 13*yes)
    im = sample('horse', X, Y, sh, P); motes(im, t, (95, 175, 235), .55, 1.2); return im
def shot2(t):
    p = seg(t, S2-.7, S3+.9); z = 1.07+.62*p; l = 1+.035*wob(t, 2, 3.1)
    X, Y = cam('couch', 470, 760-330*p, z, -3+5*p, 22*np.sin(t*1.1), 16*np.cos(t*.9))
    br = np.sin((t-S2)*3.0)
    X, Y = spin_about(X, Y, 460, 510, 0, 130, 120, ty=-3.2*br)
    X, Y = spin_about(X, Y, 465, 290, -4+7*seg(t, 5.1, 5.7), 105, 120, 465, 390, ty=-1.2*br)
    X, Y = spin_about(X, Y, 545, 1070, 9*np.exp(-((t-5.35)/.10)**2)-7*np.exp(-((t-5.6)/.10)**2), 65, 65, 530, 1025)
    sh = np.ones((H, W), 'f4'); k = max(blink(t, 4.85, 5.95), .26)
    lid(X, Y, sh, EYE['c1'], k); lid(X, Y, sh, EYE['c2'], k)
    im = sample('couch', X, Y, sh, []); g = np.exp(-((X-60)**2+(Y-120)**2)/420**2)
    im *= (1.06+(l-1)*g*2.2)[..., None]; motes(im, t, (70, 130, 190), .28, 1); return im
def shot3(t):
    u = t-S3; dive = np.clip((t-7.62)/(S4-7.62), 0, 1); zz = 1.07*(1+.10*seg(u, 0, 1.3))*np.exp(3.1*dive**2.2); pd = ease(min(1, dive*2.2))
    cx, cy = 470+(372-470)*pd, 800+(838-800)*pd
    X, Y = cam('galaxy', cx, cy, zz, 2.2*np.sin(t*1.3)+26*dive**2, 24*np.sin(t*1.5)*(1-pd), 14*np.cos(t*1.2)*(1-pd))
    v = talk(t, 'm2')
    X, Y = spin_about(X, Y, 480, 850, 1.5*wob(t, 3, 1.1)-2.2*v, 520, 560, 560, 1350)
    X, Y = spin_about(X, Y, 320, 740, 0, 110, 70, ty=-13*spring(u-.12, 2.5, 6)-4*v)   # brow pops
    X, Y = spin_about(X, Y, 565, 640, 0, 130, 60, ty=-9*spring(u-.2, 2.5, 6)-3*v)
    sm = np.clip((330-Y)/90, 0, 1)
    if sm.any(): X, Y = X+sm*(9*np.sin(Y*.021+t*4.2)+5*np.sin(Y*.05-X*.02+t*6)), Y+sm*6*np.sin(X*.03+t*3)
    sh = np.ones((H, W), 'f4'); k = max(blink(t, 6.72), .95*(1-ease(u/.16)))
    a = 1.5*u+7*max(0, u-.5)**1.5
    lid(X, Y, sh, EYE['g1'], k); lid(X, Y, sh, EYE['g2'], k)
    swirl(X, Y, 371, 837, 58, 43, a, sh); swirl(X, Y, 607, 756, 55, 39, a, sh)
    lips(X, Y, (592, 1040, 92, -20, -34, 47, 70), .38+.95*v)
    im = sample('galaxy', X, Y, sh, []); gl = .5+.5*np.sin(t*7)
    for ex, ey in ((390, 900), (640, 815)):
        im += (np.exp(-((X-ex)**2+(Y-ey)**2)/150**2)*(10+20*gl*(1-k)))[..., None]*np.array([1.5, .55, 1.1])
    q = SW/W/zz
    for A, B, c, d, e, f in STAR:
        y = 520-((B+u*(.10+.16*c))%1)*600; x = 200+A*560+18*np.sin(t*2+d*9)
        dot(im, (x-cx)/q+W/2, (y-cy)/q+H/2, 1.5+4*c*c, ((255, 205, 120), (235, 120, 220), (120, 205, 255))[int(f*3)], .85*np.sin(t*(3+4*e)+d*9)**2*np.clip((520-y)/160, 0, 1))
    if dive > .38:
        m = ease((dive-.38)/.36); im = im*(1-m)+galaxy(t, .35+2.6*dive**3)*m
    im += 255*ease((dive-.80)/.20)*np.array([.96, .98, 1.]); return im
def shot4(t):
    u = t-S4; hit = np.exp(-u*7); push = seg(t, S4, END); w = talk(t, 'w1'); m = talk(t, 'm3', 'm4')
    a, b = seg(t, 9.02, 9.34), seg(t, 9.96, 10.24)
    z = 1.42+.40*a-.02*b+.05*push; cx = 330+(700-330)*a+(270-700)*b; cy = 560+(800-560)*a+(560-800)*b
    X, Y = cam('street', cx, cy+34*hit*np.sin(u*46), z, 2.4*hit*np.sin(u*39)+.5*wob(t, 6, .6), 24*np.sin(t*1.0+1.2), 6*wob(t, 2))
    tug = np.exp(-max(0, u-.05)*2.2)*np.cos(u*13)+.8*np.exp(-max(0, t-10.0)*2.5)*np.sin(max(0, t-10.0)*14)
    X, Y = spin_about(X, Y, 385, 230, 2.0*tug+.9*wob(t, 5), 190, 260, 230, 560, 0, -4*tug)
    X, Y = spin_about(X, Y, 385, 470, 0, 80, 100, tx=2*tug, ty=-7*tug)
    X, Y = spin_about(X, Y, 135, 825, 4*wob(t, 1, 1.8), 75, 85, 190, 890); X, Y = spin_about(X, Y, 400, 790, -4*wob(t, 9, 1.8), 75, 85, 440, 850)
    X, Y = spin_about(X, Y, 255, 530, 2.0*wob(t, 4, 1)-3*seg(t, 9.2, 9.4)+4.5*b, 135, 150, 280, 640, ty=-2*m-2*tug)
    X, Y = spin_about(X, Y, 790, 790, 2.0*wob(t, 8, 1.1)-4.5*spring(t-9.2, 2.2, 6)*(1-b), 135, 150, 770, 915, ty=-3*w)
    X, Y = spin_about(X, Y, 675, 900, 3*wob(t, 3, 1.4), 85, 80, 650, 980)
    sh = np.ones((H, W), 'f4'); P = []
    k = max(blink(t, 8.36, 9.5, 10.04), .45*seg(t, 10.10, 10.3)); kw = blink(t, 8.8, 9.98)
    lid(X, Y, sh, EYE['s1'], k); lid(X, Y, sh, EYE['s2'], k); lid(X, Y, sh, EYE['w1'], kw); lid(X, Y, sh, EYE['w2'], kw)
    jaw(X, Y, P, (286, 580, 29, -32, 0, 20), 13*m)
    lips(X, Y, (752, 838, 36, 9, 6, 15, 20), .55+.85*w if t > 9.15 else .75+.25*np.sin(t*9))
    im = sample('street', X, Y, sh, P); motes(im, t, (95, 175, 235), .6, 1.2)
    im += 255*(1-ease(u/.30)); return im
def frame(t):
    t0 = t
    im = shot1(t) if t < S2 else shot2(t) if t < S3 else shot3(t) if t < S4 else shot4(t)
    im = im*VIG[..., None]; caption(im, t0); return np.clip(im, 0, 255).astype('u1')
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for s in sys.argv[2:]: cv2.imwrite(f'qa/f_{float(s):05.2f}.png', frame(float(s)))
    else:
        i, n = int(sys.argv[2]), int(sys.argv[3]); N = round(END*FPS); a, b = (N*i//n, N*(i+1)//n) if len(sys.argv) < 6 else (int(sys.argv[4]), int(sys.argv[5])); cv2.setNumThreads(1)
        p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 14 -threads 1 -pix_fmt yuv420p qa/part{i}.mp4'.split(), stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close(); p.wait()
