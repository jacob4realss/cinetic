"""Render one shot. usage: film.py A|B|C|D out_dir width spp step [first last]"""
import sys, os, time
from sets import *; from timing import *
S = sys.argv[1]; OUT = sys.argv[2]; WI = int(sys.argv[3]); SPP = int(sys.argv[4]); STEP = int(sys.argv[5]); os.makedirs(OUT, exist_ok=True)
f0, f1 = [round(x*FPS) for x in CUT[S]]
if len(sys.argv) > 6: r0, r1 = int(sys.argv[6]), int(sys.argv[7])
else: r0, r1 = f0, f1
sc = reset(WI, WI*16//9, SPP, FPS); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('TH', 4))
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
def lips(tab, t):
    T = np.array(tab); w = np.exp(-((T[:, 0]-t)/.042)**2)
    v = np.array([np.interp(t, T[:, 0], T[:, i]) for i in range(1, 5)])
    v2 = np.array([np.mean([np.interp(t+d, T[:, 0], T[:, i]) for d in (-.03, 0, .03)]) for i in range(1, 5)]); v = .4*v+.6*v2; return dict(jaw=v[0], oo=v[1], wide=v[2], close=v[3])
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
frames = range(max(f0, r0-3), min(f1, r1+3)+1)
if S in 'ABD':
    if S == 'A': lounge()
    else: street()
    h = Head('milo'); milo_hair(h); b = Body(h); _pose = h.pose
    def cool(up=30, brow=(0, 0), jaw=0, **k):      # nonchalant: heavy lids, still brows, small mouth
        up = np.array(up, float); _pose(up=np.where(up > 20, 20+(up-20)*.42, up) if up.ndim else float(20+(up-20)*.42 if up > 20 else up), brow=tuple(np.array(brow, float)*.35-.12), jaw=jaw*.8, **k)
    h.pose = cool
if S == 'A':
    for f in frames:
        t = f/FPS; br = .004*math.sin(t*2.4); n1 = float(K(t, (.62, 0), (.80, 1), (1.05, .3), (1.2, .4), (1.36, 1), (1.7, .2), (2.1, 0), (2.5, .9), (3.0, .2)))
        J = {k: v.copy() for k, v in SIT.items()}
        for k in ('chest', 'neck', 'head', 'shL', 'shR'): J[k] = J[k]+V(.004*drift(t*.6), 0, br)
        roll = float(K(t, (0, 9), (.55, 8), (1.1, 1), (2.0, 2), (2.7, -4), (3.2, -3))); pit = float(K(t, (0, 9), (.6, 6), (1.0, -4), (2.0, -4), (2.6, 0), (3.2, -5)))
        b.pose(J, SITU, headrot=(pit+3.5*n1, roll, float(K(t, (0, 6), (1., 0), (2, 0), (2.6, 5), (3.1, 0)))), frame=f)
        g = float(K(t, (.10, 0), (.95, 1))); op = float(K(t, (0, 14), (.35, 12), (.60, 40), (1.6, 34), (2.0, 25), (2.6, 24), (2.95, 34), (3.3, 66)))
        h.pose(up=(op, op+2), blink=blinks(t, .42, 1.88), look=K(t, (0, (-8, -10)), (.5, (-6, -4)), (.75, (0, 0)), (1.7, (0, 0)), (1.95, (13, 5)), (2.55, (13, 4)), (2.8, (0, 0))), brow=K(t, (0, (-.35, -.35)), (.55, (-.2, -.1)), (.85, (.75, .5)), (1.7, (.5, .3)), (2.1, (.0, .8)), (2.9, (.0, .8)), (3.2, (1, 1))), tilt=(8, 5), galaxy=g, spin=1.6*t+.9*max(0, t-2.9)**2*6, smirk=float(K(t, (1.7, 0), (2.0, .35), (2.7, .3), (3.0, .5))), frown=.12, frame=f, **lips(MILO, t))
        bpy.context.view_layer.update(); e = np.array(h.root.matrix_world)@np.r_[V(EYE[0], EYE[1]-ER, EYE[2]), 1]; e = e[:3]
        q = float(K(t, (0, 0), (3.1, 1))); p = V(.05, -1.86+.24*q, 1.13)+hand(t); tg = V(0, 0, .925+.012*q); z = float(np.clip((t-2.90)/.56, 0, 1)**1.9)
        pe = e+V(.0, -.135, .0); p = p*(1-z)+pe*z; tq = min(1, z*1.6+float(K(t, (2.95, 0), (3.35, 1)))*.6); tg = tg*(1-tq)+e*tq; setcam(p, tg, 60, 2.8 if z < 1 else 8, f, focus=float(np.linalg.norm(p-(e if t > 2.90 else V(0, -.17, .97)))))
if S == 'B':
    for f in frames:
        t = f/FPS; d = t-LAND
        if d < 0:
            z = -d*8.2-.0; wob = math.sin(t*34); J = xf(FALL, (0, 0, .4), 6*wob*.3, 9*wob*.25, 0, (0, 0, z)); U_ = SITU; hr = (-14, 5*wob, 0)
        else:
            q = float(K(d, (0, 0), (.17, .8), (.40, 1))); J = mix(FALL, SIT, q); hop = .050*max(0, math.sin(math.pi*np.clip((d-.08)/.17, 0, 1))); sq = -.115*math.exp(-d*9)*math.cos(d*17)
            br = .006*math.sin((t-4.4)*6.5)*float(K(t, (4.5, 0), (4.8, 1), (6.1, .4))); w = dict(chest=.7, neck=1, head=1.05, shL=1, shR=1, elL=.6, elR=.6, hip=0)
            for k in J: J[k] = J[k]+V(0, 0, hop*(1 if k[:2] not in ('an', 'ft', 'kn') else 1.25)+(sq+br)*w.get(k, 0))
            for s_, ph in (('L', 0), ('R', .04)):
                fl = .10*max(0, math.sin(math.pi*np.clip((d-.02-ph)/.26, 0, 1)))
                for k in ('kn', 'an', 'ft'): J[k+s_] = J[k+s_]+V(0, 0, fl*(.4 if k == 'kn' else 1))
            U_ = SITU; hr = (-14*math.exp(-d*8)+34*math.exp(-d*6)*math.sin(d*15), ring_(t, LAND, 5, 3, 5)+float(K(t, (4.85, 0), (5.15, 5), (6.1, 6)))+13*math.sin((t-4.46)*2*math.pi*5.2)*math.exp(-((t-4.55)/.10)**2), float(K(t, (4.62, 0), (4.8, 16), (4.9, 14), (5.12, -8), (6.2, -6))))
            hr = (hr[0]+float(K(t, (4.9, 0), (5.2, -5), (5.5, 1), (5.7, -4), (6.2, -5))), hr[1], hr[2])
        b.pose(J, U_, headrot=hr, frame=f)
        wide = float(K(t, (LAND, 1), (LAND+.3, .0))); m = lips(MILO, t) if t > 4.7 else dict(jaw=.75*wide, wide=.3*wide, close=.5*(1-wide))
        h.pose(blink=max(blinks(t, 4.66, 5.92), float(K(t, (LAND-.03, 0), (LAND+.05, 1), (LAND+.22, 1), (LAND+.40, 0))), .9*math.exp(-((t-4.55)/.09)**2)), up=62*wide+(1-wide)*float(K(t, (4.6, 46), (5.3, 36), (6.2, 30))), look=K(t, (4.62, (0, 0)), (4.74, (22, 2)), (4.92, (20, 2)), (5.04, (-9, 9)), (6.2, (-9, 9))), brow=K(t, (LAND, (1, 1)), (LAND+.3, (-.3, -.3)), (4.8, (.6, .6)), (5.4, (.1, .85)), (6.2, (.0, .9))), tilt=K(t, (LAND, (14, 14)), (4.9, (6, 6)), (5.4, (10, 2))), frown=.25*(1-wide), frame=f, **m)
        shk = V(ring_(t, LAND, .022, 9, 9), 0, ring_(t, LAND, .040, 8, 8)); u = float(K(t, (3.5, 0), (6.2, 1))); setcam(V(0, -2.75+.38*u, .50+.05*u)+shk+hand(t), V(0, 0, .60+.03*u)+shk*.8+hand(t, .7), 40, 3.2, f)
if S == 'C':
    from walter import Walter
    street(); W_ = Walter()
    for f in frames:
        t = f/FPS; hop = .020*max(0, math.sin(math.pi*np.clip((t-6.40)/.26, 0, 1)))+.034*max(0, math.sin(math.pi*np.clip((t-7.20)/.36, 0, 1)))-.012*float(K(t, (7.0, 0), (7.18, 1), (7.3, 0)))+.003*math.sin(t*3)
        shake = 9*math.sin((t-6.40)*2*math.pi*2.9)*float(K(t, (6.36, 0), (6.45, 1), (6.72, 1), (6.92, 0)))
        W_.pose(bob=hop, lean=float(K(t, (6.2, -.01), (6.9, -.012), (7.35, .022), (8.2, .012))), lift=.012*drift(t)+float(K(t, (6.95, 0), (7.15, -.03), (7.42, .085), (7.7, .06), (8.2, .055))), hrot=(float(K(t, (6.2, 2), (6.9, 5), (7.12, 8), (7.45, -7), (8.2, -3))), float(K(t, (6.2, 3), (7.1, -2), (7.5, 8), (8.2, 7))), shake), frame=f)
        W_.h.pose(up=float(K(t, (6.2, 50), (7.15, 46), (7.45, 64), (8.2, 58))), blink=blinks(t, 6.88), look=(0, float(K(t, (6.2, -2), (8.2, -2)))), brow=K(t, (6.2, (.5, .5)), (7.1, (.2, .2)), (7.42, (1.25, 1.25)), (8.2, (.95, .95))), tilt=(5, 5), smile=float(K(t, (6.2, .8), (6.6, .5), (6.9, .9), (7.4, .8), (7.9, 1.15))), frame=f, **lips(WALT, t))
        u = float(K(t, (6.2, 0), (8.2, 1))); setcam(V(0, -2.12+.16*u, .96)+hand(t), V(0, 0, .875)+hand(t, .7), 50, 3.0, f, focus=1.95-.16*u)
if S == 'D':
    from horse import Horse
    H = Horse(); H.root.rotation_mode = 'XYZ'; ph = phone(); M0 = None
    for f in frames if r0 <= f0 else range(f0, min(f1, r1+3)+1):
        t = f/FPS; q = float(K(t, (LIFT+.04, 0), (LIFT+.52, 1))); up0 = float(K(t, (LIFT-.02, 0), (LIFT+.50, .80)))
        for _ in range(60):      # legs only straighten as fast as there is room above the ground
            Jt = mix(SIT, HANG, q); lo_ = min(min(Jt['ft'+c][2]-.075, Jt['an'+c][2]-.095, Jt['kn'+c][2]-.09) for c in 'LR')+up0
            if lo_ > 0 or q < .02: break
            q -= .02
        br = .004*math.sin(t*2.6)*(1-q); J = mix(SIT, HANG, q)
        for k in ('chest', 'neck', 'head', 'shL', 'shR'): J[k] = J[k]+V(0, 0, br)
        tug = .020*float(K(t, (BITE-.02, 0), (BITE+.06, 1), (BITE+.2, .3))); up_ = float(K(t, (LIFT-.02, 0), (LIFT+.50, .80))); ex = max(0, t-(LIFT+.42)); gx = .55*ex*ex*1.0+1.1*max(0, ex-.12)**1.5; walk = .022*math.sin(2*math.pi*2.0*ex)*min(1, ex*4)
        sw = float(K(t, (LIFT+.35, 0), (LIFT+.8, -9)))+ring_(t, LIFT+.2, 9, 1.5, 1.6); piv = V(.06, .20, .66); J = xf(J, piv, ring_(t, LIFT+.15, 8, 1.7, 1.8), sw*q, 0, (tug+gx, 0, tug+up_+walk))
        leg = {k: ring_(t, LIFT+.25+i*.05, .055, 1.9, 1.5) for i, k in enumerate(('L', 'R'))}
        for s_ in 'LR':
            for k, a in (('kn', .3), ('an', 1), ('ft', 1.25)): J[k+s_] = J[k+s_]+q*V(-.6*leg[s_]*a, leg[s_]*a, 0)
        J = relen(J); nod = float(K(t, (8.2, -4), (8.6, -4), (8.85, 1), (9.4, 0), (9.65, -3), (10.0, 1), (10.4, 4), (10.8, 2), (LIFT, 0), (LIFT+.4, 7)))
        b.pose(J, um(q), headrot=(nod, float(K(t, (8.2, 6), (9.3, 5), (9.6, -2), (10.6, -3), (LIFT+.4, 0)))-sw*q*.6, float(K(t, (8.2, -6), (9.2, -5), (9.45, 0), (10.7, 0)))), frame=f)
        h.pose(up=float(K(t, (8.2, 32), (8.6, 34), (9.4, 27), (10.6, 22), (BITE+.02, 22), (BITE+.10, 48), (LIFT+.3, 24), (13, 20))), blink=max(blinks(t, 8.46, 9.32, 10.62, LIFT+.62), 0), look=K(t, (8.2, (-9, 8)), (9.15, (-9, 8)), (9.3, (0, 0)), (BITE+.02, (0, 0)), (BITE+.11, (25, 3)), (LIFT+.16, (25, 3)), (LIFT+.30, (0, 0))), brow=K(t, (8.2, (.0, .6)), (8.7, (-.1, .5)), (9.4, (-.3, .3)), (9.75, (.1, 1)), (10.5, (-.2, .4)), (BITE+.02, (-.2, .4)), (BITE+.12, (.9, .9)), (LIFT+.4, (-.35, -.35))), tilt=(7, 3), smirk=float(K(t, (8.9, .0), (9.3, .25), (10.5, .2), (10.9, 0))), frown=float(K(t, (LIFT, .1), (LIFT+.4, .55))), frame=f, **lips(MILO, t))
        at = b.T['chest_']@np.r_[V(.150, .150, -.330), 1]; at = at[:3]; off = K(t, (10.12, (1.55, .35, .10)), (10.70, (.24, .05, .13)), (10.80, (.24, .05, .14)), (BITE, (0, 0, 0)))
        H.bite(at+off, yaw=float(K(t, (10.1, -72), (10.8, -62), (LIFT, -62), (LIFT+.6, -66))), pitch=float(K(t, (10.1, 2), (10.75, -4), (BITE, 9), (LIFT, 9), (LIFT+.35, -5), (LIFT+.6, 3)))+1.5*walk*30, roll=float(K(t, (BITE-.05, 0), (BITE+.08, -7), (LIFT, 0))), frame=f)
        H.pose(look=K(t, (10.2, (-4, -10)), (BITE+.2, (-4, -10)), (LIFT+.1, (-22, 0))), blink=blinks(t, 10.86, LIFT+.45), frame=f)
        # the phone slides out of the hoodie pocket
        Mk = b.T['chest_']@np.array(Matrix.LocRotScale(Vector((.03, -.150, -.735)), Euler((math.radians(4), math.radians(10), 0)), None)); ph.hide_render = t < DROP-1e-6; ph.keyframe_insert('hide_render', frame=f)
        if t >= DROP-1e-6:
            if M0 is None: M0 = Mk.copy(); c0 = M0[:3, 3].copy()
            d = t-DROP; T_ = PHLAND-DROP; end = V(c0[0]-.10, c0[1]-.30, .014)
            if d < T_: u = d/T_; p = c0+(end-c0)*V(u, u, u*u*.85+u*.15)
            else: e_ = d-T_; p = end+V(.03*min(1, e_*4), 0, .045*max(0, math.sin(math.pi*min(1, e_/.17))))
            R_ = np.array(Matrix(M0).to_quaternion().slerp(Euler((math.radians(-78), 0, math.radians(-14))).to_quaternion(), float(K(d, (0, 0), (T_, .94), (T_+.17, 1)))).to_matrix()); Mk = np.eye(4); Mk[:3, :3] = R_; Mk[:3, 3] = p
        place(ph, Mk, f)
        u = float(K(t, (8.2, 0), (9.9, .12), (10.9, 1))); w = float(K(t, (11.95, 0), (12.95, 1))); setcam(V(.02+.20*u+.10*w, -2.40-.72*u+.75*w, .86-.02*u-.18*w)+hand(t), V(.0+.24*u+.06*w, 0, .84+.06*u-.42*w)+hand(t, .7), 46-3*u, 3.2, f)
for i, e in enumerate(CROWD):
    x0, y0, _ = e.location; face = math.degrees(math.atan2(x0-.1, y0))*-.9
    for f in frames:
        t = f/FPS; j = LAND+.07+.05*i; hop = .10*max(0, math.sin(math.pi*np.clip((t-j)/.24, 0, 1))); l2 = LIFT+.12+.06*i; hop += .05*max(0, math.sin(math.pi*np.clip((t-l2)/.2, 0, 1)))
        e.location = (x0, y0+.10*float(K(t, (j, 0), (j+.3, 1))), hop); e.rotation_euler = (math.radians(-7*float(K(t, (j, 0), (j+.16, 1), (j+.8, .25)))-3*float(K(t, (l2, 0), (l2+.2, 1), (l2+.9, .3)))), math.radians(1.6*math.sin(t*1.7+i*1.9)), math.radians(face*(.55+.45*float(K(t, (j, 0), (j+.25, 1))))+4*math.sin(t*.9+i*2.3)))
        e.scale = (1, 1, 1+.010*math.sin(t*2.6+i)); [e.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
c_ = sc.cycles
for kv in os.environ.get('OPT', '').split():
    k, v = kv.split('='); setattr(c_, k, type(getattr(c_, k))(float(v) if not isinstance(getattr(c_, k), str) else v))
t0 = time.time(); n = 0
for f in range(r0, r1, STEP):
    p = f'{OUT}/f{f:04d}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); shot(p+'.tmp.png'); os.replace(p+'.tmp.png', p); n += 1; print('FRAME', f, round((time.time()-t0)/n, 1), flush=True)
