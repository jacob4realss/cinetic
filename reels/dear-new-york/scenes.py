"""Every shot of the film. usage: scenes.py <shot> out_dir width spp step [first last]   (frames count from the start of the film)"""
from rig import *; import nyc as NY; from nyc import nyc; from plan import SHOTS, at
A = sys.argv; NAME, OUT, WI, SPP, STEP = A[1], A[2], int(A[3]), int(A[4]), int(A[5]); FI, LA = (int(A[6]), int(A[7])) if len(A) > 6 else (None, None)
f0, D = SHOTS[NAME]; S = Shot(OUT, WI, SPP, f0, D, FI, LA); L = lambda i: at(NAME, i)      # L(cue) = when a line starts inside this shot
rad = math.radians
# ---------------------------------------------------------------- the flat
FL = -.44; SEATED = lib(hip=(0, .06, .165), chest=(0, .16, .52), neck=(0, .14, .665), head=(0, .085, .935), sh=(.165, .14, .665), el=(.31, .06, .43), wr=(.20, -.16, .27), hd=(.14, -.22, .23), th=(.090, .02, .155), kn=(.150, -.43, .17), an=(.155, -.44, -.30), ft=(.165, -.58, -.36))
def flat(table=True):
    lounge(); wd = mat('floor', '4b3527', .5, coat=.15, bump=[(24, .25, .006, (.08, 1, 1))]); bx((0, 0, FL-.05), (5, 4, .05), wd, .01); rug = mat('rug', '7a3b3e', 1, sheen=.7, bump=[(130, .7, .008, (1, 1, 1))]); bx((0, -1.15, FL+.012), (1.35, .85, .016), rug, .012)
    for sx in (-1, 1): sculpt('arm', lambda P: box(P, (sx*1.30, -.05, .02), (.13, .56, .34), .12)+.006*noise3(P, 6, 7), (sx*1.30-.2, -.7, -.4), (sx*1.30+.2, .6, .45), .025, bpy.data.materials['velvet'], 2)
    if table:
        t = mat('ctbl', '7a5233', .4, coat=.3, bump=[(16, .2, .004, (.1, 1, 1))]); bx((0, -1.25, -.09), (.72, .34, .028), t, .02)
        for x in (-.62, .62):
            for y in (-.24, .24): bx((x, -1.25+y, -.28), (.028, .028, .17), t, .01)
