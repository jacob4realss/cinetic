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
# ---------------------------------------------------------------- scene 4
a, z = span('4a')[0], span('4c')[1]; TH_ = a+1.30; city(a, z); train(a+.2, 6.5, .035)
put(fx, thud(46, .7, 8), TH_, .62); put(fx, noise(.22, 300, 2600)*np.exp(-T(.22)*18), TH_+.01, .16); put(fx, horn(), TH_+.95, .020, -.6); put(fx, horn(255), TH_+1.35, .018, -.6)
rag(LINES['401'][2]+d('401')+.12, z, 0, .55)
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
    y = mix*g; y = np.where(abs(y) > .7, np.sign(y)*(.7+.24*np.tanh((abs(y)-.7)/.24)), y); sf.write(OUT, y, SR); o = subprocess.run(f'ffmpeg -hide_banner -i {OUT} -af ebur128=peak=true -f null -', shell=True, capture_output=True, text=True).stderr; I = float(o.split('I:')[-1].split('LUFS')[0]); g *= 10**((-14.5-I)/20)
r = lambda x: round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1); print('LUFS', I, 'peak', o.split('Peak:')[-1].strip()[:12], {n: r(x) for n, x in (('voice', V_), ('music', mus*duck[:, None]), ('fx', fx), ('air', amb))})
