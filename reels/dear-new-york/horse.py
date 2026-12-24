"""Officer horse: head, neck and cap. Local space: nose points to -y, origin between the ears. Origin empty = h.root"""
from people import *
class Horse:
    def __init__(s):
        s.root = bpy.data.objects.new('horse', None); bpy.context.scene.collection.objects.link(s.root); S2 = lambda P: np.c_[abs(P[:, 0]), P[:, 1:]]
        def f(P):
            X = S2(P); d = U(.09, ell(P, (0, .03, -.02), (.150, .20, .165)), cap(P, (0, -.05, -.03), (0, -.50, -.150), .130, .088), ell(X, (.06, .06, -.13), (.085, .15, .135)))
            d = U(.06, d, ell(P, (0, -.56, -.160), (.105, .105, .092))); d = U(.03, d, ball(X, (.055, -.615, -.140), .048)); d = U(.03, d, ell(P, (0, -.545, -.252), (.070, .085, .038)))
            d = U(.05, d, ell(X, (.112, -.10, .055), (.045, .075, .05))); d = sub(.02, d, ball(X, (.128, -.122, .032), .043)); d = sub(.012, d, ell(X, (.070, -.655, -.135), (.016, .022, .026)))
            d = sub(.006, d, ell(P, (0, -.60, -.216), (.12, .125, .008), (6, 0, 0)))
            ear = ell(X, (.088, .075, .215), (.042, .026, .105), (0, 14, 0)); ear = sub(.012, ear, ell(X, (.094, .045, .225), (.024, .022, .078), (0, 14, 0))); d = U(.03, d, ear)
            return U(.12, d, cap(P, (0, .12, -.08), (0, .62, -.80), .155, .27), cap(P, (0, .62, -.80), (0, .95, -1.3), .27, .36))
        coat = mat('coat', vcol=True, rough=.42, sheen=.35, coat=.08, bump=[(170, .28, .003, (1, .16, 1)), (9, .1, .012, (1, 1, 1))])
        o = sculpt('horse_m', f, (-.42, -.72, -1.75), (.42, 1.35, .36), .0088, coat, 2); P = verts(o); X = S2(P); base = V(*srgb('8a4420')); c = np.repeat(base[None], len(P), 0)
        mz = np.clip((-.47-P[:, 1])/.12, 0, 1)[:, None]; c = c*(1-mz*.82)+V(*srgb('4a3d3a'))*mz*.82
        bl = np.clip(1.5-abs(P[:, 0])/(.030+.018*np.sin(P[:, 1]*9)), 0, 1)*(P[:, 1] < -.02)*np.clip((P[:, 1]+.56)/.05, 0, 1)*(P[:, 2] > -.17-.0*P[:, 1]); bl = np.clip(bl, 0, 1)[:, None]*.9; c = c*(1-bl)+V(*srgb('efe2d0'))*bl
        c *= (1+.05*np.sin(P@V(9, 7, 5)))[:, None]; paint(o, c)
        em = eyemat('heye', '4a2410', '0a0402'); s.eyes = []; s.lids = []; lm = mat('hlid', '6d3418', .5, sheen=.2); lash = mat('hl', '140a06', .5)
        for sx in (-1, 1):
            c = V(sx*.120, -.112, .036); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=ER); e = bpy.context.object; bpy.ops.object.shade_smooth(); e.data.materials.append(em); e.location = c
            u = shell('hu', ER+.002, 0, 105, lm, .008); l = shell('hl_', ER+.002, 0, -85, lm, .006); u.location = l.location = c; s.eyes.append(e); s.lids.append((u, l, sx))
        tooth = mat('hteeth', 'e9dcc0', .3, coat=.4); T = sculpt('hteeth', lambda P: np.min([box(P, (x, -.628+3.2*x*x, -.214), (.0135, .010, .021), .007) for x in (-.058, -.029, 0, .029, .058)], 0), (-.09, -.66, -.25), (.09, -.58, -.17), .003, tooth, 1)
        lea = mat('leather', '2a1a12', .45, coat=.25, bump=[(200, .2, .002, (1, 1, 1))]); br = mat('brass', 'd9a441', .25, metal=1); bits = [T]
        def loop(cy, cz, rx, rz, tilt, r_=.013):
            q = []
            for a in np.linspace(0, 2*math.pi, 26)[:-1]:
                p0 = V(0, cy, cz); d = V(math.sin(a), math.sin(tilt)*math.cos(a), math.cos(a)); hit, loc, nn, _ = o.ray_cast(Vector(p0+d*.6), Vector(-d)); q.append(V(*loc)+d*.004 if hit else p0+d*.12)
            t = tube('strap', [*q, q[0]], [r_]*26, lea, 4, 3); bits.append(t)
        loop(-.40, -.13, 0, 0, .25); loop(-.02, -.02, 0, 0, -.35)
        for sx in (-1, 1):
            q = []
            for y, z in ((-.40, -.14), (-.28, -.10), (-.17, -.075), (-.05, -.05)):
                hit, loc, nn, _ = o.ray_cast(Vector((sx*.6, y, z)), Vector((-sx, 0, 0))); q.append(V(*loc)+V(sx*.004, 0, 0))
            bits.append(tube('strap', q, [.012]*4, lea, 8, 3)); bpy.ops.mesh.primitive_torus_add(major_radius=.024, minor_radius=.006, location=q[0]+V(sx*.012, 0, 0), rotation=(0, math.pi/2, 0)); k = bpy.context.object; bpy.ops.object.shade_smooth(); k.data.materials.append(br); bits.append(k)
        navy = mat('navy', '14234f', .7, sheen=.1, bump=[(300, .25, .002, (1, 1, 1))]); gloss = mat('visor', '08090c', .12, coat=1)
        hc = lambda P: U(.02, ell(P, (0, .015, .245), (.158, .165, .045), (12, 0, 0)), np.maximum(np.hypot(P[:, 0], P[:, 1]-.02)-.112, abs(P[:, 2]-.185)-.045))
        bits.append(sculpt('hcap', hc, (-.2, -.19, .11), (.2, .22, .33), .005, navy, 2)); bits.append(sculpt('hvis', lambda P: np.maximum(ell(P, (0, -.088, .140), (.122, .085, .010), (22, 0, 0)), P[:, 1]+.06), (-.15, -.2, .08), (.15, -.05, .2), .004, gloss, 2))
        star = lambda P: np.maximum(np.hypot(P[:, 0], P[:, 2]-.20)-.030*(1+.22*np.cos(5*np.arctan2(P[:, 0], P[:, 2]-.20))), abs(P[:, 1]+.100)-.010); bits.append(sculpt('hstar', star, (-.05, -.13, .15), (.05, -.07, .25), .002, br, 1))
        r = R0(6); G = []
        for i in range(60): t = i/59; y, z = .10+.55*t, .12-.72*t; sg = -1; p = V(.0+.03*r.randn(), y+.05, z+.02); L = .20+.10*r.rand(); G.append([p, p+V(sg*.09, .05, .05), p+V(sg*(.17+.03*r.rand()), .02+.04*r.randn(), -L*.5), p+V(sg*(.18+.04*r.rand()), .03*r.randn(), -L)])
        for i in range(16): x = r.uniform(-.05, .05); G.append([V(x, .0, .17), V(x*1.3, -.10, .165), V(x*1.8, -.165, .10), V(x*2+.02*r.randn(), -.185-.02*r.rand(), .02-.03*r.rand())])
        s.hm = hairmat('mane', '24140d'); bits.append(strands('mane', clumps(G, 120, .024, 4, .002), .001, s.hm)); s.mesh = o
        for sx in (-1, 1): bits.append(sculpt('hbrow', lambda P: cap(P, (sx*.050, -.178, .078), (sx*.140, -.128, .108), .016, .011), (-.18, -.22, .04), (.18, -.08, .15), .004, mat('hbrow', '2a140a', .8), 2))
        for q in [o]+bits+s.eyes+[x for u, l, _ in s.lids for x in (u, l)]: q.parent = s.root
        s.pose()
    def bite(s, at, yaw=-62, pitch=8, roll=0, frame=None):
        M = Euler((math.radians(pitch), math.radians(roll), math.radians(yaw)), 'XYZ').to_matrix(); s.root.location = Vector(at)-M@Vector((0, -.625, -.215)); s.root.rotation_euler = M.to_euler()
        if frame is not None: s.root.keyframe_insert('location', frame=frame); s.root.keyframe_insert('rotation_euler', frame=frame)
    def pose(s, look=(0, 0), blink=0, frame=None):
        for e, sx in zip(s.eyes, (-1, 1)): e.rotation_euler = (math.radians(-look[1]), 0, math.radians(sx*16+look[0]))
        for u, l, sx in s.lids:
            a = 26; u.rotation_euler = (-math.radians(a+(-36-a)*blink), math.radians(sx*14), math.radians(sx*22)); l.rotation_euler = (math.radians(34), 0, math.radians(sx*22))
        if frame is not None:
            for q in s.eyes+[x for u, l, _ in s.lids for x in (u, l)]: q.keyframe_insert('rotation_euler', frame=frame)
