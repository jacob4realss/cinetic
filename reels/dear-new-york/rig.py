"""Shared acting tools for every scene of the full film."""
import sys, os, time, json
from sets import *; from props import *
FPS = 30
CUES = json.load(open('cues.json'))
class Shot:
    """One camera setup. t runs from 0 inside the shot; frames are numbered from the start of the scene."""
    def __init__(s, out, w, spp, f0, dur, first=None, last=None):
        s.out, s.w, s.spp, s.f0, s.n = out, w, spp, f0, round(dur*FPS); s.r0 = max(0, (first or f0)-f0); s.r1 = min(s.n, (last or 10**9)-f0); os.makedirs(out, exist_ok=True)
        sc = s.sc = reset(w, w*16//9, spp, FPS); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('TH', 4))
        global cam; cam = None
    def frames(s):
        for f in range(max(-1, s.r0-2), min(s.n, s.r1+2)+1): yield f, f/FPS
    def render(s, step=1):
        c_ = s.sc.cycles
        for kv in os.environ.get('OPT', '').split():
            k, v = kv.split('='); setattr(c_, k, type(getattr(c_, k))(float(v) if not isinstance(getattr(c_, k), str) else v))
        t0 = time.time(); n = 0
        if os.environ.get('DBG'):
            s.sc.frame_set(s.r0); dg = bpy.context.evaluated_depsgraph_get(); c = s.sc.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s.sc)]
            for v in np.linspace(.5, 1, 11):
                p = fr[0].lerp(fr[3], .15).lerp(fr[1].lerp(fr[2], .15), v); o = c.matrix_world.translation; h = s.sc.ray_cast(dg, o, (p-o).normalized()); print('RAY', round(float(v), 2), h[4].name if h[0] else None, [round(x, 2) for x in h[1]])
        for f in range(s.r0, s.r1):
            if (f+s.f0) % step: continue
            p = f'{s.out}/f{f+s.f0:04d}.png'; k = p+'.busy'
            if os.path.exists(p): continue
            s.sc.frame_set(f); shot(p+'.tmp.png'); os.replace(p+'.tmp.png', p); n += 1; print('FRAME', f+s.f0, round((time.time()-t0)/n, 1), flush=True)
# ---------- easing ----------
def K(t, *k):
    """smooth key interpolation; k = (time, value) pairs, value may be a tuple"""
    if t <= k[0][0]: return np.array(k[0][1], float)
    for (a, u), (b, v) in zip(k, k[1:]):
        if t < b: q = (t-a)/(b-a); q = q**3*(10-15*q+6*q*q); return np.array(u, float)*(1-q)+np.array(v, float)*q
    return np.array(k[-1][1], float)
def ring_(t, t0, A, f, d): return A*math.sin(2*math.pi*f*(t-t0))*math.exp(-d*(t-t0)) if t > t0 else 0.
def cring(t, t0, A, f, d): return A*math.cos(2*math.pi*f*(t-t0))*math.exp(-d*(t-t0)) if t > t0 else 0.
def drift(t, s=0): return math.sin(t*1.3+s)+.5*math.sin(t*2.1+2*s)
def blinks(t, *at): return max([0]+[max(0, 1-abs(t-a)/.075)**.7 if t < a else max(0, 1-(t-a)/.13)**.8 for a in at])
def say(t, *lines):
    """Mouth for dialogue; lines = (cue id, start time in the shot)."""
    o = np.zeros(4); o[3] = 0
    for i, t0 in lines:
        T = np.array(CUES[i]['lips']); a, b = T[0, 0]+t0, T[-1, 0]+t0
        if a-.12 < t < b+.12:
            v = np.mean([[np.interp(t+d+.02-t0, T[:, 0], T[:, k]) for k in range(1, 5)] for d in (-.034, -.017, 0, .017, .034)], 0); q = min(1, (t-a+.12)/.12, (b+.12-t)/.12); o = o+v*q
    return dict(jaw=o[0]*.92, oo=o[1]*.9, wide=o[2], close=o[3])
def dur(i): return CUES[i]['s1']-CUES[i]['s0']
def beats(t, t0, i, amp=1):
    """Tiny head accents on the stressed parts of a line."""
    T = np.array(CUES[i]['lips']); q = T[T[:, 1] > .40]; return amp*sum(math.exp(-((t-t0-x)/.13)**2) for x in q[:, 0])
