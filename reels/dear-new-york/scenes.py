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
        sign('LEMONADE', (.40, .15), (-.47, .84, .655), 5, (246, 232, 200), (150, 40, 30), 'only lemonade', 'lem')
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
        if H: q = K(t, (e+.22, (.95, .62, .62)), (e+1.05, (.47, .34, .10))); H.bite(V(0, .12, .80)+q, yaw=-38, pitch=4+1.5*math.sin(t*2), roll=0, frame=f); H.pose(look=(-18, -4), blink=blinks(t, e+1.35), frame=f)
        u = float(K(t, (0, 0), (D, 1))); cp = V(.04, -2.02+(.10 if NAME == '4i' else .06)*u, .98)+hand(t); setcam(cp, V(.0+.05*sd, 0, .81+.03*sd)+hand(t, .7), 47, 3.4, f, focus=float(np.linalg.norm(cp-V(0, -.05, .92))))
if NAME == '4j':
    from cast import bartender, adult
    saloon('shop'); h, b = bartender(); a = '410'; mg = bpy.data.materials.new('glassm'); mg = mat('mug', 'dfe9ea', .08, coat=1); mug = sculpt('mug', lambda P: sub(.004, U(.010, cap(P*V(1, 1, 1), (0, 0, .045), (0, 0, .075), .042), ring(P, (.048, 0, .060), .026, .008, (1, 1, 1), (90, 0, 0))), cap(P, (0, 0, .055), (0, 0, .2), .034)), (-.06, -.06, -.01), (.10, .06, .13), .0034, mg, 1); cl = mat('cloth', 'efe6d2', .95, sheen=.4, bump=[(200, .4, .003, (1, 1, 1))]); rag_ = sculpt('ragc', lambda P: ell(P, (0, 0, 0), (.060, .044, .040))+.007*noise3(P, 40, 3), (-.09, -.07, -.07), (.09, .07, .07), .0042, cl, 2)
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
        Mk = b.T['chest_']@np.array(Matrix.LocRotScale(Vector((.03, -.150, -.735)), Euler((rad(4), rad(10), 0)), None)); ph.hide_render = t < DR-1e-6; ph.keyframe_insert('hide_render', frame=f)
        if t >= DR-1e-6:
            if M0 is None: M0 = Mk.copy(); c0 = M0[:3, 3].copy()
            d = t-DR; end = V(c0[0]-.06, c0[1]-.52, .014)
            if d < FA: q = d/FA; p = c0+(end-c0)*V(q, q, q*q*.85+q*.15)
            else: e_ = d-FA; p = end+V(.03*min(1, e_*4), 0, .045*max(0, math.sin(math.pi*min(1, e_/.17))))
            R_ = np.array(Matrix(M0).to_quaternion().slerp(Euler((rad(-78), 0, rad(-14))).to_quaternion(), float(K(d, (0, 0), (FA, .94), (FA+.17, 1)))).to_matrix()); Mk = np.eye(4); Mk[:3, :3] = R_; Mk[:3, 3] = p
        place(ph, Mk, f); w = float(K(t, (DR+.1, 0), (DR+1.35, 1))); setcam(V(.10+.0*w, -3.30+1.15*w, 1.02-.36*w)+hand(t), V(.16-.10*w, 0-.55*w, 1.12-1.02*w)+hand(t, .7), 42+10*w, 3.2, f)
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
