"""Music, effects and voices for the whole film, made from scratch. usage: sound_film.py out.wav [last shot]"""
import numpy as np, soundfile as sf, sys, json, subprocess
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from plan import *
OUT = sys.argv[1]
SR = 48000; N = int(TOTAL/FPS*SR); R = np.random.RandomState(2)
def flt(x, k, f, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
def put(b, x, t, g=1, p=0):
    i = int(t*SR); x = x[:max(0, N-i)]; b[i:i+len(x), 0] += x*g*min(1, 1-p); b[i:i+len(x), 1] += x*g*min(1, 1+p)
T = lambda d: np.arange(int(d*SR))/SR
mid = lambda m: 440*2**((m-69)/12)
def pluck(f, d=.6, br=1):   # Karplus-Strong string (banjo / tack piano feel)
    n = int(SR/f); b = flt(np.r_[R.uniform(-1, 1, n), np.zeros(16)], 'lowpass', min(9000, 5200*br))[:n]; L = int(d*SR); y = np.zeros(L); y[:n] = b
    k = n
    while k < L: m = min(n, L-k); a = y[k-n:k-n+m]; c = np.r_[y[k-n-1] if k > n else 0, a[:-1]]; y[k:k+m] = .4975*(a+c); k += m
    return y*np.minimum(1, (d-T(d)[:L])*30)
def tuba(f, d=.32): t = T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.18*np.sin(6*np.pi*f*t))*np.minimum(1, t*70)*np.exp(-t*4)*np.minimum(1, (d-t)*25)
def clar(f, d):
    t = T(d); v = f*t+.0022*f/5.2*np.sin(2*np.pi*5.2*t)*np.minimum(1, t*4); return sum(np.sin(2*np.pi*h*v)*a for h, a in ((1, 1), (2, .05), (3, .38), (5, .16), (7, .06)))*np.minimum(1, t*45)*np.minimum(1, (d-t)*16)
def bell(f, d=2.2): t = T(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2.756*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*9))*np.exp(-t*2.2)*np.minimum(1, t*200)
def ir(d, dark):
    t = T(d); x = np.stack([flt(R.randn(len(t)), 'lowpass', dark) for _ in 'LR'], 1)*np.exp(-t*6.9/d)[:, None]; x[:int(.008*SR)] = 0; return x/np.sqrt((x**2).sum(0))
def wet(b, d, dark, g): h = ir(d, dark); return b+g*np.stack([fftconvolve(b[:, i], h[:, i])[:N] for i in (0, 1)], 1)
mus = np.zeros((N, 2)); fx = mus.copy(); amb = mus.copy(); tt = np.arange(N)/SR
def span(n): a, d_ = SHOTS[n]; return a/FPS, a/FPS+d_
def pad(notes, t0, t1, g):
    t = T(t1-t0); x = sum(np.sin(2*np.pi*mid(m)*t*(1+.0016*k)+m*k)*(1+.3*np.sin(2*np.pi*(.2+.05*k)*t+m)) for m in notes for k in (-1, 0, 1)); put(mus, x*np.minimum(1, t*1.6)*np.minimum(1, (t1-t0-t)*3), t0, g)
