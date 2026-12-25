"""The rest of New York: baker, bartender and, a century later, the neighbour. Same head and body kit as Milo."""
from body import *
C0 = V(0, .02, .07); RD = V(.172, .182, .168)
def shell_hair(h, col, edge, rad=1.0, nm='_cap'):
    """thin scalp under the strands"""
    o = sculpt(h.name+nm, lambda P: np.maximum(ell(P, C0, RD*rad), edge(P)), (-.20, -.2, -.12), (.20, .23, .27), .006, mat(h.name+nm, col, .7), 2); o.parent = h.root; return o
def on(d, k=1.0): d = np.asarray(d, float); return C0+d/np.linalg.norm(d/RD*1.0)*k
def flow(h, name, starts, fn, n, spread, r0=.00075, seed=1, frizz=.0014):
    G = [np.array(fn(s)) for s in starts]; return strands(h.name+name, clumps(G, n, spread, seed, frizz), r0, h.hm, h.root)
def tint(o, f):
    P = verts(o); a = o.data.color_attributes['Col']; c = np.empty(len(P)*4, 'f4'); a.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = f(P, c[:, :3]); a.data.foreach_set('color', c.ravel())
def adult(J, d=.05):
    J = {k: V(*v) for k, v in J.items()}; J['neck'] = J['neck']-V(0, 0, d); J['head'] = J['head']-V(0, 0, d+.004); return J
def region(q, w=.0028): return 1/(1+np.exp(np.clip(q/w, -40, 40)))
def baker():
    h = Head('baker', kid=True, skin=('dc9c78', 'cc5a4a'), hair='6b4a34'); r = R0(31)
    fr = [(x, r.rand()) for x in np.linspace(-1, 1, 17)]
    def f(s):      # hair rolled back off the forehead, under the scarf
        x, k = s; p = on(V(.95*x*.172, -.15+.13*x*x, .085-.055*x*x), 1.0); sw = (.022+.016*k)*float(np.clip(x*4, -1, 1)); return [p-V(sw*.5, -.012, .004), p+V(0, -.020-.012*k, .010+.008*k), p+V(sw, -.022, .034+.012*k), p+V(sw*1.5, .020, .062)]
    flow(h, '_roll', fr, f, 230, .021, seed=4)
    for sx in (-1, 1): 0 and flow(h, f'_curl{sx}', [(k,) for k in range(3)], lambda s, sx=sx: [on(V(sx*.168, -.045+.022*s[0], .030))+V(sx*(.010+.013*math.sin(a*1.1+s[0])), .010*math.cos(a*1.3+s[0]), -.016*a) for a in range(6)], 90, .008, seed=9)
    sc = mat('scarf', 'c8423a', .8, sheen=.4, bump=[(260, .3, .002, (1, 1, 1)), (12, .25, .010, (1, 1, 1))]); edge = lambda P: -(P[:, 2]-.118-.30*P[:, 1]*-1-.05*abs(P[:, 0]))
    sf = lambda P: U(.02, np.maximum(ell(P, C0+V(0, .008, .010), RD*1.11), -(P[:, 2]-.098+.62*(P[:, 1]+.02))), ring(P, (0, .012, .083), .172, .013, (1.03, 1.08, 1.5), (-31.8, 0, 0)))+.0035*noise3(P, 22, 3)
    o = sculpt('scarf', sf, (-.24, -.24, -.14), (.24, .26, .30), .0058, sc, 2); o.parent = h.root
    k = sculpt('knot', lambda P: U(.012, ell(P, (0, -.120, .222), (.024, .022, .020)), ell(P, (.050, -.112, .246), (.044, .015, .024), (0, -32, 0)), ell(P, (-.050, -.112, .246), (.044, .015, .024), (0, 32, 0)))+.002*noise3(P, 60, 2), (-.11, -.16, .18), (.11, -.07, .30), .0038, sc, 1); k.parent = h.root
    b = Body(h, kid=True, cloth='6f8fae', skin='d6946f'); ap = V(*srgb('f1e8d8'))
    def fa(P, c):      # white apron over a blue dress
        q = np.maximum(np.maximum(abs(P[:, 0])-(.105+.35*np.clip(-(P[:, 2]+.60), 0, .3)), P[:, 1]-.01), np.maximum(P[:, 2]+.475, -9*np.ones(len(P)))); st = np.maximum(np.maximum(abs(abs(P[:, 0])-.088)-.016, -(P[:, 2]+.49)), P[:, 1]-.12); m = np.maximum(region(q), region(st))[:, None]
        fl = .05*np.exp(-((P[:, 0]+.05)**2+(P[:, 2]+.62)**2)/.0025)[:, None]; return c*(1-m)+ap*(m)*(1+.03*noise3(P, 30, 4)[:, None])+fl*0
    tint(b.garments[0], fa); return h, b
