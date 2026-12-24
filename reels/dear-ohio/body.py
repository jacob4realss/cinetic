"""Clothed body: one soft skinned mesh per garment, posed from joint positions. Head centre = origin at rest."""
from people import *
def noise3(P, f, seed):
    r = R0(seed); o = 0
    for i in range(7): k = r.randn(3)*f; o = o+np.sin(P@k+r.rand()*6.28)
    return o/7**.5
J0 = dict(hip=(0, .03, -.90), chest=(0, .03, -.52), neck=(0, .045, -.33), head=(0, .03, -.05),
  sh=(.168, .035, -.405), el=(.355, .04, -.60), wr=(.520, .0, -.775), hd=(.60, -.02, -.86), th=(.088, .03, -.92), kn=(.108, .0, -1.22), an=(.112, .045, -1.50), ft=(.118, -.10, -1.55))
def joints(d):
    o = {}
    for k, v in d.items():
        if v[0] and k in ('sh', 'el', 'wr', 'hd', 'th', 'kn', 'an', 'ft'): o[k+'L'] = V(*v); o[k+'R'] = V(-v[0], v[1], v[2])
        else: o[k] = V(*v)
    return o
BONES = [('spine', 'hip', 'chest'), ('chest_', 'chest', 'neck'), ('neck_', 'neck', 'head')]+[(n+s, a+s, b+s) for s in 'LR' for n, a, b in (('ua', 'sh', 'el'), ('fa', 'el', 'wr'), ('ha', 'wr', 'hd'), ('tg', 'th', 'kn'), ('sn', 'kn', 'an'), ('fo', 'an', 'ft'))]
def frame_(a, b, up):
    y = b-a; y = y/np.linalg.norm(y); x = np.cross(y, up); x /= np.linalg.norm(x)+1e-9; z = np.cross(x, y); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = a; return M