b = 60/116
def rag(t0, t1, start=0, g=1):
    P = [(43, (59, 62, 67)), (38, (57, 60, 66)), (43, (59, 62, 67)), (40, (60, 64, 67))]; mel = [71, 74, 79, None, 78, 74, 72, None, 71, 74, 76, 79, 76, None, 74, None]; i = 0; t = t0
    while t < t1-.12:
        k = i+start; r, c = P[(k//4) % 4]
        if k % 2 == 0: put(mus, tuba(mid(r if k % 4 == 0 else r-5)), t, .15*g)
        else: [put(mus, pluck(mid(m), .22), t+.008*j, .15*g, .25) for j, m in enumerate(c)]
        m = mel[k % 16]
        if m: put(mus, clar(mid(m), b*.46), t, .026*g, -.3); put(mus, pluck(mid(m), .35), t, .10*g, .3)
        i += 1; t += b/2
def blue(t0, t1, g=1):      # slow lonely guitar for the flat
    ch = [((45, 52, 60, 64), (72, 71)), ((41, 48, 57, 64), (69, None)), ((38, 50, 57, 65), (74, 72)), ((40, 52, 56, 62), (71, None))]; q = .92; i = 0; t = t0
    while t < t1-.5:
        c, m = ch[(i//4) % 4]; put(mus, pluck(mid(c[i % 4]), 1.5, .5), t, .20*g, -.15+.1*(i % 4))
        if i % 4 == 2 and m[0]: put(mus, pluck(mid(m[0]), 1.6, .8), t+q/2, .13*g, .25)
        if i % 4 == 3 and m[1]: put(mus, pluck(mid(m[1]), 1.6, .8), t, .12*g, .25)
        i += 1; t += q/2 if i % 2 else q/2
def noise(d_, lo, hi, o=2): return flt(R.randn(int(d_*SR)), 'bandpass', [lo, hi], o)
def thud(f=52, d=.5, k=10): t = T(d); return np.sin(2*np.pi*(f*t+55*(1-np.exp(-t*22))/22))*np.exp(-t*k)+.35*flt(R.randn(len(t)), 'lowpass', 1400)*np.exp(-t*26)
def hoof(f=420): t = T(.11); return (np.sin(2*np.pi*f*t)*np.exp(-t*55)+.6*np.sin(2*np.pi*f*1.9*t)*np.exp(-t*80)+.3*noise(.11, 800, 3000)*np.exp(-t*90))*np.minimum(1, t*1200)
def snort(d=.42): t = T(d); return noise(d, 220, 1700)*(.6+.4*np.sin(2*np.pi*31*t))*np.sin(np.pi*np.minimum(1, t/d))**.7
def horn(f=310): t = T(.34); v = f*(1+.02*np.sin(2*np.pi*22*t)); return sum(np.sin(2*np.pi*np.cumsum(v)/SR*h)*a for h, a in ((1, 1), (2, .7), (3, .5), (4, .35), (5, .2)))*np.minimum(1, t*50)*np.minimum(1, (.34-t)*18)
def city(t0, t1):
    i, j = int(t0*SR), int(t1*SR); n = j-i; e = np.minimum(1, np.minimum(np.arange(n)/SR*8, (n-np.arange(n))/SR*8)); amb[i:j] += np.stack([noise(n/SR+.001, 160, 1300)[:n], noise(n/SR+.001, 160, 1300)[:n]], 1)*.013*e[:, None]
    m = noise(n/SR+.001, 300, 900)[:n]*(1+.8*np.sin(2*np.pi*3.1*np.arange(n)/SR)*np.sin(2*np.pi*.7*np.arange(n)/SR)); amb[i:j] += (m*.008*e)[:, None]
def train(t0, d_, g=.05):
    t = T(d_); x = flt(R.randn(len(t)), 'lowpass', 190)*2.2+noise(d_+.001, 700, 2500)[:len(t)]*.12; c = sum(np.exp(-((t-k)/.018)**2) for k in np.arange(.2, d_, .42)) + .8*sum(np.exp(-((t-k-.13)/.018)**2) for k in np.arange(.2, d_, .42)); put(amb, (x*(.7+c*1.3))*np.sin(np.pi*t/d_), t0, g, -.2)
def room_tone(t0, t1): i, j = int(t0*SR), int(t1*SR); q = tt[i:j]; amb[i:j] += ((np.sin(2*np.pi*60*q)+.4*np.sin(2*np.pi*120*q)+.15*np.sin(2*np.pi*180*q))*.0042)[:, None]
# ---------------------------------------------------------------- scene 1
a, z = span('1a'); city(a, z); train(a+1.2, 5.2); rag(a+.0, LINES['102'][2]-.42, 0, .8); fin = LINES['102'][2]+d('102')+.55
for m, k in ((67, 0), (71, 0), (74, 0), (79, .02)): put(mus, pluck(mid(m), 1.2), fin+k, .20)
put(mus, tuba(mid(43), .6), fin, .22)
for i, x in enumerate(np.arange(a+.35, z-.2, .476)): put(fx, hoof(430 if i % 2 else 360), x, .16, .5); put(fx, hoof(390), x+.12, .08, .6)
put(fx, snort(), a+4.75, .15, .5); put(fx, horn(), a+2.55, .020, -.7); put(fx, horn(255), a+2.95, .018, -.7)
t = T(.5)
for x in np.arange(a+.6, z-.3, 1.19): put(fx, noise(.5, 500, 1500)[:len(t)]*np.sin(np.pi*t/.5)**2*(1+.6*np.sin(2*np.pi*46*t)), x, .020, .2)      # cloth creak
# ---------------------------------------------------------------- scene 2
a, z = span('2a')[0], span('2e')[1]; room_tone(a, z); pad((45, 52, 57), a, z, .0045); blue(a+.15, LINES['206'][2]-.35, .8); bz = LINES['201'][2]+d('201')*.72
for k in (0, .36): t = T(.26 if k == 0 else .16); put(fx, (np.sign(np.sin(2*np.pi*152*t))*.4+np.sin(2*np.pi*152*t))*np.minimum(1, t*80)*np.minimum(1, (t[-1]-t)*60), bz-.10+k, .085)
put(fx, bell(1318, .8), bz+.02, .055); put(fx, bell(1760, .9), bz+.11, .045); e_ = LINES['206'][2]+d('206')+.35; put(mus, pluck(mid(45), 1.6, .5), e_, .16); put(mus, pluck(mid(64), 1.6, .6), e_+.02, .10)
# ---------------------------------------------------------------- tools for the later scenes
def E_(i): return LINES[i][2]+d(i)
def Q_(i): return LINES[i][2]
def shimmer(t0, t1, g=.03, up=1, seed=3):
    r = np.random.RandomState(seed); sc = (76, 78, 81, 83, 85, 88, 90, 93, 95)
    for k in range(int((t1-t0)*9)): u = r.rand()**(1/(1+up)); put(fx, bell(mid(sc[r.randint(9)]), 1.3), t0+u*(t1-t0), g*(.5+.5*r.rand())*(.35+.65*u), r.uniform(-.7, .7))
def whoosh(d_=.6, lo=300, hi=2400, pk=.6): t = T(d_); u = t/d_; return noise(d_+.001, lo, hi)[:len(t)]*np.where(u < pk, (u/pk)**2, ((1-u)/(1-pk))**1.4)
def tone_(t0, t1, notes, g, soft=2): 
    t = T(t1-t0); x = sum(np.sin(2*np.pi*mid(m)*t*(1+.0012*k)+k*m)/(1+.25*n) for n, m in enumerate(notes) for k in (-1, 0, 1)); put(mus, x*np.minimum(1, t/soft)*np.minimum(1, (t1-t0-t)/soft).clip(0), t0, g)
def tune(t0, N_, q=.42, g=.13, br=.7, p=.15):
    for k, (b_, m) in enumerate(N_): put(mus, pluck(mid(m), 1.7, br), t0+b_*q, g, p*(-1)**k)
def drip(f=1500): t = T(.09); return np.sin(2*np.pi*(f*t+2600*t*t))*np.exp(-t*48)*np.minimum(1, t*900)
def knock(f=170): t = T(.16); return (np.sin(2*np.pi*f*t)*np.exp(-t*38)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*60)+.5*noise(.161, 500, 2500)[:len(t)]*np.exp(-t*140))*np.minimum(1, t*1500)
def splash(d_=1.6): t = T(d_); return (flt(R.randn(len(t)), 'bandpass', [250, 5200])*np.exp(-t*3.1)+1.2*flt(R.randn(len(t)), 'lowpass', 420)*np.exp(-t*7))*np.minimum(1, t*160)
def fire_(t0, t1, g): t = T(t1-t0); put(fx, noise(t1-t0+.001, 900, 5200)[:len(t)]*(R.rand(len(t)) > .9985).astype(float), t0, g)
def bird(f=3200, n=3):
    o = []; 
    for k in range(n): t = T(.07); o += [np.sin(2*np.pi*(f*(1+.05*k)*t+1800*np.sin(np.pi*t/.07)*t))*np.sin(np.pi*t/.07), np.zeros(int(.035*SR))]
    return np.concatenate(o)
def motor(t0, t1, g0, g1, f0_=34, f1_=52):
    t = T(t1-t0); u = t/(t1-t0); f = f0_+(f1_-f0_)*u; ph = 2*np.pi*np.cumsum(f)/SR; x = np.tanh(2.2*(np.sin(ph)+.6*np.sin(2*ph+.4)+.4*np.sin(3*ph)))*(.8+.2*np.sin(ph/2))+.25*flt(R.randn(len(t)), 'bandpass', [90, 700])*(1+.7*np.sin(ph)); put(fx, x*(g0+(g1-g0)*u**2)*np.minimum(1, t*4)*np.minimum(1, (t1-t0-t)*20), t0, 1)
# ---------------------------------------------------------------- scene 3
a, z = span('3a')[0], span('3d')[1]; room_tone(a, z); pad((45, 52, 57), a, z, .0045); blue(a+.3, span('3c')[0]+.2, .55); sm = span('3c')[0]
put(fx, whoosh(1.0, 400, 2600, .25), sm+.10, .060); fire_(sm, z-.3, .05); st = span('3d')[0]; shimmer(E_('302')+.5, z-.1, .030); tone_(E_('302')+.4, z, (57, 64, 69, 73, 76), .010, 1.5)
put(fx, whoosh(1.1, 200, 3800, .93), z-1.05, .22)
# ---------------------------------------------------------------- scene 4
a, z = span('4a')[0], span('4c')[1]; TH_ = a+1.30; city(a, z); train(a+.2, 6.5, .035)
put(fx, thud(46, .7, 8), TH_, .62); put(fx, noise(.22, 300, 2600)*np.exp(-T(.22)*18), TH_+.01, .16); put(fx, horn(), TH_+.95, .020, -.6); put(fx, horn(255), TH_+1.35, .018, -.6); put(fx, whoosh(.45, 300, 2000, .95), TH_-.45, .10)
rag(E_('401')+.12, z, 0, .55); a, z = span('4d')[0], span('4h')[1]; room_tone(a, z); put(fx, bell(1568, 1.0), a+.02, .06, -.5); put(fx, bell(2093, 1.0), a+.10, .045, -.5); rag(a+.25, z, 8, .30); put(fx, knock(420), span('4f')[1]-.32, .07, .3)
a = span('4i')[0]; stp = E_('409')+.16; rag(a, stp, 0, .95); room_tone(stp, span('4k')[1]); put(mus, pluck(mid(66), .5), stp+.02, .15); put(mus, pluck(mid(61), .6), stp+.02, .15)      # one wrong chord, then nothing
put(fx, thud(120, .12, 40), stp+.30, .05); a, z = span('4k'); hh = E_('411'); [put(fx, hoof(360 if k % 2 else 420), hh+.26+.24*k, .11+.03*k, .6) for k in range(4)]; put(mus, tuba(mid(31), .8), hh+.40, .22); put(mus, tuba(mid(30), 1.0), hh+.95, .22); put(fx, snort(.5), hh+1.22, .20, .5)
a, z = span('4l'); city(a, z); rag(a, z, 4, .75); [put(fx, hoof(430 if k % 2 else 360), x, .15, .4) for k, x in enumerate(np.arange(a+.1, a+2.2, .24))]; [put(fx, knock(f)*.8+0, a+1.0+dt, g) for f, dt, g in ((900, 0, .16), (1250, .17, .10), (1100, .25, .05))]
# ---------------------------------------------------------------- scene 5
a, z = span('5a')[0], span('5j')[1]; room_tone(a, z); [put(fx, drip(1300+230*(k % 3)), x, .035, .6) for k, x in enumerate(np.arange(a+.7, z, 2.35))]; put(fx, thud(70, .6, 9), a+.03, .30); put(fx, bell(392, 1.2), a+.03, .06)
put(mus, tuba(mid(43), .4), E_('502')+.12, .13); put(mus, tuba(mid(38), .5), E_('504')+.16, .13); g_ = span('5b')[0]; tune(g_+.3, [(0, 55), (2, 62), (3, 67), (6, 57), (8, 64), (9, 69), (13, 55), (15, 62), (16, 71), (20, 52), (22, 59), (23, 67)], .52, .075); g_ = span('5g')[0]; tune(g_+.2, [(0, 48), (1, 55), (2, 64), (4, 50), (5, 57), (6, 65), (9, 52), (10, 59), (11, 67)], .56, .08); tone_(E_('509')-.3, z+.8, (48, 55, 59, 64), .012, 1.4)
# ---------------------------------------------------------------- scene 6
a, z = span('6a')[0], span('6h')[1]; city(a, span('6g')[1]); w_ = span('6e')[1]-a; n_ = T(span('6g')[1]-a); wd = noise(len(n_)/SR+.001, 180, 900)[:len(n_)]*(.5+.5*np.sin(2*np.pi*.23*n_))*np.minimum(1, n_)*np.minimum(1, (n_[-1]-n_)*2); put(amb, wd, a, .035)
put(fx, whoosh(.35, 120, 900, .7), a-.18, .16); tune(a+.35, [(0, 57), (1, 64), (2, 69), (3, 72), (5, 71), (6, 64), (8, 53), (9, 60), (10, 69), (11, 72), (13, 74), (14, 72), (16, 52), (17, 59), (18, 68), (19, 71)], .46, .10); tone_(a, span('6e')[0]+.4, (45, 57, 60, 64), .010, 1.5)
we = span('6e')[0]; put(fx, whoosh(1.0, 250, 1800, .45), we+.25, .22, -.3); motor(we+.8, span('6g')[0], .01, .085); motor(span('6g')[0], span('6g')[1], .05, .03, 50, 50); [put(fx, horn(f), Q_('603')+dt, .05, .1) for f, dt in ((310, -.42), (310, 1.0), (300, 1.42))]; [put(fx, hoof(700), we+1.12+.11*k, .05, -.3) for k in range(5)]
shimmer(span('6g')[0]+.2, span('6g')[1]+.3, .034, 1, 5); tone_(span('6f')[0], span('6h')[0]+1.0, (33, 45, 52, 53), .016, 1.2)
hb = Q_('604')+d('604')*.62; en, tx = E_('604'), Q_('605'); [put(fx, thud(44, .30, 16), x+dt, g*(.5+.5*min(1, (x-hb)/2.2))) for x in np.arange(hb, tx-.1, .82) for dt, g in ((0, .34), (.21, .24))]
b0 = span('6i')[0]; motor(tx+.02, b0+1.35, .06, .13, 46, 60); put(fx, horn(300), b0+.25, .11); put(fx, horn(292), b0+.62, .12); put(fx, whoosh(.9, 200, 3000, .75), b0+.30, .30); [put(mus, tuba(mid(m), .30), tx+.55+k*.155, .22) for k, m in enumerate((45, 45, 48, 45, 50, 45, 51, 52)) if tx+.55+k*.155 < b0+1.0]
put(fx, splash(), b0+1.02, .42); put(fx, thud(58, .5, 12), b0+1.02, .34); p0, p1 = span('6j')[0], span('6o')[1]; [put(fx, drip(1100+190*(k*3 % 5)), p0+.15+x, .040, (-1)**k*.4) for k, x in enumerate(np.cumsum(np.random.RandomState(4).uniform(.18, 1.1, 30))) if p0+x < p1-.3]; city(p0, p1)
q0 = E_('607')+.2; tune(q0, [(0, 48), (1, 55), (2, 64), (3, 67), (6, 45), (7, 52), (8, 60), (9, 64), (12, 53), (13, 60), (14, 65), (15, 69), (18, 55), (19, 62), (20, 65), (21, 71), (24, 48), (25, 55), (26, 64), (27, 72)], .48, .085); f0_ = span('6o')[0]; tone_(f0_-.8, p1+1.2, (48, 55, 60, 64, 67), .015, 1.5); tune(f0_+.2, [(0, 48), (1, 55), (2, 64), (3, 67), (4, 72), (6, 76)], .42, .10); shimmer(f0_+2.2, p1+.2, .020, 1, 9)
# ---------------------------------------------------------------- scene 7
a, z = span('7a')[0], span('7d')[1]; room_tone(a, z); [put(fx, bird(2700+400*(k % 3), 2+k % 3), a+.3+x, .016, -.7+.3*(k % 2)) for k, x in enumerate(np.arange(0, z-a-.4, 1.15))]; put(fx, noise(.30, 1800, 6500)*np.sin(np.pi*T(.30)/.30)[:int(.30*SR)]*.6, a+1.55, .07)
tune(a+.6, [(0, 48), (1, 55), (2, 60), (3, 64), (6, 53), (7, 60), (8, 65), (9, 69)], .55, .08); v0 = Q_('702'); tone_(v0-.4, E_('702')+1.6, (48, 55, 60, 64, 71), .017, 1.6); tune(v0+.4, [(0, 48), (1, 55), (2, 64), (3, 67), (4, 71), (6, 45), (7, 52), (8, 60), (9, 64), (10, 72), (12, 53), (13, 60), (14, 69)], .52, .085)
a, z = span('7e')[0], span('7k')[1]; room_tone(a, z); [put(fx, knock(), a+x, .34) for x in (.92, 1.12, 1.32)]; do = span('7f')[0]; t = T(.55); put(fx, np.sign(np.sin(2*np.pi*np.cumsum(95+60*t+12*np.sin(2*np.pi*5*t))/SR))*np.sin(np.pi*t/.55)**2*(R.rand(len(t))*.4+.6), do+.10, .012); put(fx, knock(240), do+.05, .10); d2 = span('7i')[0]
put(fx, np.sign(np.sin(2*np.pi*np.cumsum(105+70*t)/SR))*np.sin(np.pi*t/.55)**2*(R.rand(len(t))*.4+.6), d2+1.10, .012); tune(d2+.5, [(0, 48), (1, 55), (2, 64), (3, 67), (4, 72)], .36, .11); h0 = span('7j')[0]; put(mus, tuba(mid(43), .7), h0+.05, .22); put(mus, tuba(mid(42), .9), h0+.62, .20); put(fx, snort(.45), h0+.72, .06, -.4); fi = E_('706')+.16
put(mus, tuba(mid(43), .6), fi, .24); [put(mus, pluck(mid(m), 1.4), fi+k, .22) for m, k in ((67, 0), (71, 0), (74, 0), (79, .02))]
# ---------------------------------------------------------------- voices
vo = np.zeros((N, 2)); far = vo.copy()
for i, (n, _, t0) in LINES.items():
    if i not in C: print('MISSING VOICE', i); continue
    c = C[i]; x, sr = sf.read('../tts/'+c['file']); x = resample_poly(x, SR//sr, 1)[int(c['s0']*SR):int(c['s1']*SR)].copy(); k = int(.012*SR); x[:k] *= np.linspace(0, 1, k); x[-4*k:] *= np.linspace(1, 0, 4*k); x = flt(x, 'highpass', 75)
    if c['who'] in 'MXN': x = x+.25*flt(x, 'bandpass', [2300, 5200])
    x = x/np.sqrt(np.mean(x[abs(x) > .02]**2))*.13; e = np.sqrt(flt(x*x, 'lowpass', 18).clip(1e-9)); x = x*(np.maximum(e, .05)/.13)**-.35*.9; put(vo, x, t0, dict(W=.95, N=1.0).get(c['who'], 1)); 
    if c['who'] != 'N': put(far, x, t0)
V_ = vo+(wet(far, .40, 3200, 1)-far)*.06
e = np.sqrt(flt((V_**2).mean(1), 'lowpass', 5).clip(0)); duck = 1-.60*np.clip(e*14, 0, 1)
mix = V_+wet(mus, .9, 5000, .16)*1.1*duck[:, None]+wet(fx, .5, 4000, .10)*(.5+.5*duck[:, None])+amb*(.55+.45*duck[:, None]); mix *= np.minimum(1, (N/SR-tt)*4).clip(0, 1)[:, None]; mix *= np.minimum(1, tt*50)[:, None]; g = 1
for _ in range(3):
    y = mix*g; y = np.where(abs(y) > .7, np.sign(y)*(.7+.17*np.tanh((abs(y)-.7)/.17)), y); sf.write(OUT, y, SR); o = subprocess.run(f'ffmpeg -hide_banner -i {OUT} -af ebur128=peak=true -f null -', shell=True, capture_output=True, text=True).stderr; I = float(o.split('I:')[-1].split('LUFS')[0]); g *= 10**((-14.5-I)/20)
r = lambda x: round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1); print('LUFS', I, 'peak', o.split('Peak:')[-1].strip()[:12], {n: r(x) for n, x in (('voice', V_), ('music', mus*duck[:, None]), ('fx', fx), ('air', amb))})