def bartender():
    h = Head('barman', kid=False, skin=('d99a78', 'c65a48'), hair='3a2a20'); r = R0(41)
    st = [(sx, a, z, r.rand()) for sx in (-1, 1) for a in np.linspace(.15, 1.45, 12) for z in (.02, .055, .090)]
    def f(s): sx, a, z, k = s; p = C0+V(sx*math.cos(a-.35)*.166, math.sin(a-.35)*.180, z-.07); d = V(sx*math.cos(a-.35), math.sin(a-.35), 0); t = V(-sx*math.sin(a), math.cos(a), -.35-.3*k); return [p-d*.008, p+d*.010+t*.020, p+d*.012+t*.045, p+d*.006+t*.068]
    G = clear(clumps([np.array(f(s)) for s in st], 110, .015, 5, .0012)); strands('bar_side', G, .0008, h.hm, h.root)
    ms = []
    for sx in (-1, 1):
        for i in range(9): q = i/8; p = V(sx*(.004+.050*q), -.160+.022*q*q, MZ+.030-.004*q); L = 1-.35*q; ms.append([p+V(0, .012, .006), p+V(sx*.014, -.014, -.002), p+V(sx*.040*L, -.012, -.012+.002*i), p+V(sx*(.070-.02*q), .006, -.002+.010*(1-q)), p+V(sx*(.082-.03*q), .012, .018*(1-q)+.004)])
    strands('bar_tache', clumps(ms, 150, .012, 8, .0009), .0008, h.hm, h.root)
    b = Body(h, kid=True, cloth='efe8da', skin='d6946f'); v = V(*srgb('4a2f3a'))
    def fv(P, c):
        X = abs(P[:, 0]); q = X-.118-.10*np.clip((-.42-P[:, 2])/.12, 0, 1); vee = np.maximum(np.maximum(X-.070*np.clip((P[:, 2]+.62)/.22, 0, 1.2)-.006*(P[:, 2] > -.62), P[:, 1]), -(P[:, 2]+.62)); m = (region(q)*(1-region(vee)*(P[:, 1] < .02)))[:, None]
        return c*(1-m)+v*m
    tint(b.garments[0], fv); bt = mat('bow', '7c1f24', .5, sheen=.4); k = sculpt('bowtie', lambda P: U(.006, ell(P, (0, -.072, -.375), (.013, .013, .013)), ell(P, (.040, -.068, -.375), (.034, .012, .023)), ell(P, (-.040, -.068, -.375), (.034, .012, .023)))+.0015*noise3(P, 70, 2), (-.09, -.10, -.42), (.09, -.04, -.33), .0034, bt, 1); Mb = np.eye(4); Mb[:3, 3] = (0, -.012, .062); b.attach[k] = ('chest_', np.linalg.inv(b.rest['chest_'])@Mb)
    br = mat('brassb', 'c9a04a', .25, metal=1)
    for z in (-.655, -.715, -.775):
        hit, l, _, _ = b.garments[0].ray_cast(Vector((0, -1, z)), Vector((0, 1, 0))); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0085); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(br); M = np.eye(4); M[:3, 3] = V(*l); b.attach[o] = ('spine', np.linalg.inv(b.rest['spine'])@M)
    return h, b
