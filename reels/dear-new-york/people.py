"""Milo and Walter heads. Origin = head centre between the ears."""
from kit import *
EYE = V(.060, -.106, .034); ER = .046
def galaxy_image():
    n = 1024; y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; r = np.hypot(x, y)+1e-4; th = np.arctan2(y, x); rs = R0(3)
    from scipy.ndimage import gaussian_filter as gf
    nz = gf(rs.randn(n, n), 12); nz /= nz.std(); arm = (.5+.5*np.cos(2*th-4.6*np.log(r+.03)+.35*nz))**1.8; fall = np.clip(1-r, 0, 1)**.6
    core = np.exp(-(r/.16)**1.5); mix = np.clip(r*1.5, 0, 1)[..., None]
    im = (V(1, .62, .30)*(1-mix)+V(.62, .16, 1)*mix)*(arm*fall)[..., None]*1.3+V(.05, .55, .85)*((1-arm)*fall*.38)[..., None]+V(1, .93, .75)*core[..., None]*1.5
    st = np.zeros((n, n)); st[rs.randint(0, n, 900), rs.randint(0, n, 900)] = rs.rand(900)*50; im += gf(st, 1.5)[..., None]
    i = bpy.data.images.new('galaxy', n, n, float_buffer=True); i.pixels.foreach_set(np.dstack([im, np.ones((n, n))]).astype('f4').ravel()); i.pack(); return i
