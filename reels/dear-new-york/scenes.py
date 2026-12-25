"""Every shot of the film. usage: scenes.py <shot> out_dir width spp step [first last]   (frames count from the start of the film)"""
from rig import *; import nyc as NY; from nyc import nyc, boxes, sign; from plan import SHOTS, at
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

# ---------------------------------------------------------------- the coat
if NAME == '3a':
    w_ = S.sc.world.node_tree.nodes['Background'].inputs; w_[0].default_value = (*srgb('2b3a66'), 1); w_[1].default_value = .20
    wall = mat('hall', '41506a', .9, bump=[(60, .12, .003, (1, 1, 1)), (5, .2, .02, (1, 1, 1))]); wd = mat('rail', '6b452b', .45, coat=.3, bump=[(22, .25, .005, (.1, 1, 1))]); ms = mat('hook', 'c19a4e', .28, metal=1); bx((0, .47, 1.3), (3, .06, 2), wall, .01); bx((0, .395, 1.60), (1.1, .022, .075), wd, .012); bx((0, .395, .10), (3, .02, .14), wd, .012); bx((0, -1, -.06), (3, 2, .05), mat('hfl', '3e2a1e', .5, coat=.2), .01)
    for x in (-.62, 0, .62): tube('hook', [(x, .37, 1.63), (x, .30, 1.60), (x, .25, 1.625), (x, .245, 1.675)], [.011, .011, .010, .013], ms, 10, 4)
    c = coat((0, .10, 1.60), 7); r_, em = rollie('roll', .105); r_.parent = c; r_.location = (.158, -.200, -.702); r_.rotation_euler = (rad(78), rad(12), 0); [setattr(o, 'hide_render', o.name.startswith(('roll_a', 'roll_e'))) for o in r_.children]
    tube('tag', [(.62, .24, 1.62), (.63, .22, 1.50), (.60, .23, 1.36)], [.004]*3, mat('lead3', 'b5402f', .7), 8, 4)
    light('AREA', (-1.5, -1.7, 2.3), 125, 'ffc58a', .5, target=(0, .1, 1.1)); light('AREA', (1.6, -.7, 1.7), 40, '5f8cff', .8, target=(0, .1, 1.0)); light('AREA', (.5, -.1, 2.5), 18, 'ffe2b8', .3, target=(0, .1, 1.3))
    DU = stars(46, 3); q = R0(4); P0 = np.c_[q.uniform(-.7, .7, 46), q.uniform(-1.4, -.3, 46), q.uniform(.4, 1.9, 46)]; mo = mat('mote', 'ffdca8', 1, emis=('ffd9a0', 1.1)); [o.data.materials.__setitem__(0, mo) for o in DU[:4]]
    pk = np.array(Euler((0, 0, rad(7))).to_matrix())@V(.150, -.20, -.70)+V(0, .10, 1.60)
    for f, t in S.frames():
        for i, o in enumerate(DU): o.location = P0[i]+V(.05*math.sin(t*.5+i), .04*math.sin(t*.4+2*i), .035*t+.03*math.sin(t*.7+i*3)); o.scale = (.0007+.0006*(i % 3)/2,)*3; o.keyframe_insert('location', frame=f)
        u = float(K(t, (0, 0), (D, 1))); w = float(K(t, (1.5, 0), (D-.2, 1))); setcam(V(-.20+.24*w, -2.60+.55*u+1.05*w, 1.12-.05*w)+hand(t), V(0, .1, 1.02)*(1-w)+pk*w+hand(t, .6), 42+6*w, 3.2, f)
if NAME == '3b':       # the find, in his palm
    flat(False); h, b = milo(); r_, em = rollie('roll', .105); r_.rotation_mode = 'QUATERNION'; [setattr(o, 'hide_render', o.name.startswith('roll_e')) for o in r_.children]
    light('AREA', (-.55, -1.05, 1.35), 12, 'ffd7a4', .35, target=(.05, -.42, .58)); hd = next(o for o, v in b.attach.items() if v[0] == 'haL')
    for f, t in S.frames():
        u = float(K(t, (0, 0), (D, 1))); br = .004*math.sin(t*2.2); J = {k: v.copy() for k, v in SEATED.items()}; J.update(elL=V(.275, -.06, .43), wrL=V(.150, -.33, .555+br), hdL=V(.075, -.405, .572+br)); J = relen(J); b.pose(J, dict(tg=V(0, 0, 1), sn=V(0, -1, .1), haR=V(0, -.6, 1), faR=V(0, -.6, 1), haL=V(0, .30, -1), faL=V(0, 0, 1)), headrot=(20, 3, 4), frame=f)
        h.pose(up=22, blink=blinks(t, 1.15), look=(5, -20), brow=K(t, (0, (0, 0)), (.7, (0, 0)), (1.2, (.1, 1.0))), tilt=(6, 4), frown=.1, frame=f)
        a_, L_ = b.attach[hd]; M = b.T[a_]@b.rest[a_]@L_; Q = np.eye(4); Q[:3, :3] = np.array(Euler((rad(4), rad(6), rad(68+3*math.sin(t*1.2)))).to_matrix()); Q[:3, 3] = (.002, -.0315, -.082); place(r_, M@Q, f)
        c = (M@np.r_[0, -.03, -.085, 1])[:3]; setcam(c+V(-.10+.05*u, -.44+.04*u, .30-.02*u)+hand(t, .5), c+V(.004, .02, .008), 50, 4.0, f)
CIG = V(-.021, -.024, -.146)
def smoking(b, hd, r_, f):      # held between two fingers, lit end out
    a_, L_ = b.attach[hd]; M = b.T[a_]@b.rest[a_]@L_; Q = np.eye(4); Q[:3, :3] = np.array(Euler((rad(8), 0, rad(6))).to_matrix()); Q[:3, 3] = CIG+V(0, -.022, 0); place(r_, M@Q, f); return (M@Q@np.r_[0, -.055, 0, 1])[:3]
if NAME in ('3c', '3d'):
    flat(False); h, b = milo(); r_, em = rollie('roll', .105); r_.rotation_mode = 'QUATERNION'; hd = next(o for o, v in b.attach.items() if v[0] == 'haL'); U1 = dict(tg=V(0, 0, 1), sn=V(0, -1, .1), haR=V(0, -.6, 1), faR=V(0, -.6, 1), haL=V(-1, .15, .25), faL=V(-.6, -.6, .3)); fl = light('POINT', (.3, -.3, .8), .5, 'ff7a30', .02); nS = 120 if NAME == '3c' else 150; ST = stars(nS); q = R0(12); A0 = q.uniform(0, 6.283, nS); RR = q.rand(nS); ZZ = q.rand(nS); B0 = q.rand(nS); SM = Smoke(64)
    prev = []; TIP = {}
    for f, t in S.frames():
        T0 = t+(D if NAME == '3d' else 0) if NAME == '3c' else t+SHOTS['3c'][1]; a = '302' if NAME == '3c' else '303'; ta = L(a); e = ta+dur(a); br = .005*math.sin(t*2.0); J = {k: v.copy() for k, v in SEATED.items()}
        for k in ('chest', 'neck', 'head', 'shL', 'shR'): J[k] = J[k]+V(.004*drift(t*.6), .0, br)
        low = float(K(t, (.10, 0), (1.10, 1))) if NAME == '3c' else 1; dr = .006*drift(t*.8, 3); J.update(elL=V(.325, -.06, .455), wrL=V(.285-.105*(1-low), -.235-.045*(1-low), .665+.115*(1-low)+dr), hdL=V(.262-.125*(1-low), -.275-.025*(1-low), .748+.125*(1-low)+dr)); J = relen(J); n = beats(t, ta, a)
        if NAME == '3c':
            hr = (float(K(t, (0, 2), (.35, -7), (1.2, -5), (ta, 0), (D, -3)))+2.2*n, float(K(t, (0, 2), (ta, -3), (e+.5, 3), (D, 4))), float(K(t, (0, 0), (ta, 3), (e+.55, 3), (e+.9, -10), (D, -9))))
            h.pose(up=float(K(t, (0, 14), (.5, 20), (ta, 28), (e+.8, 40))), blink=blinks(t, .25, ta-.2, e+.5), look=K(t, (0, (0, 2)), (ta-.1, (0, 0)), (e+.40, (0, 0)), (e+.58, (-14, 12)), (D, (-12, 14))), brow=K(t, (0, (-.2, -.2)), (e+.5, (0, 0)), (e+1.0, (.6, .9))), tilt=(6, 4), frown=.12, frame=f, **{k: max(v, dict(oo=.8, jaw=.16).get(k, 0)*float(K(t, (.10, 0), (.28, 1), (.95, 1), (1.2, 0)))) for k, v in say(t, (a, ta)).items()})
        else:
            dive = float(np.clip((t-(D-.95))/.95, 0, 1)**2.1); hr = (float(K(t, (0, -4), (.8, -2), (ta, 0), (D, -3)))+2.2*n, float(K(t, (0, 4), (1.2, 0), (D, 0))), float(K(t, (0, -8), (.85, 0))))
            h.pose(up=float(K(t, (0, 38), (.9, 44), (ta, 32), (e, 30), (D-.7, 32), (D-.25, 62))), blink=blinks(t, .55, ta-.16), look=K(t, (0, (-10, 10)), (.52, (-10, 10)), (.68, (0, 0))), brow=K(t, (0, (.5, .8)), (.8, (.6, .6)), (ta, (-.1, -.1)), (e, (-.2, .3))), tilt=(6, 4), galaxy=float(K(t, (.62, 0), (1.45, 1))), spin=1.5*t+4.5*max(0, t-(D-1.0))**2, frown=.12, frame=f, **say(t, (a, ta)))
        b.pose(J, U1, headrot=hr, frame=f); tip = smoking(b, hd, r_, f); TIP[f] = tip; fl.location = tip+V(0, -.02, .01); fl.data.energy = .22+.05*math.sin(t*9)+.03*math.sin(t*23); fl.keyframe_insert('location', frame=f); fl.data.keyframe_insert('energy', frame=f)
        bpy.context.view_layer.update(); Hm = np.array(h.root.matrix_world); mo = (Hm@np.r_[0, -.150, MZ, 1])[:3]; ey = (Hm@np.r_[EYE[0], EYE[1]-ER, EYE[2], 1])[:3]
        u = float(K(t, (0, 0), (D, 1)))
        if NAME == '3c': cp = V(.10-.04*u, -2.02+.12*u, 1.0)+hand(t); ct = V(.03, .02, .885+.035*float(K(t, (e, 0), (D, 1))))+hand(t, .7); setcam(cp, ct, 48, 2.8, f, focus=float(np.linalg.norm(cp-V(.02, -.06, .95))))
        else:
            c0 = V(.02, -1.46+.20*u, .985)+hand(t); t0_ = V(.0, 0, .945); pe = ey+V(0, -.120, 0); cp = c0*(1-dive)+pe*dive; tq = float(np.clip((t-(D-1.15))/.70, 0, 1)); tq = tq*tq*(3-2*tq); ct = t0_*(1-tq)+ey*tq; setcam(cp, ct, 55, 2.8 if dive < 1 else 8, f, focus=float(np.linalg.norm(cp-ey))+.004)
        # smoke: a slow ribbon from the tip, one long breath from the mouth in 3c
        for i in range(24):
            p_ = 2.4; ph = (T0/p_+i/24) % 1; bt = t-ph*p_; bz = ph*.62; SM.set(i, tip+V(.035*math.sin(bz*13-T0*1.6)*bz*1.8, .02*math.sin(bz*9+T0), .012+bz), .022+.11*ph, .55*min(1, ph*9)*(1-ph)**1.3, cp, f, ph*4)
        for i in range(40):
            if NAME == '3c':
                b_ = .22+.80*i/40; ag = t-b_; q1 = 1-math.exp(-max(0, ag)*1.9); g = 1 if ag > 0 else 0; d_ = V(-.20-.26*RR[i], -.26, -.05+.16*ZZ[i]); p = V(0, -.07, .90)*0+mo*1+d_*q1+V(.02*math.sin(ag*1.3+i), 0, .075*max(0, ag)); al = g*.34*min(1, ag*8)*math.exp(-max(0, ag)*.62); sz = .030+.20*q1
            else: ag = t+2.6+RR[i]; p = mo+V((RR[i]-.5)*.9, .10+.35*ZZ[i], .02+.30*B0[i]+.05*t); al = .16*math.exp(-t*.9); sz = .34
            SM.set(24+i, p, sz, al, cp, f, t)
        # the smoke turns into stars that start to circle him
        for i, o in enumerate(ST):
            bo = (e+.10+1.4*B0[i]) if NAME == '3c' else -1.6+1.5*B0[i]; ag = t-bo; g = float(K(ag, (0, 0), (.45, 1))); R_ = .19+.36*RR[i]; an = A0[i]+.55*T0*(.35/R_)**.7+.5*math.sin(ag*.8+i); hz = .80+.55*ZZ[i]
            orb = V(.0+R_*math.cos(an)*1.05, .05+R_*math.sin(an)*.75, hz+.03*math.sin(T0*1.3+i)); src = mo+V((RR[i]-.5)*.30, -.16, .05+.22*ZZ[i]); m = float(K(ag, (0, 0), (1.7, 1))); o.location = src*(1-m)+orb*m
            z_ = (.0016+.0034*RR[(i*7) % nS]**3)*g*(1+.35*math.sin(T0*7+i*2.1)); near = float(np.linalg.norm(np.array(o.location)-cp)); z_ *= float(np.clip((near-.25)/.25, 0, 1)); o.scale = (max(z_, 1e-5),)*3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- New York, 1920