def neighbor():
    h = Head('neigh', kid=True, skin=('a86f4c', 'a04a3a'), hair='1c100c'); r = R0(51); S = []
    while len(S) < 190:
        d = r.randn(3); d /= np.linalg.norm(d)
        if d[2] > -.30 and (d[1] > -.42 or d[2] > .40) and not (d[2] < .05 and d[1] < .15): S.append((d, r.rand(), r.rand()))
    top = C0+V(.02, .055, .195)
    def f(s):      # everything swept up into a bun that has given up
        d, k, k2 = s; p = C0+d*RD*.99; m1 = C0+(d*.72+V(.02, .18, .62)*.55)/np.linalg.norm(d*.72+V(.02, .18, .62)*.55)*RD*(1.075+.03*k); m0 = C0+(d*.9+V(.02, .18, .62)*.22)/np.linalg.norm(d*.9+V(.02, .18, .62)*.22)*RD*(1.06+.03*k2); return [p, m0, m1, top+.03*V(k-.5, k2-.5, 0)]
    G = clear(clumps([np.array(f(s)) for s in S], 120, .020, 6, .0013)); strands('ne_up', G, .0008, h.hm, h.root)
    bn = []
    for i in range(34):
        a = r.rand()*6.28; t = r.uniform(-.9, .9); c = top+V(0, .010, .018); u = V(math.cos(a), math.sin(a), 0); q = [c+.060*(1+.12*r.rand())*V(math.cos(a+w)*math.cos(t+.5*w*.6), math.sin(a+w)*math.cos(t+.5*w*.6), .85*math.sin(t+.5*w*.6)) for w in np.linspace(0, 2.6, 6)]; bn.append(np.array(q))
    for i in range(9): a = r.rand()*6.28; c = top+V(0, .010, .02); d = V(math.cos(a), math.sin(a), .5+.6*r.rand()); bn.append(np.array([c+d*.045, c+d*.075, c+d*.095+V(0, 0, -.012), c+d*.105+V(0, 0, -.035)]))
    strands('ne_bun', clumps(bn, 130, .015, 7, .0014), .0008, h.hm, h.root)
    lo = [np.array([on(V(sx*.165, -.075+.03*i, .055)), on(V(sx*.172, -.085+.03*i, .02))+V(sx*.012, -.012, 0), on(V(sx*.17, -.07+.03*i, .0))+V(sx*.018, -.016, -.06), on(V(sx*.17, -.07+.03*i, .0))+V(sx*.006, -.022, -.115-.02*i)]) for sx in (-1, 1) for i in range(2)]; strands('ne_loose', clear(clumps(lo, 60, .008, 3, .0012)), .0007, h.hm, h.root)
    shell_hair(h, '1c100c', lambda P: -(P[:, 2]-.112+.50*(P[:, 1]+.02)), .970)
    b = Body(h, kid=True, cloth='8c7ab0', pants='3c4a66', skin='a06a48')
    for o, bn in sneakers('neigh'): b.attach[o] = (bn, np.linalg.inv(b.rest[bn]))
    for k, c in (('shoe', 'c9b8d8'), ('suede', 'b4a0c8')): bpy.data.materials['neigh_'+k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb(c), 1)
    b.pose(b.J); return h, b
