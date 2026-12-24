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
    b = Body(h, kid=True, cloth='8c7ab0', pants='3c4a66', skin='a06a48'); return h, b
