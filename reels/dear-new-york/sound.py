import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from timing import *
SR = 48000; N = int(END*SR); R = np.random.RandomState(2)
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
mus = np.zeros((N, 2)); fx = mus.copy(); amb = mus.copy(); tt = np.arange(N)/SR; B0, C0, D0 = CUT['B'][0], CUT['C'][0], CUT['D'][0]
# --- night: low pad and stars waking up
def pad(notes, t0, t1, g):
    t = T(t1-t0); x = sum(np.sin(2*np.pi*mid(m)*t*(1+.0016*k)+m*k)*(1+.3*np.sin(2*np.pi*(.2+.05*k)*t+m)) for m in notes for k in (-1, 0, 1)); put(mus, x*np.minimum(1, t*2.2)*np.minimum(1, (t1-t0-t)*9), t0, g)
pad((45, 52, 57, 60), 0, B0, .010)
for i, m in enumerate((81, 84, 88, 91, 93)): put(mus, bell(mid(m)), .22+i*.13, .05, .6*np.sin(i*2.1))
t = T(1.0); put(fx, flt(R.randn(len(t)), 'bandpass', [300, 1500])*t**3*1.0, B0-1.0, .55); put(fx, np.sin(2*np.pi*(110*t+260*t**3))*t**2.5, B0-1.0, .10)
# --- 1920: banjo, tuba, clarinet at 116 bpm
b = 60/116
def rag(t0, t1, start=0, g=1):
    P = [(43, (59, 62, 67)), (38, (57, 60, 66)), (43, (59, 62, 67)), (40, (60, 64, 67))]; mel = [71, 74, 79, None, 78, 74, 72, None, 71, 74, 76, 79, 76, None, 74, None]; i = 0; t = t0
    while t < t1-.12:
        k = i+start; r, c = P[(k//4) % 4]
        if k % 2 == 0: put(mus, tuba(mid(r if k % 4 == 0 else r-5)), t, .17*g)
        else: [put(mus, pluck(mid(m), .22), t+.008*j, .17*g, .25) for j, m in enumerate(c)]
        m = mel[k % 16]
        if m: put(mus, clar(mid(m), b*.46), t, .030*g, -.3); put(mus, pluck(mid(m), .35), t, .12*g, .3)
        i += 1; t += b/2
rag(C0+.02, D0-.05, 0); rag(LIFT+.42, SOCKLAND+.02, 4, 1.05)
for m, d in ((67, 0), (71, 0), (74, 0), (79, .02)): put(mus, pluck(mid(m), 1.0), SOCKLAND+.52+d, .22, 0)   # button chord
put(mus, tuba(mid(43), .5), SOCKLAND+.52, .24)
# --- effects
def whistle(d=.42): t = T(d); return np.sin(2*np.pi*(1500*t-1100*t*t/d*.7))*np.sin(np.pi*t/d)**.6
put(fx, whistle(), LAND-.46, .07)
def thud(f=52, d=.5, k=10): t = T(d); return np.sin(2*np.pi*(f*t+55*(1-np.exp(-t*22))/22))*np.exp(-t*k)+.35*flt(R.randn(len(t)), 'lowpass', 1400)*np.exp(-t*26)
put(fx, thud(), LAND, .62); t = T(.9); put(fx, flt(R.randn(len(t)), 'bandpass', [350, 3000])*np.exp(-t*5.5)*np.minimum(1, t*60), LAND+.02, .17); put(fx, thud(85, .25, 20), LAND+.32, .16); put(fx, thud(95, .2, 24), LAND+.37, .12, .3)
def step(f=190): t = T(.09); return (np.sin(2*np.pi*f*t)*np.exp(-t*60)+.5*flt(R.randn(len(t)), 'bandpass', [500, 2200])*np.exp(-t*80))*np.minimum(1, t*900)
for i, x in enumerate((10.14, 10.30, 10.46, 10.64, 11.78, 11.96, 12.16, 12.38, 12.62, 12.88)): put(fx, step(180 if i % 2 else 150), x, .22 if i < 7 else .22-.05*(i-6), .55 if i < 4 else .7)
def snort(d=.42): t = T(d); return flt(R.randn(len(t)), 'bandpass', [220, 1700])*(.6+.4*np.sin(2*np.pi*31*t))*np.sin(np.pi*np.minimum(1, t/d))**.7
put(fx, snort(), 10.62, .26, .4); put(fx, snort(.3), LIFT+.75, .20, .6)
t = T(.10); put(fx, flt(R.randn(len(t)), 'bandpass', [900, 4500])*np.exp(-t*45), BITE, .28, .2)     # chomp
t = T(.45); put(fx, flt(R.randn(len(t)), 'bandpass', [400, 2600])*np.sin(np.pi*t/.45)**2*(1+.4*np.sin(t*90)), LIFT, .13)   # cloth
t = T(.10); put(fx, np.sin(2*np.pi*(420*t+1900*t*t))*np.sin(np.pi*t/.10), SOCK-.03, .09)              # pop
put(fx, thud(130, .16, 30), SOCKLAND, .15)
air = flt(R.randn(N), 'bandpass', [250, 1800]); air2 = flt(R.randn(N), 'bandpass', [250, 1800]); day = np.clip((tt-B0)*20, 0, 1); amb += np.stack([air, air2], 1)*(.0075+.003*np.sin(tt*1.1))[:, None]*day[:, None]
amb += ((np.sin(2*np.pi*60*tt)+.4*np.sin(2*np.pi*120*tt))*.0035*(1-day))[:, None]
for t0, p in ((3.62, -.6), (4.72, .7), (5.95, -.5), (8.95, .7), (12.55, -.5)):                          # sparrows
    for j in range(3): t = T(.07); put(amb, np.sin(2*np.pi*((3900+300*j)*t+7000*t*t*(1 if j % 2 else -1)))*np.sin(np.pi*t/.07)**2, t0+.11*j, .013, p)
# --- voices
vo = np.zeros((N, 2)); lev = dict(M=[], W=[]); src = {}
for f in {v[0] for v in VO}: a, sr = sf.read('../tts/'+f); src[f] = resample_poly(a, SR//sr, 1)
rms = {f: np.sqrt(np.mean(a[abs(a) > .02]**2)) for f, a in src.items()}
for f, s0, s1, t0, who, _ in VO:
    a = src[f][int(s0*SR):int(s1*SR)].copy(); n = int(.012*SR); a[:n] *= np.linspace(0, 1, n); a[-3*n:] *= np.linspace(1, 0, 3*n); a = flt(a, 'highpass', 80)
    a = a+.22*flt(a, 'bandpass', [2300, 5200]) if who == 'M' else a; a = a/rms[f]*.13; e = np.sqrt(flt(a*a, 'lowpass', 18).clip(1e-9)); a = a*(np.maximum(e, .05)/.13)**-.35*.9; put(vo, a, t0, 1, 0 if who == 'M' else .05)
room = np.zeros_like(vo); k = int(B0*SR); room[:k] = vo[:k]; out = vo-room; V_ = wet(room, .35, 3500, .10)+wet(out, .45, 3000, .045)
e = np.sqrt(flt((V_**2).mean(1), 'lowpass', 5).clip(0)); duck = 1-.60*np.clip(e*14, 0, 1)
mix = V_*1.0+wet(mus, .9, 5000, .16)*1.15*duck[:, None]+wet(fx, .5, 4000, .10)+amb; mix *= np.minimum(1, (END-tt)*8).clip(0, 1)[:, None]; mix *= np.minimum(1, tt*50)[:, None]
import subprocess
g = 1
for _ in range(3):
    y = mix*g; y = np.where(abs(y) > .7, np.sign(y)*(.7+.24*np.tanh((abs(y)-.7)/.24)), y); sf.write('mix.wav', y, SR)
    o = subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null -', shell=True, capture_output=True, text=True).stderr; I = float(o.split('I:')[-1].split('LUFS')[0]); g *= 10**((-14.5-I)/20)
print('LUFS', I, 'peak', o.split('Peak:')[-1].strip()[:12]); r = lambda x: round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1)
for n, x in (('voice', V_), ('music', mus*1.15*duck[:, None]), ('fx', fx), ('air', amb)): print(n, r(x))