def worn(b, short=False):
    """Great-grandfather's coat, worn over the hoodie: two sizes too big, open at the front."""
    from walter import follow
    from body import J0
    X2 = lambda P: np.c_[abs(P[:, 0]), P[:, 1:]]; sh, el, wr = [V(*J0[k]) for k in ('sh', 'el', 'wr')]; u = (wr-el)/np.linalg.norm(wr-el); zb = -.99 if short else -1.36; LS = np.linalg.norm(wr-el)+.022
    def shape(P, g):
        X = X2(P); z = P[:, 2]; k = np.clip(-(z+.72)/.6, 0, 1); q = P.copy(); q[:, 0] /= 1+.22*k; q[:, 1] = (q[:, 1]-.03)/(1+.25*k)+.03
        d = U(.09, ell(q, (0, .035, -.52), (.200+g, .148+g, .215+g)), cap(q*V(1, 1.22, 1), (0, .034, -.66), (0, .034, -1.5), .190+g, .205+g)); d = U(.06, d, path(X, [(.06, .045, -.400), sh+V(.012, 0, .004), el, wr+u*.018], [.088+g, .104+g, .096+g, .086+g], .03)); return d
    def f(P):
        X = X2(P); z = P[:, 2]; a = np.arctan2(P[:, 0], -(P[:, 1]-.02)); t_ = (X-el)@u
        d = shape(P, 0)+.010*np.sin(a*7+1.2*noise3(P, 3, 2))*np.clip(-(z+.80)*3, 0, 1)*(X[:, 0] < .30)+.007*np.exp(-((t_-.02)/.09)**2)*np.sin(t_*95+2*noise3(X, 8, 3))*(X[:, 0] > .2)+.004*noise3(P, 12, 4)
        d = np.maximum(d, -shape(P, -.024)); d = np.maximum(d, -(z-zb)); op = np.maximum(abs(P[:, 0])-(.040+.085*np.clip((z+.80)/.36, 0, 1)), P[:, 1]-.0); d = sub(.010, d, op); d = sub(.012, d, cap(P, (0, .030, -.40), (0, .02, -.10), .118, .135)); d = np.maximum(d, np.where(X[:, 0] > (el[0]+wr[0])/2-.04, t_-LS, -1))
        x = abs(P[:, 0]); s_ = np.clip((z+.80)/.36, 0, 1); inn = .040+.085*s_; q = np.maximum(np.maximum(x-inn-.012-.060*np.minimum(s_/.8, 1)**.9, inn-x-.004), np.maximum(-z-.80, np.maximum(z+.40, P[:, 1]+.02))); d = U(.003, d, np.maximum(d-.0075, q))
        return U(.012, d, np.maximum(ring(P, (0, .050, -.375), .140, .020, (1, .94, 1.9), (22, 0, 0)), -(P[:, 1]-.015)))
    m = mat('worn', vcol=True, rough=.95, sheen=.5, bump=[(330, .35, .003, (1, 1, 1)), (60, .3, .006, (1, 1, .35)), (9, .3, .02, (1, 1, .5))])
    o = sculpt('worn'+('s' if short else ''), f, (-.70, -.28, zb-.03), (.70, .36, -.27), .0085, m, 1); P = verts(o); x = abs(P[:, 0]); z = P[:, 2]; s_ = np.clip((z+.80)/.36, 0, 1); inn = .040+.085*s_
    lp = region(np.max([x-inn-.013-.060*np.minimum(s_/.8, 1)**.9, -z-.80, P[:, 1]+.02, x-.24], 0)); co = region(np.hypot(np.hypot(P[:, 0], (P[:, 1]-.05)/.94)-.140, (z+.375+.40*(P[:, 1]-.05))/1.9)-.030); k = np.maximum(lp, co)[:, None]
    lin = region(shape(P, -.024)-.006)[:, None]*(1-co[:, None]); c = V(*srgb('6a5238'))*(1+.06*noise3(P, 15, 6))[:, None]; c = c*(1-k)+V(*srgb('3d2c1e'))*k; c = c*(1-lin)+V(*srgb('7a2e2a'))*lin; paint(o, c)
    w = follow(o, b.garments[0], b.arm); n = [g.name for g in b.garments[0].vertex_groups]; cs = w.modifiers.new('cs', 'CORRECTIVE_SMOOTH'); cs.iterations = 20; cs.factor = .5
    br = mat('coatb', 'b08a4a', .35, metal=.8)
    for x0 in (.095,):
        for z0 in (-.70, -.80, -.90):
            hit, l_, n_, _ = o_ray(w, x0+.02, z0)
            if hit: bpy.ops.mesh.primitive_uv_sphere_add(radius=.0165, location=(x0+.02, l_[1]-.003, z0)); q = bpy.context.object; q.scale = (1, .42, 1); bpy.ops.object.shade_smooth(); q.data.materials.append(br); b.attach[q] = ('spine', np.linalg.inv(b.rest['spine'])@np.array(q.matrix_basis))
    return w