def mv(J, d): return {k: v+V(*d) for k, v in J.items()}
def look_at_phone(t): return 0
if NAME == '2a':        # his phone on the table, one buzz
    flat(); TB = -.062
    ph, scr = handset('phone', chat_screen(), 1.15, .078, .163); ph.rotation_mode = 'XYZ'
    im = Image.new('RGBA', (660, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 652, 412), 70, fill=(58, 62, 88, 255)); d.polygon([(10, 340), (10, 412), (90, 412)], fill=(58, 62, 88, 255)); thumb(d, 330, 222, 205)
    m = picture('bub', im, 1.25); N = m.node_tree; T = next(n for n in N.nodes if n.type == 'TEX_IMAGE'); N.links.new(T.outputs[1], N.nodes['Principled BSDF'].inputs['Alpha']); bub = card('bub', .118, .075, m, -.0125, ph)
    noodles((-.215, -1.13, TB), 25, name='c1', sc=1.15); noodles((.235, -1.40, TB), -40, fork=False, name='c2', sc=1.15); c3 = noodles((.24, -1.05, TB+.09), 65, 96, False, 'c3', 1.15)
    light('AREA', (-.9, -1.9, 1.0), 26, 'ffc58a', .5, target=(0, -1.25, 0)); light('AREA', (.9, -.7, .9), 16, '5f8cff', .6, target=(0, -1.25, 0))
    TH_ = L('201')+dur('201')*.72
    for f, t in S.frames():
        z = math.exp(-((t-TH_)/.20)**2)+math.exp(-((t-TH_-.36)/.12)**2); ph.location = (.006*z*math.sin(t*150)+.004, -1.25, TB+.011); ph.rotation_euler = (rad(-90), 0, rad(-7+1.6*z*math.sin(t*131)+1.5*float(K(t, (TH_, 0), (TH_+.4, 1))))); [ph.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler')]
        q = max(.001, pop(t-TH_)); bub.location = (-.013, 0, -.028); bub.scale = (q, 1, q); bub.keyframe_insert('scale', frame=f); u = float(K(t, (0, 0), (D, 1))); setcam(V(-.10+.10*u, -1.76+.05*u, .86-.16*u)+hand(t, .5), V(.005, -1.235, TB), 50+4*u, 4.5, f)
if NAME in ('2b', '2d'):
    flat(False); h, b = milo(); U1 = dict(tg=V(0, 0, 1), sn=V(0, -1, .1), ha=V(0, -.6, 1), fa=V(0, -.6, 1)); glow = light('AREA', (.02, -.42, .50), 3.2, '8fb4ff', .16, target=(0, -.06, .95))
    a, c = ('202', None) if NAME == '2b' else ('204', None)
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); br = .004*math.sin(t*2.2); J = {k: v.copy() for k, v in SEATED.items()}
        for k in ('chest', 'neck', 'head', 'shL', 'shR'): J[k] = J[k]+V(.004*drift(t*.6), 0, br)
        n = beats(t, ta, a)
        if NAME == '2b':       # eyes on the phone, then flat to us
            up = float(K(t, (ta-.30, 0), (ta+.05, 1))); mid_ = ta+CUES[a]['words'][1][0] if len(CUES[a]['words']) > 1 else ta+.8
            hr = (14-15*up+2.6*n, float(K(t, (0, 5), (ta, 3), (mid_, -3), (e, -5))), float(K(t, (0, -6), (ta, 0), (D, 2)))); lk = K(t, (0, (4, -20)), (ta-.36, (4, -20)), (ta-.22, (0, 0)), (e+.25, (0, 0)), (e+.45, (6, -4)))
            h_ = dict(up=float(K(t, (0, 24), (ta-.3, 24), (ta, 36), (e, 30))), blink=blinks(t, ta-.28, e+.22), brow=K(t, (0, (0, 0)), (mid_, (.1, .1)), (mid_+.3, (.2, 1.1)), (e+.3, (-.2, .2))))
            cm = (V(.10, -1.95+.16*t/D, 1.02), V(0, .02, .85), 52)
        else:                  # other side, one shrug
            pk = ta+CUES[a]['words'][5][0]; sh_ = math.exp(-((t-ta-CUES[a]['words'][-2][0])/.20)**2)
            for k in ('shL', 'shR', 'elL', 'elR'): J[k] = J[k]+V(0, 0, .034*sh_)
            hr = (1+2.6*n, float(K(t, (0, -6), (ta+.8, -3), (e, 7), (D, 8))), float(K(t, (0, 12), (ta, 14), (pk-.30, 13), (pk+.10, -20), (D, -22)))); lk = K(t, (0, (16, -16)), (ta, (16, -14)), (pk-.38, (14, -12)), (pk-.22, (-10, 0)), (pk+.10, (-6, 0)), (D, (-6, 0)))
            h_ = dict(up=float(K(t, (0, 26), (ta, 32), (e, 26))), blink=blinks(t, .3, pk-.30, e+.45), brow=K(t, (0, (0, 0)), (pk, (.0, .0)), (pk+.35, (.2, 1.0)), (D, (.1, .8))))
            cm = (V(-.86, -1.62+.10*t/D, 1.0), V(.02, .02, .87), 55)
        b.pose(J, U1, headrot=hr, frame=f); h.pose(tilt=(6, 4), look=lk, smirk=0, frown=.10, frame=f, **h_, **say(t, (a, ta))); setcam(cm[0]+hand(t), cm[1]+hand(t, .7), cm[2], 2.8, f, focus=float(np.linalg.norm(cm[0]-V(0, -.05, .95))))