def eyemat(name, iris='8a5a1e', rim='2a1606'):
    """Iris drawn in the eye's own space, so gaze is just rotation. Value nodes drive the galaxy."""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
    t = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(t.outputs['Object'], sx.inputs[0])
    def math_(op, a, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    r = math_('DIVIDE', math_('SQRT', math_('ADD', math_('POWER', sx.outputs[0], 2), math_('POWER', sx.outputs[2], 2))), ER)
    r = math_('ADD', r, math_('MULTIPLY', math_('GREATER_THAN', sx.outputs[1], 0), 5))
    rp = N.new('ShaderNodeValToRGB'); L.new(r, rp.inputs[0]); e = rp.color_ramp.elements; W = (.84, .80, .76, 1)
    e[0].position = 0; e[0].color = (.002, .002, .002, 1); e[1].position = 1; e[1].color = (.70, .50, .46, 1)
    for p, c in ((.205, (.002, .002, .002, 1)), (.235, (*srgb(iris), 1)), (.36, (*[min(1, x*1.9) for x in srgb(iris)], 1)), (.455, (*srgb(rim), 1)), (.49, (*srgb(rim), 1)), (.525, W), (.8, W)):
        q = e.new(p); q.color = c
    L.new(rp.outputs[0], b.inputs['Base Color'])
    g = N.new('ShaderNodeValue'); g.name = 'galaxy'; s = N.new('ShaderNodeValue'); s.name = 'spin'
    mp = N.new('ShaderNodeVectorRotate'); mp.rotation_type = 'Y_AXIS'; L.new(t.outputs['Object'], mp.inputs[0]); L.new(s.outputs[0], mp.inputs['Angle'])
    q = N.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0], q.inputs[0]); k = 1/(ER*1.12); cb = N.new('ShaderNodeCombineXYZ')
    L.new(math_('ADD', math_('MULTIPLY', q.outputs[0], k), .5), cb.inputs[0]); L.new(math_('ADD', math_('MULTIPLY', q.outputs[2], k), .5), cb.inputs[1])
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.get('galaxy') or galaxy_image(); im.extension = 'CLIP'; L.new(cb.outputs[0], im.inputs[0])
    disc = math_('MULTIPLY', math_('LESS_THAN', r, math_('MULTIPLY', g.outputs[0], .50)), 1); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(disc, mx.inputs['Factor']); L.new(rp.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = (0, 0, 0, 1); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    L.new(im.outputs[0], b.inputs['Emission Color']); L.new(math_('MULTIPLY', disc, 2.4), b.inputs['Emission Strength']); return m
def shell(name, r, a0, a1, m, th=.0035):
    """Eyelid: a slice of sphere from angle a0 to a1 (0 = straight ahead, 90 = up), with a rolled edge."""
    nu, nv = 40, 16; v = []; q = []
    prof = [(r, a) for a in np.linspace(a1, a0, nv)]+[(r+th*.5+th*.62*math.cos(t), a0-math.degrees(th*.75*math.sin(t)/r)*(1 if a0 < a1 else -1)) for t in np.linspace(math.pi, 0, 7)]+[(r+th, a) for a in np.linspace(a0, a1, nv)]
    for j, (rr, a) in enumerate(prof):
        for i in range(nu+1):
            ph = math.radians(-96+192*i/nu); al = math.radians(a); v.append((rr*math.sin(ph), -rr*math.cos(ph)*math.cos(al), rr*math.cos(ph)*math.sin(al)))
    for j in range(len(prof)-1):
        for i in range(nu): k = j*(nu+1)+i; q.append((k, k+1, k+nu+2, k+nu+1))
    return mesh(name, v, q, m)
MZ, MY, MW = -.098, -.128, .047   # mouth centre and half width
def head_sdf(P, kid=False):
    X = P.copy(); X[:, 0] = abs(X[:, 0]); e = EYE
    if kid:
        d = U(.09, ell(P, (0, .02, .055), (.166, .172, .158)), ell(P, (0, -.022, -.062), (.128, .124, .118)))
        d = U(.05, d, ball(X, (.074, -.082, -.052), .055)); n = [cap(P, (0, -.128, .01), (0, -.150, -.022), .012, .018), ball(P, (0, -.156, -.026), .0245), ball(X, (.017, -.143, -.031), .014)]
    else:
        d = U(.09, ell(P, (0, .02, .07), (.158, .172, .165)), ell(P, (0, -.022, -.090), (.108, .118, .142)))
        d = U(.05, d, ball(X, (.066, -.082, -.045), .048)); d = U(.035, d, ell(P, (0, -.100, -.196), (.045, .035, .032)))
        n = [cap(P, (0, -.122, .045), (0, -.165, -.018), .013, .021), ball(P, (0, -.176, -.026), .0335), ball(X, (.024, -.156, -.034), .0195)]
    d = sub(.03, d, ball(X, (e[0], e[1]-.012, e[2]), .043)); d = U(.02, d, ball(X, (e[0]+.002, e[1]+.006, e[2]), ER-.001))
    d = U(.022, d, U(.012, *n)); d = sub(.007, d, ell(X, (.0135, -.170 if not kid else -.150, -.056 if not kid else -.046), (.0075, .012, .008)))
    er = U(.012, ell(X, (.172, .022, .0), (.016, .036, .056), (0, 14, -34)), ell(X, (.152, .012, -.018), (.03, .02, .03)))
    er = sub(.012, er, ell(X, (.188, .004, .004), (.013, .021, .036), (0, 14, -34))); d = U(.014, d, er)
    d = U(.05, d, cap(P, (0, .035, -.14), (0, .055, -.34), .062 if not kid else .05))
    # lips and mouth cavity, sculpted slightly open
    s = 1.12 if kid else 1; z = P[:, 2]-MZ+.10*0; bow = .16*P[:, 0]**2/.05
    Q = P.copy(); Q[:, 2] = P[:, 2]-bow
    d = U(.013, d, ell(Q, (0, MY-.004, MZ+.011), (MW*.82*s, .016, .0065)), ell(Q, (0, MY-.004, MZ-.013), (MW*.70*s, .017, .0085)))
    return sub(.005, d, ell(Q, (0, MY+.018, MZ), (MW*s, .055, .0072)))
def mouth_keys(o, inner, kid=False):
    """Shape keys as smooth displacement fields: jaw, smile, wide, pucker, close, smirk, frown."""
    for ob in [o]+inner:
        P = verts(ob); isin = ob is not o
        x, y, z = P[:, 0], P[:, 1], P[:, 2]-MZ; zz = z-.16*x**2/.05; front = 1/(1+np.exp((y+.045)/.012)); lat = np.exp(-(x/.085)**4)
        sw = .0011+.05*np.clip(np.abs(x)/MW-.96, 0, 2); low = 1/(1+np.exp(np.clip(zz/sw, -50, 50))) if not isin else np.full(len(P), 1. if ob.name.endswith('low') else 0.)
        fall = np.exp(-(np.maximum(0, -z-.02)/.16)**2); prox = np.exp(-(x/.075)**2-((z)/.045)**2)*front; taper = np.clip(1-(x/(MW*1.2))**2, 0, 1)**.55
        def key(n, d):
            if ob.data.shape_keys is None: ob.shape_key_add(name='Basis')
            k = ob.shape_key_add(name=n); k.data.foreach_set('co', (P+d).astype('f4').ravel()); k.slider_min = -1; k.slider_max = 1.5
        J = np.zeros_like(P); w = low*front*fall*np.exp(-(x/.115)**4); near = np.exp(-(np.maximum(0, -zz)/.03)); J[:, 2] = -.036*w*(near*taper+(1-near)); J[:, 1] = .010*w; key('jaw', J)
        C = np.zeros_like(P); sgn = np.tanh(zz/(.0012+.02*np.clip(np.abs(x)/MW-.96, 0, 2))) if not isin else 0*zz; C[:, 2] = -sgn*np.minimum(.0066, .0066*np.exp(-(np.abs(zz)-.007).clip(0)/.012))*front*np.sqrt(np.clip(1-(x/(MW*1.03))**2, 0, 1)); key('close', C)
        ax = np.clip(np.abs(x)/MW, 0, 1.6); S = np.zeros_like(P); c = prox*ax**1.5; S[:, 0] = np.sign(x)*.011*c; S[:, 2] = .017*c; S[:, 1] = .006*c
        if not isin: ck = blob(P*V(1, 1, 1)*[1, 1, 1], (0, 0, 0), 9)*0+np.exp(-((np.abs(x)-.075)/.03)**2-((P[:, 2]+.045)/.03)**2)*front; S[:, 2] += .008*ck; S[:, 1] -= .006*ck
        key('smile', S); key('frown', S*[-.2, 0, -.75]); M = S*(x > 0)[:, None]*1.25; key('smirk', M)
        W = np.zeros_like(P); W[:, 0] = -x*.42*prox; W[:, 1] = -.011*prox*(1-ax*.5).clip(0); key('oo', W)
        E = np.zeros_like(P); E[:, 0] = x*.22*prox; key('wide', E)
class Head:
    def __init__(s, name, kid=False, skin=('e3a07c', 'd2654a'), hair='2b1710'):
        s.kid = kid; s.name = name; s.root = bpy.data.objects.new(name+'_head', None); bpy.context.scene.collection.objects.link(s.root)
        sk = mat(name+'_skin', vcol=True, rough=.46, sss=.22, coat=.06, bump=[(260, .10, .002, (1, 1, 1)), (38, .06, .003, (1, 1, 1))])
        o = sculpt(name+'_face', lambda P: head_sdf(P, kid), (-.23, -.24, -.36), (.23, .22, .26), .0036, sk, 1); P = verts(o); X = P.copy(); X[:, 0] = abs(X[:, 0])
        a, b = V(*srgb(skin[0])), V(*srgb(skin[1])); red = .75*blob(P, (0, -.18, -.028), .036)+.62*blob(X, (.088, -.085, -.045), .042)+.75*(X[:, 0] > .15)*np.clip((X[:, 0]-.15)/.02, 0, 1)
        lips = np.exp(-((P[:, 2]-.16*P[:, 0]**2/.05-MZ+.001)/.013)**2-(P[:, 0]/(MW*.9))**4)*(P[:, 1] < -.10); red = np.clip(red+.62*lips, 0, .92)[:, None]; c = a*(1-red)+b*red
        if not kid:
            st = (1/(1+np.exp((P[:, 2]+.085+.35*np.clip(.07-abs(P[:, 0]), 0, 1))/.012)))/(1+np.exp((P[:, 1]-.045)/.014))*np.clip((P[:, 2]+.262)/.075, 0, 1); st = np.clip(st+.8*np.exp(-((P[:, 2]-MZ-.027)/.010)**2-(P[:, 0]/.055)**4)*(P[:, 1] < -.1), 0, 1)*(1-lips); st *= (.75+.25*R0(1).rand(len(P)))
            c = c*(1-.62*st[:, None])+V(.10, .062, .055)*.62*st[:, None]
        else:
            r = R0(5)
            for i in range(26 if name == 'walter' else 0): c = c*(1-.35*blob(P, (r.choice([-1, 1])*(.03+.07*r.rand()), -.12-.02*r.rand(), -.035+.03*r.randn()), .0032))[:, None]
        paint(o, c); s.face = o
        dark = mat(name+'_mouth', '3a0d0d', .5); tooth = mat(name+'_teeth', 'f3ead8', .22, coat=.5); tongue = mat(name+'_tongue', 'b4504a', .35, sss=.2)
        cav = sculpt(name+'_cav', lambda P: ell(P, (0, MY+.047, MZ-.012 if not kid else MZ-.004), (.062, .044, .05 if not kid else .034)), (-.08, -.14, -.18), (.08, 0, -.03), .005, dark, 0)
        for p in cav.data.polygons: p.flip()
        import bmesh; bm = bmesh.new(); bm.from_mesh(cav.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.y < MY+.019], context='VERTS'); bm.to_mesh(cav.data); bm.free()
        up = sculpt(name+'_tup', lambda P: np.maximum(np.maximum(ell(P*[1, 1, 1], (0, MY+.052, MZ+.012), (.046, .044, .05)), -ell(P, (0, MY+.056, MZ+.012), (.036, .036, .06))), np.maximum(-(P[:, 2]-MZ+.0085-.10*P[:, 0]**2/.05), P[:, 2]-MZ-.022)), (-.06, -.14, -.12), (.06, -.05, -.06), .0022, tooth, 1)
        lo = sculpt(name+'_low', lambda P: U(.006, ell(P, (0, MY+.040, MZ-.020), (.027, .032, .010)), ell(P, (0, MY+.05, MZ-.028), (.034, .03, .012))), (-.06, -.14, -.15), (.06, -.03, -.09), .003, tongue, 1)
        mouth_keys(o, [up, lo], kid); s.parts = [o, up, lo]
        em = eyemat(name+'_eye', '7a4a17'); s.eyemat = em; s.eyes = []; s.lids = []; lash = mat(name+'_lash', '1b0f0a', .5)
        lm = mat(name+'_lid', skin[0], .46, sss=.22, coat=.06)
        lm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*(a*.80+b*.20), 1)
        for sx in (-1, 1):
            c = V(sx*EYE[0], EYE[1], EYE[2]); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=ER); e = bpy.context.object; bpy.ops.object.shade_smooth(); e.data.materials.append(em); e.location = c; s.eyes.append(e)
            u = shell(name+'_ul', ER+.0010, 0, 100, lm); l = shell(name+'_ll', ER+.0010, 0, -80, lm, .003); la = shell(name+'_la', ER+.0022, -1.2, 5.5, lash, .0032)
            for q in (u, l): q.location = c
            la.parent = u; s.lids.append((u, l, sx))
        hm = hairmat(name+'_hair', hair); s.hm = hm; s.brows = []
        for sx in (-1, 1):
            t = np.linspace(0, 1, 7); g = np.c_[sx*(.020+.078*t), -.004-.0*t+.030*t**2.2, .017*np.sin(np.pi*(t*.72+.10))]; th = .0125 if not kid else .0068; r = R0(8); n = 2600; S = np.empty((n, 5, 3))
            for i in range(n):
                q = r.rand()*.93; p = np.array([np.interp(q, t, g[:, j]) for j in range(3)]); w = th*(1.0-.55*q); lay = r.uniform(-1, 1); p = p+V(0, -.0035*(1-lay*lay)*r.rand()-.001, lay*w)
                d = V(sx*.85, .10+.28*q, -.28*lay+.18*(1-q)); d /= np.linalg.norm(d); S[i] = p+np.linspace(0, .016+.006*r.rand(), 5)[:, None]*d+np.linspace(0, 1, 5)[:, None]**2*V(0, 0, -.0025*np.sign(lay))
            br = strands(name+'_brow', S, .00055, hm); br.location = (0, -.150 if not kid else -.146, .098 if not kid else .088); br.visible_shadow = False; s.brows.append(br)
        for q in [o, cav, up, lo]+s.eyes+[x for u, l, _ in s.lids for x in (u, l)]+s.brows: q.parent = s.root
        s.pose()
    def pose(s, blink=0, up=62, look=(0, 0), brow=(0, 0), tilt=(0, 0), low=-38, galaxy=0, spin=0, frame=None, **m):
        """up: upper-lid angle when open (small = sleepy)."""
        rec = lambda o, p: o.keyframe_insert(p, frame=frame) if frame is not None else None
        for i, e in enumerate(s.eyes): e.rotation_euler = (math.radians(-look[1]), 0, math.radians(look[0])); rec(e, 'rotation_euler')
        bl = blink if hasattr(blink, '__len__') else (blink, blink); ups = up if hasattr(up, '__len__') else (up, up)
        for i, (u, l, sx) in enumerate(s.lids):
            a = ups[i]+look[1]*.5; lo = low+6*bl[i]; u.rotation_euler = (-math.radians(a+(lo+2-a)*bl[i]), 0, 0); l.rotation_euler = (-math.radians(lo), 0, 0)
            u.rotation_euler.y = math.radians(-sx*5*(1-bl[i])); rec(u, 'rotation_euler'); rec(l, 'rotation_euler')
        for i, b in enumerate(s.brows): b.location.z = (.079 if s.kid else .098)+.014*brow[i]; b.location.y = (-.150 if not s.kid else -.146)+.004*max(0, brow[i]); b.rotation_euler = (math.radians(-6*brow[i]), math.radians((1 if i else -1)*tilt[i]), 0); rec(b, 'location'); rec(b, 'rotation_euler')
        for o in s.parts:
            for k in o.data.shape_keys.key_blocks[1:]:
                k.value = m.get(k.name, 0)
                if frame is not None: k.keyframe_insert('value', frame=frame)
        N = s.eyemat.node_tree.nodes
        for n, v in (('galaxy', galaxy), ('spin', spin)):
            N[n].outputs[0].default_value = v
            if frame is not None: N[n].outputs[0].keyframe_insert('default_value', frame=frame)