def o_ray(o, x, z): return o.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))

def crown(W):
    """Walter without his cap: the same hair as Milo's. Returns (cap on, cap off) object lists; the cap itself is W.cap."""
    from people import milo_hair
    a = [o for o in bpy.data.objects if o.name.startswith('w_hair')]; n0 = set(bpy.data.objects); milo_hair(W.h); new = [o for o in bpy.data.objects if o not in n0]
    c = next(o for o in bpy.data.objects if o.name.startswith('w_cap')); k = next(o for o in bpy.data.objects if o.name.startswith('w_btn')); k.parent = c; k.location = (0, 0, 0); k.rotation_euler = (0, 0, 0); k.matrix_parent_inverse = Matrix(); W.cap = c
    def show(on, f):
        for L, h in ((a, not on), (new, on)):
            for o in L: o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
    W.show = show; return W
def cap_at(W, p=(0, 0, 0), r=(0, 0, 0), f=None):
    W.cap.location = V(0, 0, .022)+V(*p); W.cap.rotation_euler = (math.radians(-5+r[0]), math.radians(r[1]), math.radians(r[2])); [W.cap.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]
def truck():
    """A 1920 delivery truck, nose towards -Y. Returns the empty that drives it."""
    from sets import bx
    e = bpy.data.objects.new('truck', None); bpy.context.scene.collection.objects.link(e); n0 = set(bpy.data.objects); red = mat('trk', '7d2320', .3, coat=.7); blk = mat('trkb', '15161a', .3, coat=.6); ms = mat('trkm', 'b9a06a', .25, metal=1); gl = mat('trkg', '20242c', .05, coat=1); hl = mat('trkh', 'fff1cc', .2, emis=('ffe9b0', 26)); wd = mat('trkw', '6d4a2c', .6)
    bx((0, .35, .98), (.44, .62, .34), red, .12); bx((0, -.29, .98), (.36, .05, .38), ms, .06); [bx((x, -.345, .98), (.012, .012, .32), blk, .004) for x in np.linspace(-.28, .28, 9)]; bx((0, 1.35, 1.45), (.74, .50, .74), red, .14); bx((0, .84, 1.68), (.60, .02, .32), gl, .03); bx((0, 3.0, 1.75), (.92, 1.25, .98), wd, .06); bx((0, 1.2, 2.24), (.80, .68, .05), blk, .04); bx((0, -.42, .52), (.86, .06, .09), ms, .04)
    for sx in (-1, 1):
        o = sculpt('trf', lambda P: np.maximum(cap(P*V(1, 1, 1), (sx*.66-.16, .10, .55), (sx*.66+.16, .10, .55), .52)*1.0, -np.min([P[:, 2]-.62, cap(P, (sx*.66-.3, .10, .50), (sx*.66+.3, .10, .50), .44)*-1+9], 0)), (sx*.66-.6, -.6, .5), (sx*.66+.6, .8, 1.2), .03, blk, 2)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.165, location=(sx*.52, -.30, 1.10)); bpy.ops.object.shade_smooth(); bpy.context.object.scale = (1, .6, 1); bpy.context.object.data.materials.append(hl)
        for y in (.10, 2.9): bpy.ops.mesh.primitive_torus_add(major_radius=.40, minor_radius=.10, location=(sx*.72, y, .50), rotation=(0, math.pi/2, 0)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('tire', '1c1a18', .9)); bx((sx*.72, y, .50), (.05, .26, .26), wd, .05)
        L = light('SPOT', (sx*.52, -.45, 1.10), 900, 'ffe6b0', .12, target=(sx*.52, -6, .5)); L.data.spot_size = math.radians(70); L.data.spot_blend = .8
    for o in set(bpy.data.objects)-n0:
        if o.parent is None: o.parent = e
    return e