FALLN = lib(hip=(0, .05, .12), chest=(0, .13, .48), neck=(0, .11, .625), head=(0, .06, .90), sh=(.165, .10, .635), el=(.375, .05, .56), wr=(.555, -.02, .70), hd=(.62, -.05, .78), th=(.088, .03, .11), kn=(.150, -.22, .28), an=(.21, -.50, .32), ft=(.22, -.56, .46))
LAND = 1.30
def sitting(b, h, t, br=0, **k): J = {q: v.copy() for q, v in SIT.items()}; [J.__setitem__(q, J[q]+V(.004*drift(t*.6), 0, br)) for q in ('chest', 'neck', 'head', 'shL', 'shR')]; return J
if NAME == '4a':
    nyc(); h, b = milo(); a = '401'; dm = Smoke(26, 'd9c3a4', 9)
    for f, t in S.frames():
        NY.TRAIN.location.x = 3-2.4*t; NY.TRAIN.keyframe_insert('location', frame=f); ta = L(a); e = ta+dur(a); d = t-LAND; n = beats(t, ta, a)
        if d < 0: z = -d*8.4; J = xf(FALLN, (0, 0, .4), 2*math.sin(t*34), 2.4*math.sin(t*31), 0, (0, 0, z)); hr = (-14, 5*math.sin(t*34), 0)
        else:
            q = float(K(d, (0, 0), (.17, .8), (.42, 1))); J = mix(FALLN, SIT, q); hop = .045*max(0, math.sin(math.pi*np.clip((d-.08)/.17, 0, 1))); sq = -.085*math.exp(-d*9)*math.cos(d*17); br = .005*math.sin(t*2.2)*min(1, d); w = dict(chest=.7, neck=1, head=1.05, shL=1, shR=1, elL=.6, elR=.6)
            for k in J: J[k] = J[k]+V(0, 0, hop*(1 if k[:2] not in ('an', 'ft', 'kn') else 1.2)+(sq+br)*w.get(k, 0))
            for s_, ph in (('L', 0), ('R', .04)):
                fl = .09*max(0, math.sin(math.pi*np.clip((d-.02-ph)/.26, 0, 1))); [J.__setitem__(k+s_, J[k+s_]+V(0, 0, fl*(.4 if k == 'kn' else 1))) for k in ('kn', 'an', 'ft')]
            hr = (-14*math.exp(-d*8)+26*math.exp(-d*6)*math.sin(d*15)+2.2*n+float(K(t, (LAND+.5, 0), (LAND+.9, -4), (ta, 0))), ring_(t, LAND, 5, 3, 5)+float(K(t, (ta-.1, 0), (e, 5))), float(K(t, (LAND+.55, 0), (LAND+.85, -20), (LAND+1.15, -18), (LAND+1.45, 16), (ta-.18, 14), (ta+.05, 0))))
        b.pose(relen(J), SITU, headrot=hr, frame=f); sh = float(K(t, (LAND-.03, 0), (LAND+.05, 1), (LAND+.22, 1), (LAND+.42, 0))); wd = 1 if d < 0 else math.exp(-d*9)
        m = say(t, (a, ta)); m['jaw'] = max(m['jaw'], .7*wd); h.pose(up=float(K(t, (LAND, 60), (LAND+.4, 36), (ta, 26))), blink=max(sh, blinks(t, LAND+.62, LAND+1.22, ta-.1)), look=K(t, (LAND+.45, (0, 0)), (LAND+.60, (-22, 4)), (LAND+1.12, (-22, 4)), (LAND+1.27, (22, 5)), (ta-.28, (22, 5)), (ta-.12, (0, 0))), brow=K(t, (LAND, (1, 1)), (LAND+.4, (0, 0)), (ta, (0, 0)), (e, (.1, .7))), tilt=(6, 4), frown=.15, frame=f, **m)
        shk = V(ring_(t, LAND, .020, 9, 9), 0, ring_(t, LAND, .038, 8, 8)); u = float(K(t, (LAND+.3, 0), (D, 1))); cp = V(.06, -2.95+.62*u, .55+.12*u)+shk+hand(t); setcam(cp, V(.0, 0, .62+.06*u)+shk*.8+hand(t, .7), 38+3*u, 3.2, f, focus=float(np.linalg.norm(cp-V(0, -.05, .85))))
        for i in range(26): an = i*2.4; ag = d-.01*(i % 5); q1 = 1-math.exp(-max(0, ag)*3.2); r1 = .30+(.55+.35*((i*7) % 5)/5)*q1; dm.set(i, V(r1*math.cos(an), r1*math.sin(an)*.9, .04+.10*q1+.06*max(0, ag)), .10+.36*q1, (.55 if ag > 0 else 0)*math.exp(-max(0, ag)*2.0), cp, f, t)
if NAME == '4b':
    from walter import Walter
    nyc(); W_ = Walter(); a = '402'
    for f, t in S.frames():
        NY.TRAIN.location.x = -9+2.6*t; NY.TRAIN.keyframe_insert('location', frame=f); ta = L(a); e = ta+dur(a); w2 = ta+CUES[a]['words'][1][0]
        hop = .020*max(0, math.sin(math.pi*np.clip((t-ta)/.26, 0, 1)))+.034*max(0, math.sin(math.pi*np.clip((t-w2-.12)/.36, 0, 1)))+.003*math.sin(t*3); shake = 8*math.sin((t-ta)*2*math.pi*2.7)*float(K(t, (ta-.03, 0), (ta+.06, 1), (ta+.30, 1), (ta+.52, 0)))
        W_.pose(bob=hop, lean=float(K(t, (0, -.01), (w2, -.012), (w2+.4, .022), (D, .012))), lift=.012*drift(t)+float(K(t, (w2-.1, 0), (w2+.05, -.02), (w2+.40, .075), (D, .05))), hrot=(float(K(t, (0, 2), (w2, 6), (w2+.4, -6), (D, -3)))+1.5*beats(t, ta, a), float(K(t, (0, 3), (w2, -2), (w2+.5, 8), (D, 6))), shake), frame=f)
        W_.h.pose(up=float(K(t, (0, 50), (w2, 46), (w2+.4, 64), (D, 58))), blink=blinks(t, w2-.08, D-.25), look=(0, -2), brow=K(t, (0, (.5, .5)), (w2, (.2, .2)), (w2+.35, (1.2, 1.2)), (D, (.95, .95))), tilt=(5, 5), smile=float(K(t, (0, .8), (ta, .5), (w2+.4, .75), (e, .7), (e+.35, 1.1))), frame=f, **say(t, (a, ta))); u = float(K(t, (0, 0), (D, 1))); setcam(V(0, -2.12+.16*u, .96)+hand(t), V(0, 0, .875)+hand(t, .7), 50, 3.0, f, focus=1.95-.16*u)
if NAME == '4c':
    nyc(); h, b = milo(); a = '403'
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); n = beats(t, ta, a); w2 = ta+CUES[a]['words'][1][0]; b.pose(sitting(b, h, t, .004*math.sin(t*2.3)), SITU, headrot=(-3+2.4*n+float(K(t, (w2-.3, 0), (w2, 4), (e, 1))), float(K(t, (0, 2), (ta, 6), (w2, 6), (e, -3))), float(K(t, (0, 9), (w2-.35, 8), (w2, 0)))), frame=f)
        h.pose(up=float(K(t, (0, 34), (ta, 30), (w2, 26), (e, 24))), blink=blinks(t, .25, w2-.24, e+.28), look=K(t, (0, (14, -2)), (w2-.42, (14, -2)), (w2-.26, (0, 0))), brow=K(t, (0, (0, 0)), (ta+.2, (.1, 1.0)), (w2, (.0, .8)), (e, (-.2, .1))), tilt=(6, 4), frown=.12, frame=f, **say(t, (a, ta))); u = float(K(t, (0, 0), (D, 1))); setcam(V(.10, -1.92+.20*u, .98)+hand(t), V(0, 0, .86)+hand(t, .7), 50, 2.8, f, focus=1.86-.20*u)
def loaf(p, L_=.15, r=.055, rz=0, kind=0, n='loaf'):
    m = mat('bread', 'c98243', .65, sss=.1, bump=[(70, .5, .005, (1, 1, 1)), (18, .4, .010, (1, 1, 1))]); m2 = mat('bread2', '9a5a2b', .6, sss=.1, bump=[(80, .5, .005, (1, 1, 1)), (20, .4, .010, (1, 1, 1))])
    g = (lambda P: ell(P, (0, 0, r*.7), (L_, r*1.15, r))+.0035*np.sin(P[:, 0]*95+P[:, 1]*60)*np.clip((P[:, 2]-r*.9)/.02, 0, 1)) if kind == 0 else (lambda P: ell(P, (0, 0, r*.8), (r*1.7, r*1.7, r))+.004*np.sin(3*np.arctan2(P[:, 1], P[:, 0]))*np.clip((P[:, 2]-r)/.02, 0, 1))
    k = f'{n}{kind}{L_}'; me = bpy.data.meshes.get(k)
    if me is None: o = sculpt(k, g, (-L_*1.15, -.13, -.02), (L_*1.15, .13, .15), .006, m if kind == 0 else m2, 2); me = o.data; me.name = k
    else: o = bpy.data.objects.new('loaf', me); bpy.context.scene.collection.objects.link(o)
    o.location = p; o.rotation_euler = (0, 0, rad(rz)); return o
CT = .245      # counter height, elbows rest on it
def warm_world(c='ffdfb4', s_=.30): w = S.sc.world.node_tree.nodes['Background'].inputs; w[0].default_value = (*srgb(c), 1); w[1].default_value = s_
def bakery(side):
    """side 'cust': we look at the customer with the shop window behind. side 'shop': we look at the baker and her shelves."""
    warm_world(); wd = mat('ctr', '7b4a2c', .35, coat=.4, bump=[(20, .2, .004, (.1, 1, 1))]); wl = mat('bwall', 'cfe0d2', .8, bump=[(30, .1, .003, (1, 1, 1))]); cr = mat('btrim', 'f0e6d0', .5); bx((0, -.52, CT-.030), (1.6, .20, .030), mat('marble', 'efe9df', .15, coat=.6), .012); bx((0, -.52, CT-.50), (1.55, .16, .44), wd, .02)
    if side == 'cust':
        gl = mat('dayglass', 'fff2d8', .3, emis=('ffe6bb', 1.5)); bx((0, 2.6, 1.0), (4, .05, 2.2), wl, .01); bx((-.15, 2.52, 1.05), (.92, .02, .78), gl, 0); bx((1.35, 2.52, .85), (.34, .02, 1.1), gl, 0)
        for x in (-1.07, -.46, .16, .77): bx((x, 2.49, 1.05), (.022, .03, .80), cr, .01)
        for z in (.25, 1.05, 1.85): bx((-.15, 2.49, z), (.94, .03, .022), cr, .01)
        I = Image.new('RGBA', (1200, 300), (0, 0, 0, 0)); ImageDraw.Draw(I).text((600, 150), 'BAKERY', font=F_(230), fill=(150, 50, 30, 255), anchor='mm'); I = I.transpose(Image.FLIP_LEFT_RIGHT); m = picture('bksign', I, .15, .6); T = m.node_tree; tx = next(n for n in T.nodes if n.type == 'TEX_IMAGE'); T.links.new(tx.outputs[1], T.nodes['Principled BSDF'].inputs['Alpha']); c = card('bks', 1.5, .375, m); c.location = (-.15, 2.44, 1.52)
        bx((-1.05, 2.2, .1), (.75, .25, .30), wd, .02); [loaf((-1.55+.30*i, 2.2, .41), .13, .055, 20*(i % 2), i % 2) for i in range(5)]; light('AREA', (-.2, 2.3, 1.7), 70, 'ffe3b5', 1.4, target=(0, 0, .8))
    else:
        bx((0, 1.25, 1.0), (4, .05, 2.2), wl, .01)
        for z in (.52, .93, 1.34): bx((0, 1.02, z), (1.5, .17, .020), wd, .008); [loaf((-1.3+.30*i+.03*((i*7+int(z*10)) % 3), 1.0, z+.02), .13, .055, 10*((i*3+int(z*9)) % 5-2), (i+int(z*10)) % 2) for i in range(10)]
        for x in (-1.0, 0, 1.0): bx((x, 1.10, .95), (.02, .05, .62), wd, .006)
    light('AREA', (-1.3, -1.8, 1.7), 78, 'ffe2b8', .9, target=(0, 0, .85)); light('AREA', (1.6, -1.0, 1.2), 30, 'bcd4ff', 1.0, target=(0, 0, .85)); light('AREA', (.6, 1.0, 1.9), 34, 'ffd9a0', .5, target=(0, .05, .95))
STANDN = lib(hip=(0, .06, .115), chest=(0, .10, .49), neck=(0, .070, .622), head=(0, .030, .897), sh=(.165, .09, .605), el=(.285, -.14, .40), wr=(.205, -.44, .315), hd=(.135, -.52, .292), th=(.088, .04, .10), kn=(.10, .0, -.25), an=(.11, .05, -.55), ft=(.12, -.07, -.62))
UPN = dict(tg=V(0, -1, .1), sn=V(0, -1, .1), ha=V(0, .1, 1), fa=V(0, 0, 1))
def talk(J, t): J = {k: v.copy() for k, v in J.items()}; [J.__setitem__(q, J[q]+V(.004*drift(t*.6), 0, .004*math.sin(t*2.2))) for q in ('chest', 'neck', 'head', 'shL', 'shR')]; return J
def in_hand(b, o, f, side='L', off=(0, -.0535, -.092), flip=True, ry=0):
    hd = next(q for q, v in b.attach.items() if v[0] == 'ha'+side); a_, L_ = b.attach[hd]; Q = np.eye(4); Q[:3, :3] = np.array(Euler((0, rad(180 if flip else 0)+rad(ry), 0)).to_matrix()); Q[:3, 3] = off; place(o, b.T[a_]@b.rest[a_]@L_@Q, f)
if NAME in ('4d', '4f', '4h'):
    bakery('cust'); h, b = milo(); a = {'4d': '404', '4f': '406', '4h': '408'}[NAME]; ph = phone('phone') if NAME != '4h' else None
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); n = beats(t, ta, a); J = talk(STANDN, t); U1 = dict(UPN); r_ = float(K(t, (.10, 0), (.75, 1))) if NAME == '4d' else (float(K(t, (0, 1), (ta+.1, 1), (e+.2, .35))) if NAME == '4f' else 0)
        if NAME != '4h': J.update({k: J[k]*(1-r_)+v*r_ for k, v in dict(elL=V(.300, -.14, .43), wrL=V(.262, -.335, .640), hdL=V(.250, -.360, .735)).items()}); U1.update(haL=V(0, .1, 1)*(1-r_)+V(-.12, 1, .15)*r_, faL=V(0, 0, 1)*(1-r_)+V(0, 1, .4)*r_)
        b.pose(relen(J), U1, headrot=(1+2.4*n+(float(K(t, (0, 8), (.6, 0))) if NAME == '4d' else float(K(t, (0, 0), (e+.05, 0), (e+.4, 6))) if NAME == '4f' else 0), float(K(t, (0, -4), (ta, 3), (D, 5))), float(K(t, (0, 5), (ta, 0), (D, -3)))), frame=f)
        if ph: in_hand(b, ph, f)
        h.pose(up=float(K(t, (0, 26), (ta, 32), (e, 25))), blink=blinks(t, .22, ta-.2 if ta > .5 else 9, e+.25), look=K(t, (0, (0, -14) if NAME == '4d' else (0, 0)), (.45, (0, -10) if NAME == '4d' else (0, 0)), (.62, (0, 0)), (e+.15, (0, 0)), (e+.30, (10, -14) if NAME == '4f' else (0, 0))), brow=K(t, (0, (0, 0)), (ta, (.1, .1)), (e, (.1, .8) if NAME == '4d' else (-.2, -.1))), tilt=(6, 4), frown=.12, frame=f, **say(t, (a, ta)))
        z0 = {'4d': 0, '4f': .22, '4h': .30}[NAME]; u = float(K(t, (0, 0), (D, 1))); cp = V(-.06, -2.12+z0+.10*u, .98)+hand(t); setcam(cp, V(.04-.10*z0, 0, .80+.18*z0)+hand(t, .7), 48, 2.8, f, focus=float(np.linalg.norm(cp-V(0, -.05, .92))))