FWD = V(0, -1, 0.001)
class Body:
    def __init__(s, head, kid=False, cloth='d39a16', pants='6d6b6c', skin='dd9a76'):
        s.h = head; s.kid = kid; s.J = joints(J0); s.name = head.name; n = s.name
        X2 = lambda P: np.c_[abs(P[:, 0]), P[:, 1:]]
        if not kid: cm = mat(n+'_hoodie', vcol=True, rough=.92, sheen=.5, bump=[(420, .22, .002, (1, 1, 1)), (90, .16, .004, (1, 1, .5)), (14, .22, .012, (1, 1, 2.2))])
        else: cm = mat(n+'_shirt', vcol=True, rough=.85, sheen=.25, bump=[(600, .16, .0015, (1, 1, .2)), (16, .26, .012, (2, 2, .8))])
        pm = mat(n+'_pants', pants, .9, sheen=.35, bump=[(420, .2, .002, (1, 1, 1)), (13, .24, .012, (1, 1, 2.4))])
        sm = mat(n+'_skin2', skin, .46, sss=.2, coat=.05, bump=[(240, .08, .002, (1, 1, 1))]); s.sm = sm
        def folds(P):
            X = X2(P); e = V(*J0['el']); w = V(*J0['wr']); d = (w-e)/np.linalg.norm(w-e); a = (X-e)@d
            f = .0055*np.exp(-(a/.085)**2)*np.sin(a*125+2.2*noise3(X, 9, 1))*(X[:, 0] > .2)+.005*np.exp(-((a-.17)/.06)**2)*np.sin(a*150+1.5*noise3(X, 9, 2))
            f += .0055*np.exp(-((P[:, 2]+.79)/.055)**2)*np.sin(P[:, 2]*105+2.4*noise3(P, 7, 3))*(X[:, 0] < .26)+.0035*noise3(P, 13, 4); return f
        def top(P):
            X = X2(P); sh, el, wr = J0['sh'], J0['el'], J0['wr']
            d = U(.09, ell(P, (0, .035, -.52), (.172, .122, .19)), ell(P, (0, .025, -.70), (.186, .142, .175)))
            d = U(.05, d, path(X, [(.05, .04, -.375), sh, el, wr], [.075, .083, .073, .066], .03)); d = d+folds(P)
            d = np.maximum(d, -(P[:, 2]+.862)*1.0-0*P[:, 0]) if False else U(.030, np.maximum(d, -(P[:, 2]+.872)), ring(P, (0, .025, -.862), .152, .026, (1.0, .80, 1.35)))
            u = (V(*wr)-V(*el)); u = u/np.linalg.norm(u); c = V(*wr)+u*.004
            if not kid:
                d = U(.012, d, cap(X, c-u*.012, c+u*.032, .050, .044))
                hood = U(.05, ring(P, (0, .035, -.318), .108, .036, (1, .98, 1.25), (20, 0, 0)), ell(P, (0, .160, -.40), (.125, .058, .115), (-14, 0, 0)))+.004*noise3(P, 24, 6); d = U(.022, d, hood)
                q = np.maximum(np.maximum(abs(P[:, 0])-.118+.55*np.clip(P[:, 2]+.745, 0, .1), abs(P[:, 2]+.735)-.072), P[:, 1]); d = U(.004, d, np.maximum(d-.0085, q))
            else: d = U(.010, d, ring(P, (0, .035, -.338), .070, .013, (1, 1, 1.1), (12, 0, 0)))
            d = sub(.012, d, cap(X, c+u*.02, c+u*.12, .036)); return sub(.02, d, cap(P, (0, .03, -.33), (0, .02, -.10), .074 if not kid else .060, .10 if not kid else .068))
        t = sculpt(n+'_top', top, (-.64, -.18, -.92), (.64, .27, -.20), .0058, cm, 1); P = verts(t); b = V(*srgb(cloth)); c = np.repeat(b[None], len(P), 0)
        if not kid:
            st = np.clip(1.6*(blob(P+.012*np.c_[noise3(P, 40, 8), 0*P[:, 0], noise3(P, 40, 9)], (.050, -.12, -.600), (.058, .09, .062))-.35), 0, .6)[:, None]; c = c*(1-st)+V(*srgb('8a4d0a'))*st
        c = c*(1+.05*noise3(P, 18, 12))[:, None]; paint(t, c)
        def legs(P):
            X = X2(P); d = U(.05, ell(P, (0, .03, -.90), (.150, .112, .085)), path(X, [J0['th'], J0['kn'], (.111, .038, -1.42)], [.094, .078, .056], .03)); a = X[:, 2]
            d += .005*np.exp(-((a+1.22)/.08)**2)*np.sin(a*110+2*noise3(X, 9, 5))+.0055*np.exp(-((a+1.36)/.05)**2)*np.sin(a*135+2*noise3(X, 9, 7))+.003*noise3(X, 14, 8)
            return U(.012, d, cap(X, (.112, .040, -1.425), (.112, .042, -1.450), .056, .054))
        l = sculpt(n+'_legs', legs, (-.27, -.12, -1.60), (.27, .17, -.80), .0062, pm, 1)
        A = V(*J0['an'])
        def foot(P, toes):
            Q = P-V(.112, .045, -1.56); d = U(.04, cap(Q, (0, -.004, .15), (0, .005, 0), .034, .038), ell(Q, (0, .02, -.022), (.042, .05, .034)), ell(Q, (.004, -.075, -.024), (.048, .085, .030)))
            if toes:
                for i, (x, y, r) in enumerate(((-.030, -.158, .0175), (-.006, -.163, .0135), (.014, -.156, .0125), (.031, -.145, .0115), (.045, -.130, .0105))): d = U(.007, d, cap(Q, (x*.9, y+.045, -.028), (x, y, -.034), r*.95, r))
            else: d = U(.03, d, ell(Q, (.004, -.125, -.024), (.044, .045, .026)))+.0014*np.sin(Q[:, 2]*320)*(Q[:, 2] > .012)
            return d
        F = []
        if not kid:
            sock = mat(n+'_sock', 'e9e4dc', .95, sheen=.4, bump=[(300, .3, .002, (1, 1, .3))]); fR = sculpt(n+'_foot', lambda P: foot(P, 1), (.03, -.18, -1.64), (.20, .13, -1.42), .0038, sm, 1); fL = sculpt(n+'_sock', lambda P: foot(P, 0), (.03, -.18, -1.64), (.20, .13, -1.42), .0045, sock, 1); F = [(fL, 'foL'), (fR, 'foR')]
            s.bare = fR.copy(); s.bare.data = fR.data.copy(); s.bare.name = n+'_bareL'; bpy.context.scene.collection.objects.link(s.bare); s.bare.hide_render = True; s.sock = fL; F.append((s.bare, 'foL'))
            Pm = verts(fR); Pm[:, 0] *= -1; fR.data.vertices.foreach_set('co', Pm.astype('f4').ravel()); fR.data.flip_normals()
        s.hands = []
        for k, sg in (('L', 1), ('R', -1)):
            def hand(P):
                P = P*V(sg, 1, 1); f = [((-.030, -.082), (-.040, -.150), .0118), ((-.010, -.090), (-.012, -.170), .0125), ((.011, -.088), (.014, -.163), .012), ((.031, -.078), (.040, -.138), .0105)]
                d = U(.02, ell(P, (0, .002, -.050), (.042, .019, .050)), cap(P, (0, 0, .045), (0, 0, -.02), .026, .028))
                for (a, b), (c_, e), r_ in f: m = ((a+c_)/2, -.010, (b+e)/2); d = U(.008, d, path(P, [(a, 0, b), m, (c_*1.02, -.030, e+.012)], [r_*1.04, r_, r_*.92], .004))
                return U(.012, d, path(P, [(-.028, -.004, -.026), (-.062, -.018, -.062), (-.070, -.026, -.098)], [.017, .0145, .0125], .006))
            h = sculpt(n+'_hand'+k, hand, (-.1, -.06, -.2), (.1, .05, .06), .0032, sm, 1); s.hands.append(h); F.append((h, 'ha'+k))
        s.garments = [t, l]; s.rig(); s.attach = {}
        for o, b_ in F:
            if b_.startswith('ha'): M = np.eye(4); f = frame_(s.J['wr'+b_[2]], s.J['hd'+b_[2]], FWD); M = f@np.array([[1 if 1 else 0, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); s.attach[o] = (b_, np.linalg.inv(s.rest[b_])@M)
            else: s.attach[o] = (b_, np.linalg.inv(s.rest[b_]))
        if not kid:
            cord = mat(n+'_cord', 'efe6d2', .8, bump=[(500, .3, .002, (1, 1, .3))])
            for x, L in ((-.048, .15), (.052, .175)):
                q = tube(n+'_cord', [(x*.9, -.086, -.372), (x*1.02, -.108, -.42), (x*1.08, -.128, -.372-L*.62), (x*1.0, -.131, -.372-L)], [.0045]*4, cord, 8, 3); s.attach[q] = ('chest_', np.linalg.inv(s.rest['chest_']))
        s.pose(s.J)
    def rig(s):
        a = bpy.data.armatures.new(s.name+'_rig'); s.arm = bpy.data.objects.new(s.name+'_rig', a); bpy.context.scene.collection.objects.link(s.arm)
        with bpy.context.temp_override(object=s.arm, active_object=s.arm, selected_objects=[s.arm]):
            bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
            for n, p, q in BONES: b = a.edit_bones.new(n); b.head = s.J[p]; b.tail = s.J[q]; b.align_roll(Vector(FWD))
            bpy.ops.object.mode_set(mode='OBJECT')
        s.arm.hide_render = True; s.rest = {b.name: np.array(b.matrix_local) for b in a.bones}
        rad = dict(spine=.15, chest_=.13, neck_=.07, ua=.085, fa=.072, ha=.045, tg=.092, sn=.074, fo=.05)
        for g in s.garments:
            P = verts(g); D = []; names = []; isleg = 'legs' in g.name
            for n, p, q in BONES:
                b = n.rstrip('LR') if n[:2] in ('ua', 'fa', 'ha', 'tg', 'sn', 'fo') else n
                if b == 'fo' or (isleg and b not in ('tg', 'sn', 'spine')) or (not isleg and b in ('tg', 'sn')): continue
                a_, b_ = s.J[p], s.J[q]
                if n == 'spine' and isleg: b_ = s.J['hip']+V(0, 0, .12); a_ = s.J['hip']+V(0, 0, .0)
                d = cap(P, a_, b_, 0)/rad[b]
                if n[-1] in 'LR' and b != n: d = d+3*np.clip(-(P[:, 0]*(1 if n[-1] == 'L' else -1)), 0, 1)/.05
                D.append(d); names.append(n)
            D = np.array(D); w = np.exp(-(D-D.min(0))/.16); w[w < .02] = 0; w /= w.sum(0)
            for n, ww in zip(names, w):
                vg = g.vertex_groups.new(name=n); q = np.round(ww, 2)
                for val in np.unique(q[q > 0]): vg.add(np.where(q == val)[0].tolist(), float(val), 'REPLACE')
            m = g.modifiers.new('arm', 'ARMATURE'); m.object = s.arm; m.use_deform_preserve_volume = True
            c = g.modifiers.new('cs', 'CORRECTIVE_SMOOTH'); c.iterations = 6; c.factor = .5
    def pose(s, J, ups=None, headrot=(0, 0, 0), frame=None):
        """J: joint positions (world). ups: optional forward hints per bone. headrot: pitch, roll, yaw relative to neck, degrees."""
        ups = ups or {}; T = {}
        for n, p, q in BONES:
            fo = n[:2] == 'fo'; up = V(*J['kn'+n[2]])-V(*J['an'+n[2]]) if fo else V(*ups.get(n, ups.get(n[:2], ups.get('all', FWD)))); M = frame_(V(*J[p]), V(*J[q]), up); Rr = frame_(s.J[p], s.J[q], V(0, 0, 1) if fo else FWD); D = M@np.linalg.inv(Rr); T[n] = D
            pb = s.arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; B = Matrix(np.linalg.inv(s.rest[n])@D@s.rest[n]); l, r, _ = B.decompose()
            if n in getattr(s, '_q', {}) and s._q[n].dot(r) < 0: r.negate()
            s.__dict__.setdefault('_q', {})[n] = r.copy(); pb.location = l; pb.rotation_quaternion = r
            if frame is not None: pb.keyframe_insert('location', frame=frame); pb.keyframe_insert('rotation_quaternion', frame=frame)
        for o, (b, L) in s.attach.items(): place(o, T[b]@s.rest[b]@L, frame)
        E = np.eye(4); E[:3, :3] = np.array(Euler([math.radians(a) for a in (headrot[0], headrot[1], headrot[2])], 'YXZ').to_matrix()); O = np.eye(4); O[:3, 3] = (0, .03, -.13); I = np.eye(4); I[:3, 3] = (0, -.03, .13)
        s.Hm = T['neck_']@O@E@I; place(s.h.root, s.Hm, frame); s.T = T
def place(o, M, frame=None):
    l, r, sc = Matrix(M).decompose(); o.rotation_mode = 'QUATERNION'; k = o.name
    if 'q' in o and Vector(o['q']).dot(Vector(r)) < 0: r.negate()
    o['q'] = list(r); o.location = l; o.rotation_quaternion = r; o.scale = sc
    if frame is not None: o.keyframe_insert('location', frame=frame); o.keyframe_insert('rotation_quaternion', frame=frame)
SIT = joints(dict(hip=(0, .06, .115), chest=(0, .10, .49), neck=(0, .070, .622), head=(0, .030, .897), sh=(.168, .09, .60), el=(.265, .21, .345), wr=(.262, .10, .10), hd=(.27, .0, .055), th=(.088, .04, .10), kn=(.155, -.255, .125), an=(.215, -.545, .075), ft=(.225, -.60, .215)))