def dusk():
    """New York after the sun: violet sky, warm windows, lit lamps."""
    T = bpy.context.scene.world.node_tree; e = next(n for n in T.nodes if n.type == 'VALTORGB').color_ramp.elements
    for x, c in zip(e, ('ff9a5c', 'e98a7a', '8d6aa6', '2c3a78')): x.color = (*srgb(c), 1)
    T.nodes['Background'].inputs[1].default_value = .42
    for n, v in (('glass', 1.7), ('globe', 9), ('lampc', 5), ('trainw', 3.5), ('fwin', 0)):
        m = bpy.data.materials.get(n)
        if m and v: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v
    for o in list(bpy.data.objects):
        if o.type != 'LIGHT': continue
        if o.data.type == 'SUN': o.data.energy = 1.1; o.data.color = srgb('ff9c66')
        else: bpy.data.objects.remove(o)
    light('AREA', (0, 3, 7), 260, '8f8be0', 6, target=(0, 9, .5))
def dissolve(o):
    """Turns a body part to starlight from the fingertips up. Returns set(q 0..1, frame)."""
    m = o.data.materials[0].copy(); o.data.materials[0] = m; T = m.node_tree; N, L = T.nodes, T.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 55; L.new(tc.outputs['Object'], nz.inputs[0])
    def M(op, a, b): n = N.new('ShaderNodeMath'); n.operation = op; [L.new(x, n.inputs[i]) if hasattr(x, 'links') else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return n.outputs[0]
    v = N.new('ShaderNodeValue'); fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 420; L.new(tc.outputs['Object'], fine.inputs[0])
    h = M('ADD', sp.outputs[2], M('ADD', M('MULTIPLY', M('SUBTRACT', nz.outputs[0], .5), .030), M('MULTIPLY', M('SUBTRACT', fine.outputs[0], .5), .022))); d = M('SUBTRACT', h, v.outputs[0]); keep = M('GREATER_THAN', d, 0.)
    # skin -> violet -> blue-white over the last few centimetres; the inside is a small galaxy, never hollow skin
    k = M('DIVIDE', d, .052); rp = N.new('ShaderNodeValToRGB'); L.new(k, rp.inputs[0]); E = rp.color_ramp.elements; E[0].position = 0; E[0].color = (*srgb('e6ecff'), 1); E[1].position = 1; E[1].color = (*srgb('ff9a5c'), 1)
    for a, c in ((.22, '9fb4ff'), (.50, 'a869ff')): q = E.new(a); q.color = (*srgb(c), 1)
    em = N.new('ShaderNodeEmission'); L.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.1
    g = N.new('ShaderNodeMapRange'); L.new(d, g.inputs[0]); g.inputs[1].default_value = .004; g.inputs[2].default_value = .052; g.inputs[3].default_value = 1; g.inputs[4].default_value = 0; g.interpolation_type = 'SMOOTHSTEP'
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 60; L.new(tc.outputs['Object'], n2.inputs[0]); r2 = N.new('ShaderNodeValToRGB'); L.new(n2.outputs[0], r2.inputs[0]); E = r2.color_ramp.elements; E[0].position = .35; E[0].color = (*srgb('3a2a9a'), 1); E[1].position = .72; E[1].color = (*srgb('d9c4ff'), 1); q = E.new(.55); q.color = (*srgb('7f6bff'), 1)
    ei = N.new('ShaderNodeEmission'); L.new(r2.outputs[0], ei.inputs[0]); ei.inputs[1].default_value = 1.5; ge = N.new('ShaderNodeNewGeometry')
    tr = N.new('ShaderNodeBsdfTransparent'); m1, m2, m3 = [N.new('ShaderNodeMixShader') for _ in range(3)]
    for m_, f_, a, b in ((m1, g.outputs[0], src, em.outputs[0]), (m3, ge.outputs['Backfacing'], ei.outputs[0], m1.outputs[0]), (m2, keep, tr.outputs[0], m3.outputs[0])): L.new(f_, m_.inputs[0]); L.new(a, m_.inputs[1]); L.new(b, m_.inputs[2])
    L.new(m2.outputs[0], out.inputs[0])
    def set_(q, f): v.outputs[0].default_value = -.215+.17*q; v.outputs[0].keyframe_insert('default_value', frame=f)
    return set_