if NAME in ('4e', '4g'):
    from cast import baker, adult
    bakery('shop'); h, b = baker(); a = {'4e': '405', '4g': '407'}[NAME]; ph, scr = handset('phone', Image.new('RGB', (64, 128), (4, 5, 9)), 0, .066, .132); tr = [loaf((-.42, -.50, CT), .13, .055, 15, 0), loaf((.44, -.50, CT), .13, .055, -25, 1)]
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); n = beats(t, ta, a); J = adult(talk(STANDN, t)); U1 = dict(UPN); r_ = 1 if NAME == '4g' else 0
        if r_: J.update(elL=V(.270, -.10, .40), wrL=V(.120, -.315, .535), hdL=V(.050, -.365, .590)); U1.update(haL=V(-.10, -.75, .60), faL=V(0, -.5, 1))
        b.pose(relen(J), U1, headrot=((float(K(t, (0, 16), (ta+.75, 14), (ta+1.10, 2), (D, 4))) if r_ else float(K(t, (0, 4), (ta, 1))))+2.4*n, float(K(t, (0, 0), (ta, -5 if not r_ else 5), (D, -8 if not r_ else 6))), float(K(t, (0, 6 if r_ else 0), (ta+.8, 5 if r_ else -3), (ta+1.1, 0)))), frame=f)
        ph.hide_render = scr.hide_render = not r_; in_hand(b, ph, f) if r_ else None
        h.pose(up=float(K(t, (0, 46), (ta, 50), (D, 46))), blink=blinks(t, .25, ta+.86 if r_ else 9, e+.3), look=K(t, (0, (4, -20) if r_ else (0, 0)), (ta+.72, (4, -20) if r_ else (0, 0)), (ta+.88, (0, 0))), brow=K(t, (0, (.1, .1)), (ta, (.2, .9) if not r_ else (.5, .5)), (D, (.0, 1.0) if not r_ else (.8, .8))), tilt=(7, 7) if r_ else (4, -4), frown=.2 if r_ else .1, frame=f, **say(t, (a, ta))); u = float(K(t, (0, 0), (D, 1))); cp = V(.06, -2.10+.12*u, .97)+hand(t); setcam(cp, V(0, 0, .77)+hand(t, .7), 48, 2.8, f, focus=float(np.linalg.norm(cp-V(0, -.05, .86))))
def patron(x, y, cc, hat, sk=0, z=0):
    """A soft background New Yorker; returns the empty that turns the head."""
    k = lambda P: U(.06, cap(P, (0, 0, 1.18), (0, 0, .82), .17, .17), cap(P, (0, 0, .85), (0, 0, .2), .16, .20), cap(P, (-.22, 0, 1.2), (-.27, -.10, .85), .065), cap(P, (.22, 0, 1.2), (.27, -.10, .85), .065))
    o = sculpt('pat', k, (-.5, -.4, 0), (.5, .4, 1.45), .022, mat('pt'+cc, cc, .9, sheen=.3), 2); o.location = (x, y, z); e = bpy.data.objects.new('pat_h', None); bpy.context.scene.collection.objects.link(e); e.location = (x, y, 1.62+z); sk_ = mat('cskin', 'd9966f', .5, sss=.1); hr_ = mat('chairm', '3a2418', .7)
    P_ = [sculpt('phd', lambda P: U(.03, ell(P, (0, 0, 0), (.150, .150, .19)), ball(P, (0, -.16, -.04), .035), cap(P, (0, 0, -.17), (0, 0, -.32), .06)), (-.2, -.22, -.40), (.2, .2, .23), .014, sk_, 2), sculpt('phr', lambda P: np.maximum(ell(P, (0, .03, .04), (.175, .17, .19)), -(P[:, 1]+.05-.9*np.clip(P[:, 2]-.06, 0, 1))), (-.2, -.2, -.22), (.2, .22, .26), .012, hr_, 2), sculpt('pht', lambda P: U(.03, ell(P, (0, 0, .12), (.25, .25, .020)), ell(P, (0, 0, .18), (.155, .155, .10))), (-.3, -.3, .06), (.3, .3, .33), .013, mat('hat'+hat, hat, .9), 2)]
    for a in (-.055, .055): P_.append(bx((a, -.143, .015), (.017, .012, .026), mat('dot', '120c0a', .3), .012))
    P_.append(bx((0, -.155, -.085), (.058, .022, .017), hr_, .016))
    for q in P_: q.parent = e
    return e
def saloon(side):
    warm_world('6a4a36', .35); wd = mat('barw', '5a3020', .30, coat=.5, bump=[(18, .2, .004, (.1, 1, 1))]); pn = mat('barp', '3f5a4c', .7, bump=[(30, .1, .003, (1, 1, 1))]); br = mat('brass', 'd0a24a', .22, metal=1); bx((0, -.52, CT-.030), (2.2, .20, .030), wd, .014); bx((0, -.52, CT-.50), (2.1, .16, .44), wd, .02); gb = mat('gl0', 'ffdfa0', .3, emis=('ffc878', 4))
    if side == 'cust':
        bx((0, 3.3, 1.2), (4, .05, 2.2), pn, .01); bx((0, 3.22, .15), (4, .04, .62), wd, .01); bx((0, 3.20, .80), (4, .06, .03), wd, .01)
        bx((-1.05, 2.9, .45), (.62, .26, .62), wd, .03); bx((-1.05, 2.62, .48), (.60, .14, .035), wd, .01); boxes('keys', [((-1.60+.046*i, 2.55, .53), (.020, .07, .012)) for i in range(25)], mat('key', 'f2ead8', .3), .003)      # the piano
        for x in (-1.5, .1, 1.5): tube('lampc', [(x, 2.2, 2.6), (x, 2.2, 1.95)], [.010, .010], br, 8, 3); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(x, 2.2, 1.84)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(gb)
        for i, (x, w_, h_) in enumerate(((.62, .26, .34), (-.20, .20, .26))): bx((x, 3.17, 1.45), (w_, .02, h_), br, .01); bx((x, 3.15, 1.45), (w_-.035, .012, h_-.035), mat(f'pic{i}', ('54707a', '7a5540')[i], .6), .004)
    else:
        bx((0, 1.35, 1.0), (4, .05, 2.2), pn, .01); bx((0, 1.28, 1.12), (.92, .02, .60), mat('mirror', '9fb0aa', .38, metal=.8), .01); boxes('mfr', [((sx*.95, 1.26, 1.12), (.05, .05, .66)) for sx in (-1, 1)]+[((0, 1.26, 1.78), (1.0, .06, .06)), ((0, 1.26, .47), (1.0, .06, .05))], wd, .012); bx((0, 1.05, .50), (1.9, .16, .022), wd, .008); cols = ('e6c84a', '7fae6a', 'c9774a', 'a8c4cc')
        for i in range(13):
            x = -1.5+.25*i; m = mat('jug'+cols[i % 4], cols[i % 4], .12, coat=.6); f = (lambda P: U(.02, cap(P, (0, 0, .06), (0, 0, .20), .050), cap(P, (0, 0, .24), (0, 0, .33), .019))) if i % 2 else (lambda P: U(.02, ell(P, (0, 0, .085), (.075, .075, .078)), cap(P, (.05, 0, .09), (.125, 0, .145), .017, .011), ball(P, (0, 0, .172), .016)))
            o = sculpt(f'jug{i%2}', f, (-.12, -.1, -.01), (.16, .1, .37), .007, m, 1); o.location = (x, 1.02, .522)
        sign('LEMONADE', (.40, .15), (-.36, .84, .655), 5, (246, 232, 200), (150, 40, 30), 'only lemonade', 'lem')
    light('AREA', (-1.3, -1.7, 1.8), 78, 'ffc98a', .8, target=(0, 0, .85)); light('AREA', (1.6, -.9, 1.2), 30, '9fb8e8', 1.0, target=(0, 0, .85)); light('AREA', (.7, 1.0, 2.0), 40, 'ffc27a', .5, target=(0, .05, .95)); light('AREA', (0, 1.6, 2.6), 60, 'ffc27a', 1.5, target=(0, 2.6, .8))
if NAME in ('4i', '4k'):
    saloon('cust'); h, b = milo(); a = {'4i': '409', '4k': '411'}[NAME]; PT = [patron(*q) for q in ((-1.02, 2.25, '7a5a3c', '2b241d', 0, -.62), (.50, 1.75, '46526a', '26221f', 0, -.30), (1.18, 2.35, '6b3038', '3a2a20', 0, -.30), (-.48, 2.7, '55604a', '2f2a22', 0, -.30))]; PR = [150, 95, -70, 120]; key = bpy.data.objects['AREA']; E0 = key.data.energy; H = None
    if NAME == '4k': from horse import Horse; H = Horse(); H.root.rotation_mode = 'XYZ'
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); n = beats(t, ta, a)
        for i, p in enumerate(PT): tn = e+.18+.07*i; q = float(K(t, (tn, 0), (tn+.26, 1))) if NAME == '4i' else 1; p.rotation_euler = (0, rad(1.5*math.sin(t*1.3+i)), rad(PR[i]*(1-q)+(-14 if p.location.x > 0 else 14)*q*abs(p.location.x)+2*math.sin(t*.9+i*2))); p.keyframe_insert('rotation_euler', frame=f)
        sd = float(K(t, (e+.28, 0), (e+.95, 1))) if NAME == '4k' else 0; key.data.energy = E0*(1-.62*sd); key.data.keyframe_insert('energy', frame=f)
        b.pose(relen(talk(STANDN, t)), UPN, headrot=(1+2.4*n+3*sd, float(K(t, (0, -3), (ta, 3), (D, 4))), (float(K(t, (0, -9), (ta-.15, 0), (e+.75, 0), (e+1.05, -13), (D, -12))) if NAME == '4i' else float(K(t, (0, 0), (e+.62, 0), (e+.92, 15), (D, 14))))), frame=f)
        h.pose(up=float(K(t, (0, 28), (ta, 30), (e, 24))), blink=blinks(t, .2, e+.35), look=K(t, (0, (-12, 0) if NAME == '4i' else (0, 0)), (ta-.32, (-12, 0) if NAME == '4i' else (0, 0)), (ta-.18, (0, 0)), (e+.52, (0, 0)), (e+.68, (-22, 0) if NAME == '4i' else (24, 4))), brow=K(t, (0, (-.1, -.1)), (e+.5, (-.1, -.1)), (e+.9, (.0, .8))), tilt=(6, 4), frown=.14, frame=f, **say(t, (a, ta)))
        if H: q = K(t, (e+.22, (.95, .62, .62)), (e+1.05, (.41, .68, .31))); H.bite(V(0, .12, .80)+q, yaw=-24, pitch=6+1.5*math.sin(t*2), roll=0, frame=f); H.pose(look=(-18, -4), blink=blinks(t, e+1.35), frame=f)
        u = float(K(t, (0, 0), (D, 1))); cp = V(.04, -2.02+(.10 if NAME == '4i' else .06)*u, .98)+hand(t); setcam(cp, V(.0+.05*sd, 0, .81+.03*sd)+hand(t, .7), 47, 3.4, f, focus=float(np.linalg.norm(cp-V(0, -.05, .92))))
if NAME == '4j':
    from cast import bartender, adult
    saloon('shop'); h, b = bartender(); a = '410'; mg = bpy.data.materials.new('glassm'); mg = mat('mug', 'dfe9ea', .08, coat=1); mug = sculpt('mug', lambda P: sub(.004, U(.010, cap(P*V(1, 1, 1), (0, 0, .045), (0, 0, .075), .042), ring(P, (.048, 0, .060), .026, .008, (1, 1, 1), (90, 0, 0))), cap(P, (0, 0, .055), (0, 0, .2), .034)), (-.06, -.06, -.01), (.10, .06, .13), .0034, mg, 1); cl = mat('cloth', vcol=True, rough=.95, sheen=.4, bump=[(200, .4, .003, (1, 1, 1))])
    def ragf(P):      # a checked dish towel: bunched over the rim, one corner hanging down in folds
        X, Y, Z = P.T; w = np.clip((.02-Z)/.15, 0, 1); d = ell(P, (0, 0, 0), (.058, .042, .034))+.006*noise3(P, 40, 3)+.0025*np.sin(X*150+2*noise3(P, 30, 5))
        fold = .010*np.sin((X+.012)*165+3*Z)*(.35+w)+.006*noise3(P, 22, 7); sh = np.maximum(np.maximum(abs(Y+.034+fold)-.0050, abs(X+.012+.10*w*.2)-(.050-.012*w)), np.maximum(Z-.012, -(Z+.128+.25*(X+.012)))); return U(.014, d, sh*.8)
    rag_ = sculpt('ragc', ragf, (-.10, -.09, -.16), (.09, .07, .07), .0030, cl, 1); RP = verts(rag_); cr = V(*srgb('f3ead6')); rd = V(*srgb('b23a34')); g = .5*(np.sin(RP[:, 0]*260) > .15)+.5*(np.sin((RP[:, 2]+.6*np.minimum(RP[:, 1], 0))*260) > .15); paint(rag_, cr+(rd-cr)*(g*.92)[:, None])
    for f, t in S.frames():
        ta = L(a); e = ta+dur(a); n = beats(t, ta, a); J = adult(talk(STANDN, t), .035); st = 1-float(K(t, (ta-.3, 0), (ta+.1, 1))); rb = .020*math.sin(t*9)*st; J.update(elL=V(.285, -.10, .40), wrL=V(.150, -.335, .500), hdL=V(.085, -.375, .525), elR=V(-.285, -.10, .40), wrR=V(-.150+rb, -.335, .485), hdR=V(-.080+rb, -.380, .500))
        b.pose(relen(J), dict(UPN, haL=V(.2, .4, 1), haR=V(-.2, .4, 1)), headrot=(3+2.2*n-3*(1-st), float(K(t, (0, 3), (ta, -3), (e, -4))), float(K(t, (0, -4), (ta, 0), (D, 2)))), frame=f); hc = (np.array(b.T['haL'])@np.r_[b.J['hdL'], 1])[:3]; mug.location = V(.005, -.445, .470)+V(0, 0, .004*math.sin(t*2.2)); mug.rotation_euler = (rad(12), 0, rad(-25)); rag_.location = mug.location+Vector((-.050+rb, -.004, .066)); rag_.rotation_euler = (0, 0, 9*rb); [o.keyframe_insert(p, frame=f) for o in (mug, rag_) for p in ('location', 'rotation_euler')]
        h.pose(up=float(K(t, (0, 42), (ta, 40), (e, 34))), blink=blinks(t, .24, ta+1.3, e+.3), look=K(t, (0, (0, -10)), (.22, (0, -10)), (.36, (0, 0))), brow=K(t, (0, (.0, .0)), (ta, (-.3, -.3)), (e, (.1, .1))), tilt=(-6, -6), frown=.3, frame=f, **say(t, (a, ta))); u = float(K(t, (0, 0), (D, 1))); cp = V(-.05, -2.12+.14*u, .93)+hand(t); setcam(cp, V(0, 0, .80)+hand(t, .7), 47, 3.0, f, focus=float(np.linalg.norm(cp-V(0, -.06, .92))))