for s_ in 'LR': SIT['an'+s_] = SIT['an'+s_]+V(0, 0, .034); SIT['ft'+s_] = SIT['ft'+s_]+V(0, 0, .034)     # room for the heel of the shoe
LEN = {b+s: np.linalg.norm(SIT[b+s]-SIT[a+s]) for s in 'LR' for a, b in (('sh', 'el'), ('el', 'wr'), ('wr', 'hd'), ('th', 'kn'), ('kn', 'an'), ('an', 'ft'))}
def mix(A, B, q):
    J = {k: A[k]*(1-q)+B[k]*q for k in A}; return relen(J)
def relen(J):
    J = dict(J); D = {}
    for s in 'LR':
        for ch in (('sh', 'el', 'wr', 'hd'), ('th', 'kn', 'an', 'ft')):
            d = [J[b+s]-J[a+s] for a, b in zip(ch, ch[1:])]
            for a, b, v in zip(ch, ch[1:], d): J[b+s] = J[a+s]+v/np.linalg.norm(v)*LEN[b+s]
    return J
def xf(J, piv, rx=0, ry=0, rz=0, mv=(0, 0, 0)):
    R = np.array(Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix()); piv = V(*piv); return {k: R@(v-piv)+piv+V(*mv) for k, v in J.items()}
def lib(**k): d = dict(SIT); d.update(joints(k)); return d
SITU = dict(tg=V(0, -.2, 1), sn=V(0, -.2, 1), ha=V(0, 0, -1)); HNGU = dict(tg=V(0, -1, .1), sn=V(0, -1, .1), ha=V(0, -1, 0))
um = lambda q: {k: SITU[k]*(1-q)+HNGU[k]*q for k in SITU}
FALL = lib(hip=(0, .05, .12), chest=(0, .13, .48), neck=(0, .11, .625), head=(0, .06, .90), sh=(.168, .11, .62), el=(.36, .06, .80), wr=(.45, -.02, 1.04), hd=(.47, -.05, 1.12), th=(.088, .03, .11), kn=(.150, -.22, .28), an=(.21, -.50, .32), ft=(.22, -.56, .46))
HANG = lib(chest=(0, .10, .49), hip=(0, .075, .115), neck=(0, .07, .625), head=(0, .025, .895), sh=(.160, .09, .645), el=(.315, .06, .43), wr=(.40, .0, .20), hd=(.415, -.03, .115), th=(.088, .055, .10), kn=(.115, -.05, -.18), an=(.12, .04, -.45), ft=(.13, -.04, -.58))
cam = None
def setcam(p, tgt, lens, fst, f, focus=None):
    global cam
    if cam is None: cam = camera(p, tgt, lens, fst)
    cam.location = p; q = (Vector(tgt)-Vector(p)).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler('XYZ', cam.rotation_euler); cam.data.lens = lens; cam.data.dof.focus_distance = focus or (Vector(tgt)-Vector(p)).length
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f); cam.data.dof.keyframe_insert('focus_distance', frame=f)
hand = lambda t, a=1: V(.0045*drift(t*1.1, 1), 0, .0040*drift(t*.9, 4))*a
def cool(h):      # nonchalant: heavy lids, still brows, small mouth
    p = h.pose
    def f(up=30, brow=(0, 0), jaw=0, **k):
        up = np.array(up, float); p(up=np.where(up > 20, 20+(up-20)*.42, up) if up.ndim else float(20+(up-20)*.42 if up > 20 else up), brow=tuple(np.array(brow, float)*.35-.12), jaw=jaw*.8, **k)
    h.pose = f; return h
def milo():
    from guard import guard
    h = Head('milo'); milo_hair(h); b = Body(h); guard(h, b, (('SIT', SIT), ('HANG', HANG))); b.pose(SIT); return cool(h), b
def pop(d): return 1-.45*math.exp(-d*19)*math.cos(d*24) if d >= 0 else 0
def cam_down(deg, f):
    """Camera looking straight down, turned by deg around the vertical."""
    c = globals()['cam']; c.rotation_euler = (0, 0, math.radians(deg)); c.keyframe_insert('rotation_euler', frame=f)