def scalp(P): return head_sdf(P)
def milo_hair(h):
    r = R0(11); G = []; c0 = V(0, .02, .07); rad = V(.166, .180, .172)
    for i in range(230):
        while True:
            d = r.randn(3); d /= np.linalg.norm(d)
            if d[1] > -.55+.95*max(0, .55-d[2]) and d[2] > -.42 and not (d[2] < .16 and d[1] < .12): break
        p = c0+d*rad; tan = V(d[0]*.9+.55, -.55+.5*d[1], .30-.2*d[2])+.55*r.randn(3); tan -= d*(tan@d); tan /= np.linalg.norm(tan)+1e-6
        L = (.075+.05*r.rand())*(1 if d[2] > .1 else .62); lift = .30+.38*r.rand(); curl = r.uniform(-1, 1)*.6; side = np.cross(d, tan)
        G.append([p-d*.012, p+d*L*lift*.55+tan*L*.30, p+d*L*lift*.95+tan*L*.70+side*L*.18*curl, p+d*L*lift*.80+tan*L*1.08+side*L*.42*curl])
    for q in ((.0, -.02), (.03, .01), (-.028, .015)):
        p = c0+V(q[0], q[1], .168); G.append([p, p+V(.01, 0, .045), p+V(.022+q[0]*.4, -.012, .085), p+V(.062+q[0]*.5, -.02, .098)])
    for i, x in enumerate(np.linspace(-.120, .105, 15)):   # loose fringe swept to his left
        yf = -.112+2.2*x*x; zf = .196-1.1*x*x+.012*r.randn(); w = r.uniform(.6, 1.25); out = .020+.022*r.rand(); drop = (.012+.050*r.rand()**1.6)*(1.25 if i in (3, 4, 10) else .55)
        p = V(x, yf, zf); G.append([p+V(-.02, .05, .012), p+V(.004, -out*.7, .034), p+V(.040*w, -out*1.15, .022-drop*.4), p+V(.066*w, -out*.8, -drop)])
    cap_ = sculpt(h.name+'_scalp', lambda P: np.maximum(ell(P, c0, rad*.988), np.maximum(-(P[:, 2]-(-.05+2.75*np.clip(-(P[:, 1]-.058), 0, .085))), -(P[:, 1]+.135))), (-.19, -.2, -.1), (.19, .22, .26), .006, mat(h.name+'_scalpm', '4a2e20', .7), 2); cap_.parent = h.root
    # close-cropped layer: covers the scalp shell and its edge, so no bare or black band shows at the temples
    Q = verts(cap_); Q = Q[((Q-c0)/rad @ np.ones((3, 1)))[:, 0] > -9]; o_ = (Q-c0)/rad; Q = Q[np.linalg.norm(o_, axis=1) > .976]; z0 = -.05+2.75*np.clip(-(Q[:, 1]-.045), 0, .085); Q = Q[Q[:, 2] > z0-.004]
    n = 26000; p = Q[r.randint(0, len(Q), n)]+.004*r.randn(n, 3); d = (p-c0)/rad**2; d /= np.linalg.norm(d, axis=1)[:, None]; p = c0+(p-c0)/np.linalg.norm((p-c0)/rad, axis=1)[:, None]*.995
    edge = (p[:, 1] < .02)*(p[:, 2] < .15); p[:, 1] -= edge*.016*r.rand(n)**1.7; p = c0+(p-c0)/np.linalg.norm((p-c0)/rad, axis=1)[:, None]*.995
    g = V(0, .35, -1)+.35*r.randn(n, 3); front = np.clip(-(p[:, 1]+.02)/.05, 0, 1)*(p[:, 2] < .17); g[:, 1] -= .75*front; g -= d*(g*d).sum(1)[:, None]; g /= np.linalg.norm(g, axis=1)[:, None]
    ln = (.020+.012*r.rand(n))[:, None, None]; u = np.linspace(0, 1, 5)[None, :, None]; crop = p[:, None]+g[:, None]*ln*u+d[:, None]*(.0030+.0075*np.sin(np.pi*u*.55)*r.rand(n)[:, None, None])
    strands(h.name+'_crop', clear(crop), .00085, h.hm, h.root)
    return strands(h.name+'_locks', clear(clumps(G, 95, .0165, 2, .0016)), .00075, h.hm, h.root)