if NAME == '4l':      # carried off; the phone stays
    nyc(); from horse import Horse
    h, b = milo(); H = Horse(); H.root.rotation_mode = 'XYZ'; ph = phone(); M0 = None; DR, FA = .60, .40
    for f, t in [(18, .60)]+list(S.frames()):      # the drop is always worked out from the same moment, so a resumed render matches
        ex = max(0, t-.30); gx = .22*ex*ex+.62*max(0, ex-.25)**1.7; wk = .022*math.sin(2*math.pi*1.7*t); sw = -7+5*math.sin(2*math.pi*.8*t+.6); J = xf(HANG, V(.06, .20, .66), 4*math.sin(2*math.pi*.7*t+2), sw, 0, (gx, 0, .74+wk))
        for i, s_ in enumerate('LR'):
            g = .050*math.sin(2*math.pi*.95*t+i*1.9); [J.__setitem__(k+s_, J[k+s_]+V(-.4*g*w, g*w, 0)) for k, w in (('kn', .3), ('an', 1), ('ft', 1.25))]
        b.pose(relen(J), um(1), headrot=(7, -sw*.75, float(K(t, (0, 0), (DR+.15, 0), (DR+.5, -10)))), frame=f); h.pose(up=26, blink=blinks(t, .3, DR+.75), look=K(t, (0, (0, 0)), (DR+.12, (0, 0)), (DR+.28, (-14, -22))), brow=(-.2, -.1), tilt=(6, 4), frown=.45, frame=f)
        p = b.T['chest_']@np.r_[V(.150, .150, -.330), 1]; H.bite(p[:3], yaw=-66, pitch=3+40*wk, roll=0, frame=f); H.pose(look=(-10, 0), blink=blinks(t, .8), frame=f)
        Mk = b.T['chest_']@np.array(Matrix.LocRotScale(Vector((.03, -.205, -.735)), Euler((rad(4), rad(10), 0)), None)); ph.hide_render = t < DR-1e-6; ph.keyframe_insert('hide_render', frame=f)
        if t >= DR-1e-6:
            if M0 is None: M0 = Mk.copy(); c0 = M0[:3, 3].copy()
            d = t-DR; end = V(c0[0]-.06, c0[1]-.52, .0125)
            if d < FA: q = d/FA; p = c0+(end-c0)*V(q, q, q*q*.85+q*.15)
            else: e_ = d-FA; p = end+V(.03*min(1, e_*4), 0, .045*max(0, math.sin(math.pi*min(1, e_/.17))))
            R_ = np.array(Matrix(M0).to_quaternion().slerp(Euler((rad(-90), 0, rad(-14))).to_quaternion(), float(K(d, (0, 0), (FA, .94), (FA+.17, 1)))).to_matrix()); Mk = np.eye(4); Mk[:3, :3] = R_; Mk[:3, 3] = p
        place(ph, Mk, f); w = float(K(t, (DR+.1, 0), (DR+1.35, 1))); setcam(V(.10+.0*w, -3.30+1.30*w, 1.02+.16*w)+hand(t), V(.16-.10*w, 0-.55*w, 1.12-1.02*w)+hand(t, .7), 42+10*w, 3.2, f)
# ---------------------------------------------------------------- dusk
STAND = lib(chest=(0, .10, .49), hip=(0, .075, .115), neck=(0, .07, .625), head=(0, .045, .895), sh=(.165, .09, .635), el=(.30, .09, .41), wr=(.31, -.02, .18), hd=(.30, -.05, .09), th=(.088, .055, .10), kn=(.10, .02, -.22), an=(.11, .06, -.54), ft=(.13, -.08, -.61))
SU = dict(tg=V(0, -1, .1), sn=V(0, -1, .1), ha=V(0, -1, 0)); GR = .665      # his feet are this far under his origin
WS = .74; W0 = V(.62, -.02, .50)
def up6(J, o): return {k: v+V(*o) for k, v in J.items()}
def breathe(J, t, a=1): J = {k: v.copy() for k, v in J.items()}; [J.__setitem__(q, J[q]+V(.004*drift(t*.6), 0, .005*a*math.sin(t*2.2))) for q in ('chest', 'neck', 'head', 'shL', 'shR')]; return J
def rims(c, k=1.75): c = V(*c); light('AREA', tuple(c+V(-1.5, -1.8, .7)), 58*k, 'ffb777', .8, target=tuple(c)); light('AREA', tuple(c+V(1.7, -.9, .4)), 34*k, '8ea2ff', 1.0, target=tuple(c)); light('AREA', tuple(c+V(.7, 1.6, .9)), 80*k, 'ff9b6a', .6, target=tuple(c))
def puddle_(c, r):
    """Still water with a wobbly edge and slow rings."""
    m = mat('water', '20283a', .03, coat=1); N = m.node_tree; b = N.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .55; w = N.nodes.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.rings_direction = 'SPHERICAL'; w.inputs['Scale'].default_value = 5.5; w.inputs['Distortion'].default_value = 2.2; tc = N.nodes.new('ShaderNodeTexCoord'); bu = N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; bu.inputs['Distance'].default_value = .02; N.links.new(tc.outputs['Object'], w.inputs[0]); N.links.new(w.outputs[1], bu.inputs['Height']); N.links.new(bu.outputs[0], b.inputs['Normal'])
    p = w.inputs['Phase Offset']; p.default_value = 0; p.keyframe_insert('default_value', frame=0); p.default_value = -.09*200; p.keyframe_insert('default_value', frame=200)
    q = [(0, 0, 0)]; n = 96; k = 6; F = []
    for j in range(1, k+1):
        for i in range(n): a = 2*math.pi*i/n; rr = r*j/k*(1+.10*math.sin(3*a+1)+.06*math.sin(5*a+2.2)); q.append((rr*math.cos(a), rr*math.sin(a)*.72, -.0 if j < k else -.03))
    F += [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, k) for i in range(n)]
    o = mesh('puddle', q, F, m); o.location = c; [setattr(x, 'use_smooth', True) for x in o.data.polygons]; return o
def eve(): from cast import dusk; nyc(); dusk()
if NAME in ('6a', '6c', '6h'):
    from cast import worn
    eve(); h, b = milo(); cw = worn(b); O = V(0, 0, GR); rims(O+V(0, 0, .8)); a = {'6c': '601'}.get(NAME); ST_ = None
    if NAME == '6h': ST_ = stars(40, 8); q_ = R0(9); B0 = q_.rand(40); D0 = q_.randn(40, 3)
    for f, t in S.frames():
        J = breathe(STAND, t); U1 = dict(SU); hr = (0, 0, 0); m = {}
        if NAME == '6a':      # it lands on his shoulders, he finds the pocket
            dr = .055*math.exp(-t*7)*math.cos(t*15); [J.__setitem__(q, J[q]+V(0, 0, -dr*(1 if q != 'head' else .8))) for q in ('chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR')]
            pk = float(K(t, (1.05, 0), (1.65, 1))); J.update({k: J[k]*(1-pk)+v*pk for k, v in dict(elL=V(.345, .10, .42), wrL=V(.255, -.125, .245), hdL=V(.225, -.165, .165)).items()})
            hr = (float(K(t, (0, 5), (.35, 4), (.75, 17), (1.8, 17), (2.2, 2))), float(K(t, (0, 0), (.8, 5), (2.2, -3))), float(K(t, (.3, 0), (.8, 13), (1.8, 14), (2.25, 17))))
            fc_ = dict(up=float(K(t, (0, 34), (.5, 24), (1.75, 26), (2.2, 38))), blink=blinks(t, .12, .72, 1.95), look=K(t, (.35, (0, 0)), (.55, (6, -20)), (1.7, (10, -20)), (1.95, (20, -9))), brow=K(t, (0, (.2, .2)), (1.4, (0, 0)), (1.75, (.4, .9))))
        elif NAME == '6c':      # touches his own hair
            ta = L(a); e = ta+dur(a); n = beats(t, ta, a); r_ = float(K(t, (.0, 0), (.50, 1), (ta+.15, 1), (ta+.75, 0))); w_ = .010*math.sin(t*17)*r_
            J.update({k: J[k]*(1-r_)+v*r_ for k, v in dict(elL=V(.355, .02, .72), wrL=V(.275+w_, -.045, .975), hdL=V(.215+w_, -.045, 1.055)).items()}); U1.update(haL=V(0, -1, 0)*(1-r_)+V(.6, .1, .8)*r_)
            hr = (2.2*n+2, float(K(t, (0, -4), (.6, -7), (ta+.6, 2))), 16+2*n); m = say(t, (a, ta)); fc_ = dict(up=float(K(t, (0, 34), (ta, 40), (e, 44))), blink=blinks(t, .30, ta-.12), look=K(t, (0, (14, 10)), (ta-.25, (14, 10)), (ta-.10, (15, -9))), brow=K(t, (0, (.2, .7)), (ta, (.3, .3)), (e, (.5, .9))))
        else:                   # nobody did nothing like Milo
            tn, tx = L('604'), L('605'); en = tn+dur('604'); q = float(K(t, (en-1.0, 0), (tx-.12, 1))); x = float(K(t, (tx-.10, 0), (tx+.07, 1))); tr = q*(1-x)*.004*math.sin(t*61)
            hr = (float(K(t, (0, 9), (.9, 0), (tx-.3, 5), (tx+.1, -13))), float(K(t, (0, -3), (tn+3, 1)))+tr*260, float(K(t, (0, -14), (tn+.9, -14), (tn+1.4, 12), (tn+2.6, 13), (tn+3.1, 0), (tx-.10, 0), (tx+.1, 11)))); [J.__setitem__(k, J[k]+V(tr, 0, .030*x)) for k in ('shL', 'shR', 'neck', 'head')]
            m = say(t, ('605', tx)); m['jaw'] *= 1.75; op = 24+16*q; fc_ = dict(up=op*(1-x)+150*x, blink=max(blinks(t, tn+1.15, tn+2.85, en-.55), .55*math.exp(-((t-tx+.16)/.10)**2)), look=K(t, (0, (-12, -16)), (tn+1.0, (-12, -16)), (tn+1.3, (22, 0)), (tn+2.75, (22, 0)), (tn+3.0, (0, 0)), (tx-.2, (0, 0)), (tx, (16, 0))), brow=tuple(K(t, (0, (0, .2)), (en-.9, (0, 0)), (tx-.2, (1.7, -.9)), (tx, (3.0, 3.0)))), low=-38)
        b.pose(relen(up6(J, O)), U1, headrot=hr, frame=f); h.pose(tilt=(6, 4), frown=.14, frame=f, **fc_, **m); u = float(K(t, (0, 0), (D, 1)))
        if ST_:
            for i, s_ in enumerate(ST_): ag = (t*.55+B0[i]*3) % 3; g = V(-.42+.16*D0[i, 0]+.10*ag, -.30+.12*D0[i, 1], GR+.10+.40*ag+.05*D0[i, 2]); s_.location = g; s_.scale = (.0045*math.sin(math.pi*ag/3)*(.6+B0[(i+7) % 40]),)*3; [s_.keyframe_insert(p, frame=f) for p in ('location', 'scale')]
        cp, ct, ln = {'6a': (V(-.30, -2.55+.12*u, GR+.72), V(.02, 0, GR+.55), 47), '6c': (V(-.18, -1.95+.08*u, GR+.92), V(.02, 0, GR+.84), 50), '6h': (V(.04, -2.05+.74*u, GR+.95), V(0, 0, GR+.84+.045*u), 52)}[NAME]; cp = cp+hand(t); setcam(cp, ct+hand(t, .7), ln, 2.8, f, focus=float(np.linalg.norm(cp-(O+V(0, -.05, .93)))))
