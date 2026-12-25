from body import *
def follow(o, src, arm):
    from scipy.spatial import cKDTree
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new(o.name+'_m', me); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o)
    _, ix = cKDTree(verts(src)).query(verts(q)); names = [g.name for g in src.vertex_groups]; vg = [q.vertex_groups.new(name=n) for n in names]
    for i, j in enumerate(ix):
        for g in src.data.vertices[int(j)].groups: vg[g.group].add([i], g.weight, 'REPLACE')
    m = q.modifiers.new('arm', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True; return q
class Walter:
    def __init__(s):
        s.h = walter_head(); s.b = b = Body(s.h, kid=True, cloth='e8dcc4', pants='5a4634', skin='e2a27e')
        t = b.garments[0]; br = mat('susp', '5a3d28', .7, bump=[(200, .3, .002, (1, 1, 1))])
        zh = float(verts(t)[:, 2].min())+.022
        for x in (-.092, .092):
            q = [V(x*.80, .10, -.375), V(x*.86, .035, -.318), V(x*.92, -.035, -.342)]
            bk = []      # the back: both straps run down and close in on each other, like the real thing
            for z in np.linspace(zh, -.43, 7):
                hit, loc, n, _ = t.ray_cast(Vector((x*(.30+.50*((z-zh)/(-.43-zh))), 1, z)), Vector((0, -1, 0))); bk.append(V(*loc)+V(0, .004, 0))
            q = bk+q
            for z in np.linspace(-.42, zh, 7):
                hit, loc, n, _ = t.ray_cast(Vector((x*(1-.15*(z+.385)/-.475), -1, z)), Vector((0, 1, 0))); q.append(V(*loc)+V(0, -.004-.012*max(0, (-z-.70)/.17), 0))
            c = tube('susp', q, [.015]*len(q), br, 8, 4); c.scale = (1, 1, 1); follow(c, t, b.arm)
        def wedge(P): a = np.maximum(np.maximum(-P[:, 1]-.085, (abs(P[:, 0])*.92-.40*(.085-P[:, 1]*1)*.95)), abs(P[:, 2])-.024); return a
        crust = mat('crust', 'd8963f', .6, sss=.1, bump=[(60, .5, .006, (1, 1, 1))]); fil = mat('fill', '9c2f16', .15, sss=.2, coat=.8)
        s.pie = bpy.data.objects.new('pie', None); bpy.context.scene.collection.objects.link(s.pie)
        A = lambda P: np.maximum(abs(P[:, 0])*.90-.42*(P[:, 1]+.10), P[:, 1]-.10)
        for n, f, m in (('ct', lambda P: U(.008, np.maximum(A(P), abs(P[:, 2]-.026-.004*np.sin(P[:, 0]*90)*np.sin(P[:, 1]*70))-.007), cap(P, (-.088, .100, .012), (.088, .100, .012), .020)), crust), ('cb', lambda P: np.maximum(A(P), abs(P[:, 2]+.022)-.006), crust), ('cf', lambda P: np.maximum(A(P)+.004+.004*noise3(P, 60, 3), abs(P[:, 2])-.022), fil)):
            o = sculpt(n, f, (-.13, -.13, -.05), (.13, .14, .06), .0032, m, 2); o.parent = s.pie
        for o, bn in sneakers('walter'): b.attach[o] = (bn, np.linalg.inv(b.rest[bn]))      # brown hand-me-down boots
        for k, c in (('shoe', '5a3820'), ('suede', '4a2c18'), ('midsole', '2c1d14'), ('gum', '1f1510'), ('lace', '2a1a12')): bpy.data.materials['walter_'+k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb(c), 1)
        s.root = bpy.data.objects.new('walter_root', None); bpy.context.scene.collection.objects.link(s.root); s.root.rotation_mode = 'XYZ'
        for o in [b.arm, s.h.root, s.pie, *b.garments, *b.attach, *[o for o in bpy.data.objects if o.name.startswith('susp')]]:
            if o.parent is None: o.parent = s.root
        s.pose()
    def stand(s, loc, scale=.74, rz=0, frame=None):
        s.root.location = loc; s.root.scale = (scale,)*3; s.root.rotation_euler = (0, 0, math.radians(rz))
        if frame is not None: [s.root.keyframe_insert(p, frame=frame) for p in ('location', 'rotation_euler')]
    def free(s, J, ups, hrot=(0, 0, 0), pie=None, frame=None):
        """Any pose. pie: None hides it, else its matrix or 'hand'."""
        s.b.pose(J, ups, headrot=hrot, frame=frame)
        for o in s.pie.children: o.hide_render = pie is None; (o.keyframe_insert('hide_render', frame=frame) if frame is not None else None)
        if pie is not None: place(s.pie, np.array(Matrix.LocRotScale(Vector(J['hdL']+V(-.045, -.050, .035)), Euler((math.radians(16), math.radians(-8), math.radians(-35))), None)) if isinstance(pie, str) else pie, frame)
    def pose(s, bob=0, lean=0, lift=0, hrot=(0, 0, 0), frame=None):
        z = bob; J = dict(SIT); d = dict(hip=(0, .06, .115), chest=(lean*.5, .05, .49+z), neck=(lean, .045, .570+z), head=(lean, .015, .84+z), sh=(.158, .04, .60+z), el=(.262, -.02, .37+z), wr=(.165, -.26, .43+lift), hd=(.105, -.315, .455+lift))
        J.update(joints(d)); J['elR'] = V(-.27, .06, .36+z); J['wrR'] = V(-.262, -.03, .12+z); J['hdR'] = V(-.262, -.06, .02+z)
        for k in ('shL', 'shR'): J[k] = J[k]+V(lean*.8, 0, 0)
        s.b.pose(J, {'tg': (0, -.2, 1), 'sn': (0, -.2, 1), 'fo': (0, -1, .1), 'haL': (.3, -.5, .8), 'haR': (0, -1, 0)}, headrot=hrot, frame=frame)
        M = np.array(Matrix.LocRotScale(Vector(J['hdL']+V(-.045, -.050, .035)), Euler((math.radians(16), math.radians(-8), math.radians(-35))), None)); place(s.pie, M, frame)