if NAME == '2c':        # the empty dog bed
    flat(); e = dogbed((.02, -1.15, FL+.028)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data and any(m and m.name == 'ctbl' for m in getattr(o.data, 'materials', []))]
    lead([(.45, -1.55, FL+.04), (.62, -1.42, FL+.04), (.70, -1.62, FL+.045), (.50, -1.70, FL+.05), (.36, -1.58, FL+.04), (.30, -1.78, FL+.04)]); noodles((-.62, -1.02, FL+.03), 10, name='c1', sc=1.2)
    light('AREA', (-1.2, -2.6, .7), 40, 'ffc58a', .6, target=(0, -1.2, FL)); light('AREA', (1.3, -1.0, .8), 26, '5f8cff', .5, target=(0, -1.2, FL)); light('AREA', (.1, -1.3, 1.3), 10, 'ffe2b8', .3, target=(0, -1.2, FL))
    for f, t in S.frames():
        u = float(K(t, (0, 0), (D, 1))); setcam(V(-.28+.34*u, -2.95+.42*u, .30-.08*u)+hand(t), V(.02, -1.15, FL+.26)+hand(t, .7), 36, 3.2, f)
if NAME == '2e':        # the ceiling's point of view
    flat(); h, b = milo(); R = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0.]]); O_ = V(-.36, -.20, .285)
    LIE = lib(chest=(0, .10, .49), hip=(0, .075, .115), neck=(0, .07, .625), head=(0, .045, .895), sh=(.165, .09, .635), el=(.335, .02, .41), wr=(.15, -.13, .29), hd=(.07, -.155, .27), th=(.088, .055, .10), kn=(.135, .0, -.21), an=(.115, .06, -.52), ft=(.135, -.09, -.60))
    LIE.update(elR=V(-.36, .06, .42), wrR=V(-.47, .10, .20), hdR=V(-.50, .10, .11)); LIE = relen(LIE); Z = V(0, 0, 1); bpy.data.objects['dogbed'] if 'dogbed' in bpy.data.objects else dogbed((-.55, -1.95, FL+.028))
    noodles((-.30, -1.22, -.062), 25, name='c1', sc=1.15); noodles((.05, -1.33, -.062), -40, False and 1, False, 'c2', 1.15); noodles((.34, -1.18, -.062), 100, name='c3', sc=1.15); pil = sculpt('pillow', lambda P: box(P, (.62, -.20, .10), (.20, .30, .055), .055)+.008*noise3(P, 8, 3), (.35, -.55, 0), (.9, .15, .22), .012, mat('pil', 'd8c7a6', .95, sheen=.5, bump=[(140, .3, .003, (1, 1, 1))]), 2)
    light('AREA', (-.4, -1.7, 2.0), 46, 'ffc58a', .8, target=(.2, -.2, .3)); light('AREA', (1.5, .2, 2.0), 40, '7fa2ff', .8, target=(.3, -.2, .3)); a = '206'
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); br = .007*math.sin(t*2.0); J = {k: v.copy() for k, v in LIE.items()}
        for k in ('chest', 'neck', 'wrL', 'hdL', 'elL'): J[k] = J[k]+V(0, -br*(1 if k != 'neck' else .3), 0)
        J = {k: R@v+O_ for k, v in J.items()}; n = beats(t, ta, a)
        b.pose(J, dict(all=Z, tg=Z, sn=Z, ha=V(0, .2, 1), fa=V(0, .2, 1)), headrot=(-2+1.6*n, float(K(t, (0, 5), (ta, 0), (e, -4), (D, -4))), float(K(t, (0, -7), (ta-.2, 0), (D, 0)))), frame=f)
        h.pose(up=float(K(t, (0, 30), (ta, 34), (e, 26), (D, 24))), blink=blinks(t, .9, ta-.25, e+.35), look=K(t, (0, (-8, 4)), (ta-.35, (-8, 4)), (ta-.2, (0, 0))), brow=K(t, (0, (.2, .2)), (e, (-.2, -.1))), tilt=(6, 4), frown=.12, frame=f, **say(t, (a, ta)))
        u = float(K(t, (0, 0), (D, 1))); c = V(.10+.34*u, -.34+.13*u, 3.35-1.42*u); setcam(c+hand(t, .6), c*V(1, 1, 0)+hand(t, .4)*V(1, 1, 0), 46, 3.2, f, focus=c[2]-.48); cam_down(-90+2.5*(1-u), f)