if NAME in ('6b', '6d', '6e'):
    from walter import Walter; from cast import crown, cap_at
    eve(); W_ = crown(Walter()); O = V(0, 0, .5); rims(O+V(0, 0, .55)); HC = V(.175, -.13, .05)
    WST = {k: v.copy() for k, v in STAND.items()}; [WST.__setitem__(k, WST[k]-V(0, 0, .045)) for k in ('neck', 'head')]
    for f, t in S.frames():
        J = breathe(WST, t); on = NAME != '6b'; hr = (0, 0, 0); m = {}; loc = O.copy(); cp_, cr_ = V(0, 0, 0), V(0, 0, 0); U1 = dict(SU, haL=V(0, -1, .2))
        if NAME == '6b':      # cap in hand, scratching that hair
            sc_ = .012*math.sin(t*26); J.update(elR=V(-.330, .02, .80), wrR=V(-.215+sc_, .0, 1.02), hdR=V(-.135+sc_, .0, 1.065)); U1.update(haR=V(-.6, .1, .8)); cp_ = V(.27, -.07, -1.00); cr_ = V(30, 25, 25); J.update(elL=V(.31, .02, .43), wrL=V(.33, -.17, .27), hdL=V(.33, -.24, .22))
            hr = (-9, float(K(t, (0, 7), (D, -6))), -10+3*math.sin(t*5)); fc_ = dict(up=54, blink=blinks(t, .75), look=(-15, 9), brow=(.6, .6), smile=.9)
        elif NAME == '6d':      # he answers, the narrator says it
            ta = L('602'); e = ta+dur('602'); n = beats(t, ta, '602'); m = say(t, ('602', ta)); hr = (-8+2.5*n, 3, -9); fc_ = dict(up=58, blink=blinks(t, .15, e+.1), look=(-13, 9), brow=(.9, .9), smile=.8); loc = loc+V(0, 0, .012*abs(math.sin(t*6)))
        else:                   # the wind
            g0, g1, go = .45, .62, 1.05; d = max(0, t-g1); on = t < g1; J_ = float(K(t, (g1, 0), (g1+.22, 1), (go+.1, .4))); cp_ = V(-2.6*d-1.2*d*d, -1.3*d-1.0*d*d, .10*min(1, d*8)+1.15*d-1.3*d*d)+V(.004*math.sin(t*70), 0, .012)*float(K(t, (g0-.2, 0), (g1, 1))); cr_ = V(-40*min(1, d*6)-220*d, 90*d, 330*d)
            J.update({k: J[k]*(1-J_)+v*J_ for k, v in dict(elR=V(-.36, .02, .74), wrR=V(-.34, -.10, 1.00), hdR=V(-.34, -.15, 1.08)).items()}); r_ = max(0, t-go); hr = (float(K(t, (0, -4), (g0, 2), (g1+.15, -14), (go, -2))), float(K(t, (0, 2), (g1+.15, 9))), float(K(t, (0, -6), (g1, -8), (g1+.30, -38), (D, -46)))); loc = loc+V(-2.2*r_*r_-.5*r_, -1.5*r_*r_, .05*abs(math.sin(r_*13)))
            fc_ = dict(up=float(K(t, (0, 54), (g1, 56), (g1+.12, 70))), blink=blinks(t, .30), look=K(t, (0, (-13, 6)), (g1, (-10, 8)), (g1+.12, (-24, 6))), brow=K(t, (0, (.6, .6)), (g1, (.5, .5)), (g1+.12, (1.3, 1.3))), smile=float(K(t, (0, .7), (g1, .5), (g1+.15, 0)))); m = dict(jaw=.5*float(K(t, (g1, 0), (g1+.12, 1), (go+.3, .5))), oo=.5)
        W_.stand(loc, WS, float(K(t, (0, 0), (1.05, 0), (1.35, -38))) if NAME == '6e' else 0, f); W_.free(relen(J), U1, hr, None, f); W_.show(on, f); cap_at(W_, cp_, cr_, f); W_.h.pose(tilt=(5, 5), frame=f, **fc_, **m); u = float(K(t, (0, 0), (D, 1)))
        cp, ct = (V(-.20, -1.62+.08*u, 1.30), V(.0, 0, 1.02)) if NAME != '6e' else (V(-.10, -2.05, 1.18), V(-.05, 0, .98)); cp = cp+hand(t); setcam(cp, ct+hand(t, .7), 46, 2.8, f, focus=float(np.linalg.norm(cp-V(0, -.05, 1.1))) if NAME != '6e' else 2.0)