def clear(S, gap=.0022):
    """Hair never passes through skin: points under the surface (ears included) slide back out."""
    n, k, _ = S.shape; S = S.copy(); T = S[:, 1:].reshape(-1, 3); e = .0015
    for _ in range(6):
        d = head_sdf(T); m = d < gap
        if not m.any(): break
        q = T[m]; g = np.stack([head_sdf(q+V(*(e*np.eye(3)[i])))-head_sdf(q-V(*(e*np.eye(3)[i]))) for i in range(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None]+1e-9; T[m] = q+g*(gap*1.1-d[m])[:, None]
    S[:, 1:] = T.reshape(n, k-1, 3); return S[~ear_zone(S.reshape(-1, 3)).reshape(n, k).any(1)]
def ear_zone(P):
    """The ears and a finger's width around them stay free of hair."""
    X = np.c_[abs(P[:, 0]), P[:, 1:]]; return (((X-V(.184, .014, -.006))/V(.040, .050, .066))**2).sum(1) < 1

def walter_head():
    h = Head('walter', kid=True, skin=('eab08c', 'dd6f55'), hair='4a2716'); r = R0(21); G = []
    for i in range(46):
        a = r.uniform(-2.5, 2.5); x, y = math.sin(a)*.166, -math.cos(a)*.170+.02
        if abs(a) < .9 and i % 2: continue
        p = V(x, y, .125+.012*r.rand()); d = V(math.sin(a), -math.cos(a), 0); L = .012+.022*r.rand() if abs(a) < 1.15 else .085+.045*r.rand()
        G.append([p+V(0, 0, .04)-d*.02, p+d*.018, p+d*(.018+.008*r.rand())+V(.010*r.randn(), 0, -L*.6), p+d*(.020+.014*r.rand())+V(.020*r.randn(), 0, -L)])
    strands('w_hair', clumps(G, 110, .017, 3, .0015), .00075, h.hm, h.root)
    tw = mat('tweed', '6e5236', .95, sheen=.15, bump=[(260, .5, .003, (1, 1, 1)), (30, .15, .006, (1, 1, 1))])
    f = lambda P: U(.02, U(.03, ell(P, (.012, .022, .178), (.212, .215, .072), (10, 6, 0)), ring(P, (0, .015, .128), .168, .020, (1, 1.04, 1.1), (6, 0, 0)))+.003*np.sin(12*np.arctan2(P[:, 0], P[:, 1]))*np.exp(-((P[:, 2]-.15)/.05)**2), ell(P, (0, -.182, .118), (.122, .075, .0125), (14, 0, 0)))
    c = sculpt('w_cap', lambda P: sub(.01, f(P), ell(P, (0, .015, .09), (.160, .166, .085))), (-.25, -.29, .04), (.25, .27, .29), .005, tw, 2); c.parent = h.root; c.location.z = .022; c.rotation_euler.x = math.radians(-5)
    b = sculpt('w_btn', lambda P: ell(P, (.02, .015, .252), (.018, .018, .010)), (-.03, -.03, .23), (.06, .05, .28), .003, tw, 1); b.parent = h.root; b.location.z = .022; b.rotation_euler.x = math.radians(-5); return h