# ---------------------------------------------------------------- the arrest
if NAME == '1a':
    nyc(); from horse import Horse
    h, b = milo(); H = Horse(); H.root.rotation_mode = 'XYZ'; a = '102'
    for f, t in S.frames():
        NY.TRAIN.location.x = 9-2.6*t; NY.TRAIN.keyframe_insert('location', frame=f)
        ta = L(a); calm = .30+.70*float(K(t, (1.3, 0), (3.6, 1))); wk = .018*calm*math.sin(2*math.pi*1.05*t); rise = .22*float(K(t, (0, 0), (2.6, 1))); sw = 6*calm*math.sin(2*math.pi*.42*t+.6); J = xf(HANG, V(.06, .20, .66), 4*math.sin(2*math.pi*.42*t+2), sw, 0, (0, 0, .66+rise+wk))
        for i, s_ in enumerate('LR'):
            g = .045*math.sin(2*math.pi*.84*t+i*1.9)
            for k, w in (('kn', .3), ('an', 1), ('ft', 1.25)): J[k+s_] = J[k+s_]+V(-.4*g*w, g*w, 0)
        J = relen(J); n = beats(t, ta, a)
        b.pose(J, um(1), headrot=(5+2*n, -sw*.75, float(K(t, (0, -4), (.8, 0), (2.9, 0), (3.2, 13), (4.2, 13), (ta-.25, 0)))), frame=f)
        h.pose(up=float(K(t, (0, 26), (ta-.2, 28), (ta+.3, 24))), blink=blinks(t, .55, 3.0, ta-.28, ta+1.35), look=K(t, (0, (0, 0)), (2.95, (0, 0)), (3.12, (24, 2)), (4.2, (24, 2)), (ta-.3, (22, 2)), (ta-.12, (0, 0))), brow=K(t, (0, (-.2, -.2)), (3.1, (.2, .5)), (ta, (-.2, -.1))), tilt=(6, 4), frown=.30, frame=f, **say(t, (a, ta)))
        p = b.T['chest_']@np.r_[V(.150, .150, -.330), 1]; H.bite(p[:3], yaw=-66+2*math.sin(t*1.3), pitch=2+70*.018*math.cos(2*math.pi*1.05*t), roll=0, frame=f); H.pose(look=K(t, (0, (-20, 0)), (3.3, (-20, 0)), (3.5, (-4, -8)), (4.6, (-4, -8)), (4.8, (-20, 0))), blink=blinks(t, 2.7, 4.7), frame=f)
        u = float(K(t, (1.55, 0), (3.9, 1))); w = float(K(t, (4.4, 0), (D, 1))); hd = V(.02, 0, 1.66+rise*.9); p0 = hd+V(-.10, -1.18, .02); p1 = V(.22, -3.35+.18*w, 1.16); setcam(p0*(1-u)+p1*u+hand(t), (hd+V(-.03, 0, -.02))*(1-u)+V(.27, 0, 1.30)*u+hand(t, .7), 58-13*u, 3.0, f)
for i, e in enumerate(CROWD):
    x0, y0, _ = e.location; face = math.degrees(math.atan2(x0-.1, y0))*-.9
    for f, t in S.frames(): e.rotation_euler = (0, rad(1.6*math.sin(t*1.7+i*1.9)), rad(face+4*math.sin(t*.9+i*2.3))); e.scale = (1, 1, 1+.010*math.sin(t*2.6+i)); [e.keyframe_insert(p, frame=f) for p in ('rotation_euler', 'scale')]
S.render(STEP)