if NAME == '6f':
    from walter import Walter; from cast import crown, cap_at, truck
    eve(); W_ = crown(Walter()); T_ = truck(); [o.parent and None for o in ()]; light('AREA', (-1.6, -1.0, 2.0), 26, '8ea2ff', 1.0, target=(0, .8, .9))
    CR_ = [e for e in sets_crowd()] if 'sets_crowd' in globals() else []
    for f, t in S.frames():
        T_.location = V(.05, 13.0-3.1*t, .012*math.sin(t*37)); T_.rotation_euler = (rad(.4*math.sin(t*31)), 0, 0); [T_.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler')]
        J = {k: v.copy() for k, v in STAND.items()}; [J.__setitem__(k, J[k]-V(0, 0, .045)) for k in ('neck', 'head')]; s_ = float(K(t, (0, 1), (.55, 0))); bd = 34*s_; J = breathe(J, t); top = ('chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR', 'wrL', 'wrR', 'hdL', 'hdR'); Jb = xf({k: J[k] for k in top}, (0, .075, .20), bd); J.update(Jb)
        J.update(elR=J['elR']+V(-.03, -.08, .02), wrR=J['shR']+V(-.10, -.26, -.28), hdR=J['shR']+V(-.09, -.35, -.31)); W_.stand(V(.0, 1.30, .5), WS, 180, f); W_.free(relen(J), SU, (0, 0, float(K(t, (0, 0), (.7, 0), (1.0, 6)))), None, f); W_.show(False, f); H_ = np.linalg.inv(W_.b.Hm); q = (H_@np.r_[J['hdR']+V(0, -.10, .03), 1])[:3]; cap_at(W_, q, (75, 0, 0), f); W_.h.pose(up=60, frame=f)
        u = float(K(t, (0, 0), (D, 1))); cp = V(-.42+.10*u, -1.55+.22*u, .62)+hand(t); setcam(cp, V(.02, 1.3, 1.06)+hand(t, .7), 40, 2.8, f, focus=2.75)
if NAME == '6g':
    from cast import worn, dissolve
    eve(); h, b = milo(); cw = worn(b); O = V(0, 0, GR); rims(O+V(0, -.2, .7), 1.2); hd_ = next(o for o, v in b.attach.items() if v[0] == 'haL'); ds = dissolve(hd_); n_ = 240; ST_ = stars(n_, 11); q_ = R0(12); B0 = np.sort(q_.rand(n_)); X0 = q_.uniform(-.042, .042, n_); D0 = q_.randn(n_, 3)
    for f, t in S.frames():
        J = breathe(STAND, t); r_ = float(K(t, (-.4, 0), (.45, 1))); J.update({k: J[k]*(1-r_)+v*r_ for k, v in dict(elL=V(.30, -.05, .44), wrL=V(.16, -.36, .575), hdL=V(.115, -.40, .675)).items()}); tw_ = float(K(t, (.9, 0), (1.9, 1)))
        b.pose(relen(up6(J, O)), dict(SU, haL=V(.15+.5*tw_, .9, .35), faL=V(0, -.5, 1)), headrot=(12, 3, 9), frame=f); h.pose(up=36, blink=blinks(t, .95), look=(9, -15), brow=(0, .3), tilt=(6, 4), frown=.14, frame=f); q = float(np.clip((t-.25)/1.95, 0, 1)); ds(q, f)
        a_, L_ = b.attach[hd_]; Mh = b.T[a_]@b.rest[a_]@L_
        for i, s_ in enumerate(ST_):
            tb = .25+1.95*B0[i]; ag = t-tb; z = -.205+.17*B0[i]; p = (Mh@np.r_[X0[i], -.01, z, 1])[:3]
            if ag > 0: p = p+V(.05*D0[i, 0]*ag+.05*ag, -.05*ag+.03*D0[i, 1]*ag, .17*ag+.05*ag*ag+.02*math.sin(ag*5+i))
            s_.location = p; s_.scale = (max(1e-5, (.0016+.0021*abs(D0[i, 2]))*float(np.clip(ag*9, 0, 1))*math.exp(-max(0, ag)*.7)),)*3; [s_.keyframe_insert(k, frame=f) for k in ('location', 'scale')]
        u = float(K(t, (0, 0), (D, 1))); cp = V(-.20, -1.45+.05*u, GR+.80)+hand(t); setcam(cp, V(.10, -.35, GR+.70)+hand(t, .7), 60, 2.8, f, focus=float(np.linalg.norm(cp-V(.12, -.40, GR+.67))))
if NAME == '6i':      # he does something
    from walter import Walter; from cast import crown, cap_at, truck, worn
    eve(); h, b = milo(); cw = worn(b); W_ = crown(Walter()); T_ = truck(); light('AREA', (-1.8, -2.6, 1.6), 70, 'ffb777', 1, target=(0, 0, .9)); light('AREA', (2.2, -1.4, 1.2), 34, '8ea2ff', 1, target=(0, 0, .8)); DV = lib(hip=(0, .06, .115), chest=(0, .05, .49), neck=(0, .02, .625), head=(0, -.05, .885), sh=(.165, .04, .635), el=(.29, -.20, .60), wr=(.16, -.40, .66), hd=(.09, -.44, .72), th=(.088, .055, .10), kn=(.10, .12, -.21), an=(.12, .28, -.50), ft=(.13, .33, -.60)); DV['knR'] = V(-.12, -.10, -.18); DV['anR'] = V(-.12, .10, -.46); DV['ftR'] = V(-.13, .08, -.58)
    n_ = 130; q_ = R0(15); wm = mat('drop', 'bcd6ea', .04, coat=1, emis=('8fb0d8', .25)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); d0 = bpy.context.object; bpy.ops.object.shade_smooth(); d0.data.materials.append(wm); DR_ = []
    for i in range(n_): o = bpy.data.objects.new('dr', d0.data); bpy.context.scene.collection.objects.link(o); DR_.append(o)
    bpy.data.objects.remove(d0); an = q_.uniform(0, 6.28, n_); sp = q_.uniform(.8, 3.0, n_); vz = q_.uniform(2.0, 6.6, n_); sz = q_.uniform(.010, .040, n_); TS = 1.02; puddle_(V(1.15, -.35, .012), 1.0)
    for f, t in S.frames():
        T_.location = V(-.1, 7.4-6.9*t, .015*math.sin(t*37)); T_.keyframe_insert('location', frame=f); s_ = (t-.30)/(TS-.30); x = -1.9+3.05*s_; z = .72+.62*4*s_*(1-s_)*.62-.40*max(0, s_)**3 if s_ > 0 else .72; ry = float(K(t, (.10, 12), (.45, 74), (TS, 96)))
        J = xf(DV, (0, .05, .40), 0, ry, 0, (x, -.35, z-.10)); b.pose(relen(J), dict(all=V(0, -1, 0)), headrot=(0, 0, 0), frame=f); h.pose(up=130, look=(10, 0), brow=(2.5, 2.5), tilt=(6, 4), frown=.2, jaw=.8, wide=.5, frame=f)
        c = J['hdL']*.5+J['hdR']*.5; XW = .34; SC = .42; q_c = float(K(s_, (SC, 0), (SC+.14, 1))); Jw = mix({k: v+V(0, 0, 0) for k, v in STAND.items()}, SEATED, q_c); [Jw.__setitem__(k, Jw[k]-V(0, 0, .045)) for k in ('neck', 'head')]      # Walter stands frozen until he is scooped up
        if q_c < .5: up_w = 1-q_c; Jw.update(elR=Jw['elR'], wrR=Jw['shR']+V(-.10, -.26, -.28), hdR=Jw['shR']+V(-.09, -.35, -.31))
        g_ = V(XW, -.40, .5); y_ = V(c[0]+.10, -.40, c[2]-.42); W_.stand(g_*(1-q_c)+y_*q_c, WS, -70*q_c+30*(1-q_c), f); W_.free(relen(Jw), dict(tg=V(0, -1, .1)*(1-q_c)+V(0, 0, 1)*q_c, sn=V(0, -1, .1), ha=V(0, -.5, 1)), (0, 0, -30*(1-q_c)), None, f); W_.show(False, f); H_ = np.linalg.inv(W_.b.Hm); cap_at(W_, (H_@np.r_[relen(Jw)['hdR']+V(0, -.06, .03), 1])[:3], (75, 0, 0), f); W_.h.pose(up=70, brow=(1.4, 1.4), jaw=.6, oo=.4, frame=f)
        for i, o in enumerate(DR_): d = t-TS+.02; k = max(0, d); o.location = V(1.15+math.cos(an[i])*(.25+sp[i]*k*.55), -.35+math.sin(an[i])*(.15+sp[i]*k*.40)-.9*k, .02+vz[i]*k*.62-3.6*k*k) if d > 0 else V(1.15, -.35, -.5); v_ = abs(vz[i]*.62-7.2*k); o.scale = (sz[i], sz[i], sz[i]*(1+.35*v_)); [o.keyframe_insert(p, frame=f) for p in ('location', 'scale')]
        wx = float(K(t, (.2, 0), (TS, 1))); cp = V(-.10+.95*wx, -4.3+.5*wx, .74)+hand(t); shk = V(0, 0, ring_(t, TS, .03, 9, 7)); setcam(cp+shk, V(-.25+1.05*wx, 0, .92-.12*wx)+shk, 36, 3.5, f, focus=3.9)
if NAME in ('6j', '6k', '6l', '6m', '6n', '6o'):      # a puddle, two people
    from walter import Walter; from cast import crown, cap_at, worn
    eve(); h, b = milo(); cw = worn(b, True); W_ = crown(Walter()); W_.show(False, 0); pd = puddle_(V(.20, -.35, .070), 1.75); rims(V(.2, 0, .8)); from plan import PLAN; Q_ = [(i, L(i), CUES[i]['who']) for _, i in dict((q[0], q[1]) for q in PLAN)[NAME]]; lm = [(i, x) for i, x, k in Q_ if k == 'M']; lw = [(i, x) for i, x, k in Q_ if k == 'W']; WP = V(.64, -.02, .02)
    wet = bpy.data.materials['milo_skin2']; pie2 = None; RP = [mat('rip', 'cfe0f0', .05, coat=1)]; nod_ = lambda t, L_: sum(beats(t, x, i) for i, x in L_)
    if NAME == '6o': pie2 = bpy.data.objects.new('pie2', None); bpy.context.scene.collection.objects.link(pie2); [bpy.context.scene.collection.objects.link(o2) or setattr(o2, 'parent', pie2) for o2 in [o.copy() for o in W_.pie.children]]
    dps = R0(17); wm = mat('drop', 'bcd6ea', .04, coat=1); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); d0 = bpy.context.object; bpy.ops.object.shade_smooth(); d0.data.materials.append(wm); hm_ = V(.168, -.10, -.02); TE_ = []
    for i in range(5): o = bpy.data.objects.new('dr', d0.data); bpy.context.scene.collection.objects.link(o); TE_.append(o)
    bpy.data.objects.remove(d0); T0_ = {'6j': 0, '6k': 3.5, '6l': 5, '6m': 6.5, '6n': 8, '6o': 10}[NAME]
    for f, t in S.frames():
        nm, nw = nod_(t, lm), nod_(t, lw); J = breathe(SIT, t); hop = .05*math.exp(-t*8)*math.cos(t*16) if NAME == '6j' else 0; [J.__setitem__(k, J[k]-V(0, 0, hop)) for k in ('chest', 'neck', 'head', 'shL', 'shR')]
        Jw = {k: v.copy() for k, v in SIT.items()}; [Jw.__setitem__(k, Jw[k]+V(0, 0, -.045+.004*math.sin(t*3))) for k in ('neck', 'head')]; U1 = dict(SITU); Uw = dict(SITU); pw = None; pm_ = None; gx = 0
        gm = {'6j': K(t, (0, 0), (.5, 0), (.8, 1), (L('607')-.25, 1) if NAME == '6j' else (3, 1), (L('607')+.05, 0) if NAME == '6j' else (4, 1)), '6l': 0, '6n': K(t, (0, 0), (.45, 0), (.75, 1)), '6o': K(t, (0, .8), (1.0, 1), (1.6, .3), (2.4, .0))}.get(NAME, .5); gm = float(gm)
        if NAME == '6o':      # breaks the last piece in two
            g = float(K(t, (.10, 0), (.80, 1))); br = float(K(t, (.80, 0), (.95, 1))); tk = float(K(t, (.70, 0), (1.15, 1))); bm = float(K(t, (1.55, 0), (2.05, 1), (2.45, 1), (2.8, .45)))
            wl = V(.17, -.26, .36); wr_ = V(-.20, -.30, .40)*g+V(-.10, -.26, .36)*(1-g); wm_ = V(-.03, -.27, .62); eat = float(K(t, (1.70, 0), (2.15, 1), (2.5, 1), (2.85, .4)))
            pL = wl*(1-eat)+V(.075, -.235, .655)*eat; pR = wr_*(1-tk*0) if t < 1.15 else wr_*(1-float(K(t, (1.15, 0), (1.6, 1))))+V(-.22, -.18, .16)*float(K(t, (1.15, 0), (1.6, 1)))
            Jw.update(elL=V(.29, .02, .40+.06*eat), wrL=pL, hdL=pL+V(-.06, -.055, .02), elR=V(-.30, .0, .40), wrR=pR, hdR=pR+V(-.05, -.07, .02)); Uw.update(haL=V(.3, -.5, .8), haR=V(-.3, -.5, .8))
            tgt = V(.335, -.255, .43); mu_ = V(.060, -.255, .690); q3 = tgt*tk+J['wrL']*(1-tk); q3 = q3*(1-bm)+mu_*bm; J.update(elL=V(.34, .03, .40)*max(tk, .001)+J['elL']*(1-max(tk, .001)), wrL=q3, hdL=q3+(V(.02, -.07, .05)*(1-bm)+V(-.055, -.055, .03)*bm)*tk+V(0, -.06, -.02)*(1-tk)); U1.update(haL=V(.3, -.5, .8)*tk+V(0, 0, -1)*(1-tk) if tk > .02 else V(0, 0, -1)); gx = float(K(t, (2.2, 0), (3.1, 1)))
        J = relen(J); Jw = relen(Jw); mm = {}; [mm.update({k: max(mm.get(k, 0), v) for k, v in say(t, q).items()}) for q in lm]; mw = {}; [mw.update({k: max(mw.get(k, 0), v) for k, v in say(t, q).items()}) for q in lw]
        if NAME == '6o': ch = .32*max(0, math.sin(t*12)); mm['jaw'] = ch*float(K(t, (2.35, 0), (2.5, 1), (3.3, .6)))+.45*float(K(t, (1.85, 0), (2.05, 1), (2.25, 0))); mw['jaw'] = .32*max(0, math.sin(t*13+1))*float(K(t, (2.4, 0), (2.55, 1)))+.45*float(K(t, (1.95, 0), (2.15, 1), (2.35, 0)))
        sad = .55 if NAME in ('6l', '6n', '6o') else .2; b.pose(J, U1, headrot=(1+2.2*nm+(6 if NAME == '6l' else 0), float(K(t, (0, 2), (D, -3)))-2*gm, 24*gm-(9*float(K(t, (0, 0), (.45, 1))) if NAME == '6l' else 0)), frame=f)
        h.pose(up=float(K(t, (0, 30), (D, 28)))+(8 if NAME != '6l' else 2), blink=blinks(t, *[x-.16 for _, x in lm], *[x+dur(i)+.25 for i, x in lm], *((.35, 2.6) if NAME == '6o' else (.22,))), look=(17*gm-(14*float(K(t, (0, 0), (.4, 1))) if NAME == '6l' else 0), -8*gm), brow=(1.2*sad, 1.2*sad), tilt=(6, 4), frown=.12, galaxy=.85*gx, spin=t*1.2, frame=f, **mm)
        lf = {'6o': (.0, 0)}.get(NAME); W_.stand(WP, WS, -14, f); W_.free(Jw, Uw, (-5+2*nw, float(K(t, (0, -4), (D, 5))), -30*(1 if NAME != '6o' else float(K(t, (0, 1), (1.7, .8), (2.4, .1))))), None, f); W_.show(False, f); cap_at(W_, (.42, -.45, -.86), (8, 0, 30), f)
        W_.h.pose(up=62 if NAME == '6j' else 55, blink=blinks(t, *[x-.14 for _, x in lw], D-.3), look=(-15 if NAME != '6o' else float(K(t, (1.6, -14), (2.4, 0))), 6), brow=(1.2, 1.2) if NAME == '6j' else (.9, .4) if NAME == '6k' else (.6, .6), tilt=(8, 8) if NAME == '6k' else (5, 5), smile=.9 if NAME == '6o' else .3, frame=f, **mw)
        if pie2:
            bk = t >= .85; a1 = V(-.05, -.050, .035); 
            for o in W_.pie.children: o.hide_render = False
            M1 = Matrix.LocRotScale(Vector(Jw['hdL']+V(-.035, -.050, .035)), Euler((rad(16), rad(-8), rad(-35))), Vector((1-.30*br, 1, 1))); W_.pie.matrix_basis = M1; [W_.pie.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]; pie2.rotation_mode = 'XYZ'
            wm4 = Matrix.LocRotScale(Vector(WP), Euler((0, 0, rad(-14))), Vector((WS,)*3)); p0 = np.array(wm4 @ Vector(Jw['hdR']+V(.02, -.05, .035))); p1 = J['hdL']+V(-.03, -.050, .035); s2 = float(K(t, (1.02, 0), (1.14, 1))); p2 = p0*(1-s2)+p1*s2; pie2.location = p2; pie2.rotation_euler = (rad(16), rad(-8), rad(-20-15*s2)); k_ = WS*.70*br if bk else 1e-4; pie2.scale = (k_, WS*(1 if bk else 1e-4), WS*(1 if bk else 1e-4)); [pie2.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
        for i, o in enumerate(TE_):      # drops from his hair
            per = 1.3+.27*i; ph_ = ((t+T0_)/per+i*.37) % 1; hp = (b.Hm@np.r_[V((-.158, -.120, .124, .160, -.140)[i], (-.105, -.150, -.150, -.105, -.130)[i], .05), 1])[:3]; d = ph_*per; hold = .55; o.location = hp+V(0, -.012, -.02*min(d, hold)) if d < hold else hp+V(0, -.012, -.011-4.0*(d-hold)**2); s2 = .0062*min(1, d*3); o.scale = (s2, s2, s2*(1+min(1.4, max(0, d-hold)*9))); [o.keyframe_insert(p, frame=f) for p in ('location', 'scale')]
        u = float(K(t, (0, 0), (D, 1))); two = NAME in ('6j', '6o'); wl_ = NAME in ('6k', '6m')
        cp, ct, ln, fo = (V(.26, -3.25+(.18 if NAME == '6j' else .42)*u, .92), V(.27, 0, .70), 45, V(.05, -.05, .9)) if two else (V(.42, -1.68+.08*u, .74), V(.70, 0, .66), 50, V(.62, -.08, .70)) if wl_ else (V(.10, -1.86+.12*u, .98), V(.0, 0, .87), 52, V(0, -.05, .93)); cp = cp+hand(t); setcam(cp, ct+hand(t, .7), ln, 2.8, f, focus=float(np.linalg.norm(cp-fo)))
# ---------------------------------------------------------------- home
def morning():
    warm_world('cfe0f2', .55)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    for n in ('shade', 'note'):
        q = bpy.data.materials.get(n)
        if q: q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .05
    light('AREA', (-2.0, -1.7, 1.9), 150, 'ffe3b4', .7, target=(0, 0, .7)); light('AREA', (1.9, -1.3, 1.4), 38, 'c4dcff', 1.2, target=(0, 0, .8)); light('AREA', (.7, 1.3, 2.0), 40, 'fff0d6', .5, target=(0, .1, 1.0)); light('AREA', (-2.4, .8, 2.6), 90, 'ffe9c4', .3, target=(.4, 3.0, 1.0))
def letter_png():
    I = Image.new('RGB', (900, 1160), (236, 221, 186)); d = ImageDraw.Draw(I); r = R0(8); fp = 'hand.ttf' if os.path.exists('hand.ttf') else 'font.ttf'; ft = lambda z: ImageFont.truetype(fp, z)
    for _ in range(26): x, y, q = r.randint(900), r.randint(1160), r.randint(20, 120); I.paste((228, 209, 168), (x, y, x+q, y+q//2)) if False else None
    ink = (52, 40, 66); d.text((90, 90), 'Dear New York,', font=ft(104), fill=ink)
    for i, s in enumerate(('I had four kids.', 'I blame you.', '', 'I hope somebody\'s', 'eating with you.', 'If not, knock on a', 'door. Bring pie.')): d.text((90+r.randint(-6, 7), 240+i*88), s, font=ft(80), fill=ink)
    d.text((470, 930), 'Walter', font=ft(108), fill=ink); a = np.array(I).astype('f4'); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w-xx), np.minimum(yy, h-yy)); a *= (1-.16*np.exp(-e/45.))[..., None]; a *= (1-.10*np.exp(-(abs(yy-h/3)/5.)**2)-.10*np.exp(-(abs(yy-2*h/3)/5.)**2))[..., None]; return Image.fromarray(a.clip(0, 255).astype('u1'))
def letter(w=.20, h=.258):
    """A folded sheet, slightly curled, written side towards -Y."""
    m = picture('letterm', letter_png(), 0, .85); n = 16; v = []; F = []; uv = []
    for j in range(n+1):
        for i in range(n+1): u, q = i/n, j/n; z = (q-.5)*h; v.append(((u-.5)*w, -.010*math.cos((u-.5)*math.pi)+.006*abs(((q*3) % 1)-.5)*2-.0, z)); uv.append((u, q))
    for j in range(n):
        for i in range(n): k = j*(n+1)+i; F.append((k, k+1, k+n+2, k+n+1))
    o = mesh('letter', v, F, m); L_ = o.data.uv_layers.new() if not o.data.uv_layers else o.data.uv_layers[0]
    for pl in o.data.polygons:
        for li in pl.loop_indices: L_.data[li].uv = uv[o.data.loops[li].vertex_index]
    [setattr(x, 'use_smooth', True) for x in o.data.polygons]; bk = mesh('letterb', [(x, y+.0022, z) for x, y, z in v], [p[::-1] for p in F], mat('lback', 'e6d6b0', .9, sss=.05, bump=[(80, .3, .003, (1, 1, 1))])); bk.parent = o; [setattr(x, 'use_smooth', True) for x in bk.data.polygons]; return o
def pizza(loc, open_=True, rz=0, parent=None):
    e = bpy.data.objects.new('pizza', None); bpy.context.scene.collection.objects.link(e); cb = mat('card_', 'c9a878', .9, bump=[(60, .2, .003, (1, 1, 1))]); O = [bx((0, 0, .018), (.175, .175, .018), cb, .006)]
    if open_:
        O[0].scale = O[0].scale; O.append(bx((0, .195, .175), (.175, .008, .165), cb, .004, (-12, 0, 0))); cr = mat('pzc', 'd3944a', .7, sss=.1, bump=[(60, .5, .005, (1, 1, 1))]); ch = mat('pzs', 'e8b84e', .35, sss=.2, coat=.3, bump=[(40, .4, .006, (1, 1, 1))]); pp = mat('pzp', 'a83222', .4, coat=.3)
        def wd(P, r1, r2, z, t): a = np.arctan2(P[:, 0], -(P[:, 1]-.10)); r = np.hypot(P[:, 0], P[:, 1]-.10); return np.maximum(np.maximum((abs(a)-.42)*.12, np.maximum(r-r2, r1-r)), abs(P[:, 2]-z)-t)
        O += [sculpt('pz1', lambda P: U(.006, wd(P, 0, .205, .042, .005), wd(P, .188, .214, .050, .011)), (-.12, -.14, .03), (.12, .11, .075), .0030, cr, 2), sculpt('pz2', lambda P: wd(P, 0, .186, .049, .0035)+.0016*noise3(P, 50, 4), (-.11, -.12, .035), (.11, .11, .065), .0026, ch, 2)]; [O.append(bpy.context.object) for x, y in ((.0, .015), (-.030, -.045), (.040, -.050), (.012, -.105)) if [bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=.005, location=(x, y, .054), vertices=40), bpy.ops.object.shade_smooth_by_angle(), bpy.context.object.data.materials.append(pp)]]
    else:
        O.append(bx((0, 0, .040), (.178, .178, .006), cb, .004)); I = Image.new('RGBA', (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(I); d.ellipse((60, 60, 540, 540), outline=(178, 44, 34, 255), width=26); d.text((300, 300), 'PIZZA', font=F_(170), fill=(178, 44, 34, 255), anchor='mm'); mk = picture('pzl', I, 0, .85); T = mk.node_tree; tx = next(n for n in T.nodes if n.type == 'TEX_IMAGE'); T.links.new(tx.outputs[1], T.nodes['Principled BSDF'].inputs['Alpha']); k = card('pzl', .27, .27, mk); k.rotation_euler.x = rad(-90); k.location.z = .0475; O.append(k)
    for o in O: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rad(rz)); return e
if NAME in ('7a', '7b', '7c'):
    from cast import worn
    flat(False); morning(); h, b = milo(); cw = worn(b, True); lt = letter(); lt.rotation_mode = 'XYZ'; a = {'7b': '701', '7c': '702'}.get(NAME)
    for f, t in S.frames():
        J = breathe(SEATED, t); U1 = dict(tg=V(0, 0, 1), sn=V(0, -1, .1), ha=V(0, -.6, 1), fa=V(0, -.6, 1)); g = {'7a': float(K(t, (1.35, 0), (2.25, 1)))}.get(NAME, 1.); pk = float(K(t, (.80, 0), (1.25, 1))) if NAME == '7a' else 1
        lo = float(K(t, (L('702')+dur('702')*.30, 0), (L('702')+dur('702')*.30+.5, 1))) if NAME == '7c' else 0; C_ = V(.0, -.345, .60-.10*lo+.004*math.sin(t*2)); HL = C_+V(.125, .035, -.055); HR = C_+V(-.125, .035, -.055)
        PK = dict(elL=V(.345, .14, .42), wrL=V(.245, -.105, .255), hdL=V(.20, -.13, .20)); HO = dict(elL=V(.31, -.02, .43), wrL=HL, hdL=HL+V(-.030, -.050, .035), elR=V(-.31, -.02, .43), wrR=HR, hdR=HR+V(.030, -.050, .035))
        for k in PK: J[k] = J[k]*(1-pk)+PK[k]*pk
        for k in HO: J[k] = J[k]*(1-g)+HO[k]*g
        U1.update(haL=V(0, -.6, 1)*(1-g)+V(.55, -.5, .7)*g, haR=V(0, -.6, 1)*(1-g)+V(-.55, -.5, .7)*g); J = relen(J); cL, cR = J['hdL'], J['hdR']; mid2 = (cL+cR)/2*g+cL*(1-g)
        lt.location = mid2+V(0, -.012, .090*g-.02*(1-g)); lt.rotation_euler = (rad(-26-10*lo)*g, rad(20*(1-g)), 0); sc_ = float(K(t, (1.15, .02), (1.75, 1))) if NAME == '7a' else 1; lt.scale = (sc_,)*3; [lt.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
        # reading means looking at the back of the page from our side: he holds it facing himself
        lt.rotation_euler = (rad(-26-10*lo)*g, 0, math.pi); lt.keyframe_insert('rotation_euler', frame=f)
        if NAME == '7a': hr = (float(K(t, (0, 15), (.55, -4), (.95, 14), (2.2, 13))), float(K(t, (0, 10), (.6, 1))), float(K(t, (0, -8), (.6, 0), (1.0, 12), (1.8, 0)))); fc_ = dict(up=float(K(t, (0, -20), (.22, -20), (.42, 38), (1.0, 26), (2.3, 34))), blink=blinks(t, .62, 1.75), look=K(t, (.45, (0, 0)), (.9, (10, -16)), (1.5, (6, -16)), (1.9, (0, -14))), brow=K(t, (0, (0, 0)), (.45, (.3, .3)), (1.8, (.1, .8))))
        else:
            sc2 = 6*math.sin(t*2.4); tt_ = L('702')+dur('702')*.30 if NAME == '7c' else 9; hr = (float(K(t, (0, 13), (tt_, 12), (tt_+.45, -4))), float(K(t, (0, -2), (tt_, 0), (tt_+.9, 5))), float(K(t, (0, 0), (tt_+1.5, 0), (tt_+2.4, -9)))); fc_ = dict(up=float(K(t, (0, 34), (tt_, 34), (tt_+.35, 58))), blink=blinks(t, .5, tt_-.06, tt_+1.6, tt_+3.0), look=K(t, (0, (sc2, -15)), (tt_-.02, (sc2, -15)), (tt_+.14, (0, 6)), (tt_+1.4, (0, 8)), (tt_+1.7, (-10, 6))), brow=K(t, (0, (.2, .5)), (tt_, (.4, .4)), (tt_+.35, (2.1, 2.1)), (tt_+2.2, (1.3, 1.3))), smile=.30*float(K(t, (tt_+2.0, 0), (tt_+3.2, 1))))
        b.pose(J, U1, headrot=hr, frame=f); h.pose(tilt=(6, 4), frown=.10, frame=f, **fc_); u = float(K(t, (0, 0), (D, 1)))
        if NAME == '7b': cp = V(.14, .34, 1.13)+hand(t, .5); ct = V(.0, -.50, .56); setcam(cp, C_+V(0, 0, .01)+hand(t, .3), 40+3*u, 4.0, f, focus=float(np.linalg.norm(cp-C_))); [setattr(o, 'visible_camera', False) for o in h.root.children_recursive]
        else: cp = V(.10, -2.10+(.10 if NAME == '7a' else .38)*u, 1.02)+hand(t); setcam(cp, V(0, .0, .80+.05*u*(NAME == '7c'))+hand(t, .7), 50, 2.8, f, focus=float(np.linalg.norm(cp-V(0, -.05, .95))))
if NAME == '7d':
    flat(); morning(); pizza((0, -1.25, -.062), True, 8); noodles((-.30, -1.12, -.062), 25, name='c1', sc=1.15); light('AREA', (-.9, -1.9, 1.0), 22, 'ffe3b4', .5, target=(0, -1.25, 0))
    for f, t in S.frames(): u = float(K(t, (0, 0), (D, 1))); setcam(V(-.12+.10*u, -1.98+.10*u, .62-.06*u)+hand(t, .5), V(0, -1.20, .02), 50, 4.0, f)
def horse_photo():
    p = 'horse_photo.png'; assert os.path.exists(p), 'run t_photo.py first'; return Image.open(p).convert('RGB')
def frame_pic(loc, s_=1):
    wd = mat('pfr', '4a2c1a', .35, coat=.4); bx(loc, (.17*s_, .016, .215*s_), wd, .012); bx((loc[0], loc[1]-.012, loc[2]), (.148*s_, .008, .192*s_), mat('pmt', 'efe6d2', .8), .003); c_ = card('hph', .235*s_, .320*s_, picture('hph', horse_photo(), .12, .3)); c_.location = (loc[0], loc[1]-.0225, loc[2])
def hallway(side):
    warm_world('b8b4a8', .34); wl = mat('hw', '6d8a74', .85, bump=[(40, .1, .003, (1, 1, 1))]); wn = mat('hwn', 'dcd2ba', .6); fl_ = mat('hwf', '8a6a4c', .5, coat=.2, bump=[(20, .2, .005, (.1, 1, 1))])
    if side == 'him': bx((0, 1.9, 1.2), (4, .05, 2.4), wl, .01); bx((0, 1.84, .10), (4, .03, .55), wn, .01); [bx((x_, 1.84, .67), (1.66, .05, .03), wn, .01) for x_ in (-2.33, 2.23)]; dr = mat('hdoor', '7a3b2a', .45, coat=.3); bx((-.05, 1.84, .85), (.52, .04, 1.25), dr, .015); [bx((-.05+x, 1.79, z), (.18, .012, .34), dr, .012) for x in (-.24, .24) for z in (.42, 1.30)]; sign('4A', (.09, .06), (-.05, 1.78, 1.80), 0, (214, 176, 90), (40, 28, 20), None, 'n4a'); bx((-.62, 1.83, .9), (.05, .06, 1.35), wn, .01); bx((.52, 1.83, .9), (.05, .06, 1.35), wn, .01); bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=(.36, 1.76, .82)); bpy.context.object.data.materials.append(mat('brass', 'd0a24a', .22, metal=1)); bpy.ops.object.shade_smooth()
    light('AREA', (-1.3, -1.8, 2.0), 80, 'ffdca8', .8, target=(0, 0, .85)); light('AREA', (1.7, -.9, 1.3), 30, 'bcd0ff', 1.0, target=(0, 0, .85)); light('AREA', (.6, 1.3, 2.1), 42, 'ffd9a0', .5, target=(0, .05, .95)); light('AREA', (0, .9, 2.6), 40, 'ffe6c0', 1.0, target=(0, 1.9, .8))
if NAME in ('7e', '7g', '7h', '7k'):
    from cast import worn
    hallway('him'); h, b = milo(); cw = worn(b); bxp = pizza((0, 0, 0), False); bxp.rotation_mode = 'QUATERNION'; a = {'7g': '704', '7h': '705', '7k': '706'}.get(NAME)
    for f, t in S.frames():
        J = breathe(STAND, t); up_ = {'7h': float(K(t, (.05, 0), (.45, 1)))}.get(NAME, 0.); Bc = V(.17, -.37, .335+.215*up_)+V(-.12*up_, 0, 0); J.update(elL=V(.33, .02, .40), wrL=Bc+V(.115, .10, -.045), hdL=Bc+V(.085, .015, -.040)); kn = 0; ta = L(a) if a else 9; e = ta+dur(a) if a else 9; n = beats(t, ta, a) if a else 0
        if NAME == '7e': rs = float(K(t, (.25, 0), (.75, 1), (1.60, 1), (2.05, .15))); kn = max([0]+[math.exp(-((t-x)/.045)**2) for x in (.92, 1.12, 1.32)]); J.update({k: J[k]*(1-rs)+v*rs for k, v in dict(elR=V(-.30, -.06, .50), wrR=V(-.225, -.27-.055*kn, .70), hdR=V(-.205, -.34-.060*kn, .765)).items()})
        elif NAME == '7h': J.update(elR=V(-.33, .02, .40), wrR=(Bc+V(-.115, .10, -.045))*up_+J['wrR']*(1-up_), hdR=(Bc+V(-.085, .015, -.040))*up_+J['hdR']*(1-up_))
        J = relen(J); b.pose(J, dict(SU, haL=V(-.6, .2, .8), haR=V(.6, .2, .8) if up_ > .02 else V(0, -1, .1)), headrot={'7e': (float(K(t, (0, 9), (.6, 0), (1.5, 0), (1.95, 3))), 2, float(K(t, (0, 0), (1.55, 0), (1.9, 8)))), '7g': (2.2*n+1, float(K(t, (0, -3), (D, 3))), 0), '7h': (2.2*n+1-3*up_, float(K(t, (0, 0), (ta, -5))), 0), '7k': (float(K(t, (0, 0), (ta, 2)))+2.2*n, float(K(t, (0, 5), (ta, 0))), float(K(t, (0, -16), (ta-.35, -16), (ta-.05, 0))))}[NAME], frame=f)
        bw = J['hdL'] if not up_ else (J['hdL']*(1-.5*up_)+J['hdR']*.5*up_); Mx = np.array(Matrix.LocRotScale(Vector(bw*(1 if not up_ else 1)+V(-.085*(1-up_), -.02, .022)), Euler((rad(10+22*up_), 0, rad(-6*(1-up_)))), None)); place(bxp, Mx, f)
        m = say(t, (a, ta)) if a else {}; h.pose(up={'7k': float(K(t, (0, 34), (ta, 28)))}.get(NAME, float(K(t, (0, 30), (D, 32)))), blink=blinks(t, *((.55, 1.7) if NAME == '7e' else (ta-.16, e+.3) if NAME != '7k' else (.45, ta-.20))), look={'7e': K(t, (0, (0, -10)), (.5, (0, 0)), (1.6, (0, 0)), (1.8, (8, 0))), '7k': K(t, (0, (-16, 3)), (ta-.40, (-16, 3)), (ta-.22, (0, 0)))}.get(NAME, (0, -3)), brow={'7g': K(t, (0, (0, 0)), (ta+.8, (.5, .5)), (D, (.8, .8))), '7h': K(t, (0, (.2, .2)), (ta, (.1, .9))), '7k': K(t, (0, (.0, .9)), (ta-.3, (.0, .9)), (ta, (-.2, -.1)))}.get(NAME, (0, 0)), tilt=(6, 4), frown=.12, frame=f, **m)
        u = float(K(t, (0, 0), (D, 1))); z0 = {'7e': 0, '7g': .22, '7h': .10, '7k': .30}[NAME]; cp = V(.10, -2.35+z0+.12*u, .96)+hand(t); setcam(cp, V(.03, 0, .74+.35*z0)+hand(t, .7), 48, 2.8, f, focus=float(np.linalg.norm(cp-V(0, -.05, .92))))
if NAME in ('7f', '7i', '7j'):
    from cast import neighbor, adult
    hallway('her'); wl = bpy.data.materials['hw']; ins = mat('ins', 'c98f6a', .85, bump=[(40, .1, .003, (1, 1, 1))]); wn = bpy.data.materials['hwn']; bx((0, 2.15, 1.2), (2.6, .05, 2.4), ins, .01); [bx((sx*1.47, .34, 1.2), (.90, .06, 2.4), wl, .01) for sx in (-1, 1)]; bx((0, .34, 2.42), (1.0, .06, .50), wl, .01); [bx((sx*.585, .30, .85), (.045, .10, 1.10), wn, .012) for sx in (-1, 1)]; bx((0, .30, 1.93), (.63, .10, .045), wn, .012)
    bx((0, .60, -.735), (2.6, 1.6, .05), bpy.data.materials['hwf'], .01); bx((0, 2.09, -.60), (2.6, .02, .09), wn, .008)
    frame_pic((-.30, 2.08, 1.24), 1.0); bx((.55, 1.95, .30), (.30, .16, .42), mat('sidet', '5b3a26', .5, coat=.2), .02); sh_ = mat('shd2', 'ffdca8', .9, emis=('ffc070', 3)); bpy.ops.mesh.primitive_cone_add(radius1=.15, radius2=.10, depth=.20, location=(.55, 1.93, 1.02), vertices=48); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(sh_); tube('lst', [(.55, 1.93, .72), (.55, 1.93, .95)], [.03, .012], wn, 12, 3); light('POINT', (.35, 1.62, 1.15), 16, 'ffc070', .15)
    dr = mat('hdoor', '7a3b2a', .45, coat=.3); hg = bpy.data.objects.new('hinge', None); bpy.context.scene.collection.objects.link(hg); hg.location = (.54, .36, 0); n0 = set(bpy.data.objects); bx((-.54, .0, .85), (.54, .025, 1.06), dr, .012); [bx((-.54+x, -.030, z), (.18, .010, .30), dr, .012) for x in (-.25, .25) for z in (.42, 1.25)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=(-1.0, -.07, .82)); bpy.context.object.data.materials.append(mat('brass', 'd0a24a', .22, metal=1)); bpy.ops.object.shade_smooth(); [setattr(o, 'parent', hg) for o in set(bpy.data.objects)-n0]
    h, b = neighbor(); a = '703' if NAME == '7f' else None
    for f, t in S.frames():
        op = {'7f': float(K(t, (.10, 0), (.60, 68), (D, 70))), '7i': float(K(t, (0, 70), (1.0, 70), (1.55, 104))), '7j': 104.}[NAME]; hg.rotation_euler = (0, 0, rad(-op)); hg.keyframe_insert('rotation_euler', frame=f); wy = {'7f': 1.62-.90*float(K(t, (.36, 0), (.98, 1))), '7i': .72+.10*float(K(t, (1.25, 0), (1.95, 1))), '7j': .82}[NAME]; wx = {'7f': -.22, '7i': -.22+.48*float(K(t, (1.25, 0), (1.95, 1))), '7j': .26}[NAME]
        J = adult(breathe(STAND, t)); ta = L(a) if a else 9; n = beats(t, ta, a) if a else 0; st_ = (float(K(t, (.36, 0), (.55, 1), (.85, 1), (1.0, 0))) if NAME == '7f' else 0)*abs(math.sin(t*11)); Ju = up6(J, (wx, wy, .012*st_)); side_ = float(K(t, (1.1, 0), (1.8, 1))) if NAME == '7i' else 0
        b.pose(relen(Ju), SU, headrot=(float(K(t, (0, 6), (.7, 0)))+2.2*n if NAME == '7f' else float(K(t, (0, 5), (.55, 7), (.95, -3))), float(K(t, (0, 9), (D, 4))) if NAME == '7f' else float(K(t, (0, 3), (.55, -7), (1.0, 2))), float(K(t, (0, 0), (1.2, 0), (1.9, -14))) if NAME == '7i' else 0), frame=f)
        h.pose(up=float(K(t, (0, 20), (ta, 32))) if NAME == '7f' else float(K(t, (0, 30), (.9, 44))), blink=blinks(t, .72, D-.2) if NAME == '7f' else blinks(t, .15, .82), look=(0, -2) if NAME == '7f' else K(t, (0, (0, -16)), (.55, (0, -16)), (.75, (0, 0)), (D, (6, 0))), brow=(.1, .5) if NAME == '7f' else K(t, (0, (-.1, .6)), (.6, (-.2, .7)), (1.0, (.5, .5))), tilt=(6, 4), smile=0 if NAME == '7f' else .75*float(K(t, (.8, 0), (1.3, 1))), frown=.15 if NAME == '7f' else 0, frame=f, **(say(t, (a, ta)) if a else {}))
        u = float(K(t, (0, 0), (D, 1)))
        if NAME == '7j': cp = V(-.34+.03*u, .80+.32*u, 1.25)+hand(t, .6); setcam(cp, V(-.30, 2.06, 1.24)+hand(t, .4), 56, 2.8, f)
        else: cp = V(-.10, -1.95+.10*u, .98)+hand(t); setcam(cp, V(-.06, .5, .82)+hand(t, .7), 46, 2.8 if NAME == '7f' else 5.6, f, focus=float(np.linalg.norm(cp-V(wx, wy-.05, .88))))
# ---------------------------------------------------------------- the jail
JW = V(.50, -.155, .085); JM = V(-.24, 0, 0)      # where Walter and Milo sit
def cell():
    warm_world('8a94a8', .30); bk = sets_bricks('cellb', '8f7f74', '7f7068'); bx((0, .62, 1.2), (3, .10, 1.8), bk, .01); bx((0, -1.0, -.346), (3, 2, .05), mat('cfl', '6f675f', .85, bump=[(18, .5, .012, (1, 1, 1)), (90, .3, .004, (1, 1, 1))]), .01); wd = mat('bench', '6d4629', .55, coat=.15, bump=[(22, .35, .006, (.1, 1, 1))])
    for y in (-.20, .02, .24): bx((0, y, .045), (1.6, .100, .028), wd, .012)
    ir = mat('bars', '2b2f33', .4, metal=.7); [bx((x, .02, -.20), (.035, .22, .22), ir, .01) for x in (-1.1, 0.1, 1.2)]; [tube('chain', [(sx*1.35, .50, .85), (sx*1.35, .10, .10)], [.013]*2, ir, 6, 2) for sx in (-1, 1)]
    boxes('winr', [((.12, .50, 2.02), (.36, .05, .05)), ((.12, .50, 1.50), (.36, .05, .05)), ((-.24, .50, 1.76), (.05, .05, .30)), ((.48, .50, 1.76), (.05, .05, .30))], mat('wst', 'a89c8c', .8), .012); bx((.12, .54, 1.76), (.32, .02, .24), mat('sky_', 'fff0d0', .5, emis=('ffe7b8', 2.2)), 0); [tube('wb', [(x, .485, 1.52), (x, .485, 2.0)], [.014]*2, ir, 6, 2) for x in (-.06, .12, .30)]
    I = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(I)
    for g in range(3):
        for i in range(4): d.line((60+g*280+i*48, 60+7*((i*5+g) % 3), 66+g*280+i*48, 300-9*((i+g) % 2)), fill=(236, 228, 214, 235), width=11)
        d.line((36+g*280, 250, 236+g*280, 110), fill=(236, 228, 214, 235), width=11)
    mk = picture('tally', I, 0, .9); T = mk.node_tree; tx = next(n for n in T.nodes if n.type == 'TEX_IMAGE'); T.links.new(tx.outputs[1], T.nodes['Principled BSDF'].inputs['Alpha']); c_ = card('tal', .46, .215, mk); c_.location = (-.88, .512, 1.05)
    light('AREA', (-1.5, -1.9, 1.9), 92, 'ffdcae', .8, target=(.1, 0, .8)); light('AREA', (1.9, -1.2, 1.4), 34, '9fc0ff', 1.0, target=(.1, 0, .8)); light('AREA', (.3, .35, 2.1), 34, 'ffe9c0', .4, target=(.1, 0, .85)); return ir
JL = {'5a': 'two', '5f': 'two', '5b': 'w', '5d': 'w', '5g': 'w', '5i': 'w', '5c': 'm', '5e': 'm', '5h': 'm', '5j': 'm'}
if NAME in JL:
    from walter import Walter; from plan import PLAN
    sets_bricks = NY.sets.bricks; ir = cell(); vw = JL[NAME]; h, b = milo(); W_ = Walter(); Q_ = [(i, L(i), CUES[i]['who']) for _, i in dict((q[0], q[1]) for q in PLAN)[NAME]]; lm = [(i, t0) for i, t0, k in Q_ if k == 'M']; lw = [(i, t0) for i, t0, k in Q_ if k == 'W']
    if vw == 'two': [tube('bar', [(x, -1.55, -.5), (x, -1.55, 2.6)], [.017]*2, ir, 8, 2) for x in (-.62, .13, .88)]
    say_ = lambda t, L_: say(t, *L_) if L_ else {}; act = lambda t, L_: max([0]+[float(K(t, (t0-.15, 0), (t0+.05, 1), (t0+dur(i), 1), (t0+dur(i)+.25, 0))) for i, t0 in L_]); nod_ = lambda t, L_: sum(beats(t, t0, i) for i, t0 in L_)
    ate = {'5a': L('504')-.56 if NAME == '5a' else 0}.get(NAME, -1)
    for f, t in S.frames():
        am, aw = act(t, lm), act(t, lw); nm, nw = nod_(t, lm), nod_(t, lw); T0 = t+f0/FPS
        # who looks at whom: Milo mostly straight ahead, a glance when he speaks; Walter can't stop looking at him
        gm = {'5a': K(t, (0, 0), (L('501')-.45, 0), (L('501')-.10, 1), (L('502')+.8, 1), (L('503')-.35, 1.15), (L('504')+.75, 1), (L('504')+1.10, 0)) if NAME == '5a' else 0, '5f': K(t, (0, .7), (L('505')+.5, .8), (L('506')-.2, 0)) if NAME == '5f' else 0, '5c': K(t, (0, .6), (.30, .6), (.50, 0)), '5e': K(t, (0, .9), (L('523')-.25, .9), (L('523')+.05, 0)) if NAME == '5e' else 0, '5h': K(t, (0, .5), (.35, 0)), '5j': K(t, (0, .8), (.75, .8), (1.15, 0))}.get(NAME, .3); gm = float(gm)
        dn = float(K(t, (L('503')-.30, 0), (L('503')-.05, 1), (L('504')-.1, 1), (L('504')+.3, .2))) if NAME == '5a' else 0
        J = {k: v.copy() for k, v in SEATED.items()}; J.update(elL=V(.290, .00, .43), wrL=V(.175, -.245, .275), hdL=V(.105, -.300, .240), elR=V(-.290, .00, .43), wrR=V(-.160, -.240, .285), hdR=V(-.085, -.290, .250)); [J.__setitem__(k, J[k]+V(.004*drift(T0*.6), 0, .004*math.sin(T0*2.2))) for k in ('chest', 'neck', 'head', 'shL', 'shR')]; J = {k: v+JM for k, v in relen(J).items()}
        rs = float(K(t, (.95, 0), (1.25, 1), (1.55, 1), (2.1, .15))) if NAME == '5j' else 0; nd = 7*math.exp(-((t-L('504')-1.22)/.15)**2) if NAME == '5a' else 0
        b.pose(J, dict(tg=V(0, 0, 1), sn=V(0, -1, .1), ha=V(0, -.5, 1), fa=V(0, -.6, 1)), headrot=(1+2.2*nm+nd+5*dn+(float(K(t, (1.5, 0), (2.4, 9))) if NAME == '5j' else 0), float(K(t, (0, 2), (D, -3)))-3*gm, 20*gm), frame=f)
        mm = say_(t, lm); mm['jaw'] = max(mm.get('jaw', 0), .30*rs)
        h.pose(up=float(K(t, (0, 28), (D, 26)))+6*rs, blink=blinks(t, *[t0-.18 for _, t0 in lm], *[t0+dur(i)+.30 for i, t0 in lm], *((.85, 1.75) if NAME == '5j' else (D+9,))), look=(16*min(gm, 1)+3*math.sin(T0*.7)*(gm < .05)*0, -10*dn+(float(K(t, (1.35, 0), (1.55, -14))) if NAME == '5j' else 0)), brow=(.10*am+.1*rs, .10*am+(.9 if NAME == '5a' and t > L('504')+.9 else 0)*float(K(t, (L('504')+.9 if NAME == '5a' else 0, 0), ((L('504')+1.2) if NAME == '5a' else 1, 1)))+.7*rs), tilt=(6, 4), frown=.14, frame=f, **mm)
        # Walter: legs swinging, pie, big eyes
        Jw = {k: v.copy() for k, v in SEATED.items()}; bob = .004*math.sin(T0*2.9)+.012*aw*abs(math.sin(T0*5)); [Jw.__setitem__(k, Jw[k]+V(-.012, 0, bob-(.045 if k in ('neck', 'head') else 0))) for k in ('chest', 'neck', 'head', 'shL', 'shR')]
        for i, s_ in enumerate('LR'): g = .085*math.sin(T0*3.1+i*2.6); Jw['an'+s_] = Jw['an'+s_]+V(0, g-.03, abs(g)*.2); Jw['ft'+s_] = Jw['ft'+s_]+V(0, g*1.15-.03, abs(g)*.3)
        has = NAME == '5a' and t < ate; eat = float(K(t, (ate-.75, 0), (ate-.24, 1), (ate+.10, 1), (ate+.55, 0))) if NAME == '5a' else 0; push = float(K(t, (ate-.18, 0), (ate, 1))) if NAME == '5a' else 0
        hold = V(.140, -.265, .40) if has else V(.17, -.245, .275)
        if NAME == '5a' and not has: hold = V(.17, -.245, .275)
        Jw.update(elL=V(.275, -.02, .40), wrL=hold, hdL=hold+V(-.060, -.055, .025), elR=V(-.285, .02, .42), wrR=V(-.20, -.225, .275), hdR=V(-.14, -.285, .245)); Jw = relen(Jw)
        chew = .30*max(0, math.sin((t-ate)*13))*float(K(t, (ate+.08, 0), (ate+.16, 1), (L('504')-.06, 1), (L('504')+.02, 0))) if NAME == '5a' else 0; mw = say_(t, lw); mw['jaw'] = max(mw.get('jaw', 0), chew, 1.15*float(K(t, (ate-.42, 0), (ate-.22, 1), (ate-.02, 1), (ate+.08, 0))) if NAME == '5a' else 0); gw = {'5a': float(K(t, (0, 0), (L('501')+.4, 0), (L('501')+.7, 1), (L('504')-.40, .6), (L('504')+.05, 1))) if NAME == '5a' else 0}.get(NAME, 1.)
        W_.stand(JW, .74, 0, f); UW, HW = (dict(tg=V(0, 0, 1), sn=V(0, -1, .1), haL=V(.3, -.5, .8), haR=V(0, -.5, 1), fa=V(0, -.6, 1)), (2+2*nw-7*gw*(vw != 'two')*0-6*gw, float(K(t, (0, -3), (D, 5)))+4*gw, -26*gw+(8*math.sin((t-lw[0][1])*15)*math.exp(-((t-lw[0][1]-.25)/.3)**2) if NAME in ('5d',) else 0))); PM = 'hand' if has else None
        if eat > 0:      # the evidence goes in his mouth: the slice turns round, tip first, and the hand follows it all the way
            W_.free(Jw, UW, HW, None); H4 = W_.b.Hm; mo = (H4@np.array([0, -.150, -.104, 1]))[:3]; fwd = H4[:3, 1]; e_ = eat; q = push
            Rz = lambda e: Euler((rad(16-30*e), rad(-8*(1-e)), rad(-35-128*e))).to_matrix()
            Rm = np.array(Rz(e_)); tip = Rm@V(0, -1, 0); Pm = mo-(np.array(Rz(1))@V(0, -1, 0))*(.112-.085*q); P0 = Jw['hdL']+V(-.045, -.050, .035)
            arc = V(0, -.05, 0)*math.sin(math.pi*e_); Pc = P0*(1-e_)+Pm*e_+arc; sc = 1-.62*q
            go = V(-.045, -.050, .035)*(1-e_)+(tip*(.055*sc)+V(0, 0, .030*sc))*e_; hd = Pc-go; la, lb, lh = LEN['elL'], LEN['wrL'], LEN['hdL']
            dh = Jw['hdL']-Jw['wrL']; dh = dh/np.linalg.norm(dh)*(1-e_)+V(-.62, .10, .78)*e_; dh /= np.linalg.norm(dh); wr = hd-dh*lh; sh = Jw['shL']; v = wr-sh; dd = min(np.linalg.norm(v), (la+lb)*.995); v /= np.linalg.norm(v)
            ca = (la*la+dd*dd-lb*lb)/(2*la*dd); pole = (Jw['elL']-sh)*(1-e_)+V(.75, -.25, -.60)*e_; pole = pole-v*(pole@v); pole /= np.linalg.norm(pole)
            Jw['elL'] = sh+v*(la*ca)+pole*(la*math.sqrt(max(0, 1-ca*ca))); Jw['wrL'] = sh+v*dd; Jw['hdL'] = Jw['wrL']+dh*lh
            if has: PM = np.eye(4); PM[:3, :3] = Rm@np.diag([sc, 1-.45*q, sc]); PM[:3, 3] = Pc
        W_.free(Jw, UW, HW, PM, f); W_.pie.keyframe_insert('scale', frame=f)
        W_.h.pose(up=54+4*aw, blink=blinks(t, *[t0-.14 for _, t0 in lw], .55 if NAME in ('5i', '5g') else 9, D-.35), look=(-16*gw, 5*gw), brow=(.45+.5*aw, .45+.5*aw) if NAME != '5i' else (.7, .7), tilt=(5, 5) if NAME != '5i' else (11, 11), smile={'5i': .15, '5g': .35}.get(NAME, .75), frame=f, **mw)
        u = float(K(t, (0, 0), (D, 1)))
        if vw == 'two': cp = V(.10, -3.10+.16*u, .92)+hand(t); ct = V(.10, 0, .66); ln = 44; fc = 3.02-.16*u
        elif vw == 'w': cp = V(.17, -1.62+.09*u, .80)+hand(t); ct = V(.49, 0, .72); ln = 52; fc = float(np.linalg.norm(cp-V(.49, -.10, .75)))
        else: z = .30*u if NAME == '5j' else .09*u; cp = V(.05, -1.98+z, .99)+hand(t); ct = V(-.235, 0, .90); ln = 52; fc = float(np.linalg.norm(cp-V(-.24, -.02, .96)))
        setcam(cp, ct+hand(t, .7), ln, 3.0, f, focus=fc)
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
