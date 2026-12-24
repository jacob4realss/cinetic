"""Sculpting kit: smooth signed-distance shapes -> meshes, materials, hair. Blender units = metres.
Axes: x = character's left (screen right when facing camera), -y = forward, z = up."""
import bpy, numpy as np, math
from skimage.measure import marching_cubes
from mathutils import Matrix, Vector, Euler
V = lambda *a: np.array(a, float)
R0 = np.random.RandomState

# ---------- distance shapes (P: N x 3) ----------
def ell(P, c, r, rot=None):
    p = P-V(*c)
    if rot is not None: p = p@np.array(Euler([math.radians(a) for a in rot]).to_matrix())
    r = V(*r); k0 = np.linalg.norm(p/r, axis=1); k1 = np.linalg.norm(p/r**2, axis=1); return k0*(k0-1)/(k1+1e-9)
def ball(P, c, r): return np.linalg.norm(P-V(*c), axis=1)-r
def cap(P, a, b, r1, r2=None):
    r2 = r1 if r2 is None else r2; a, b = V(*a), V(*b); d = b-a; h = np.clip((P-a)@d/(d@d), 0, 1)
    return np.linalg.norm(P-a-h[:, None]*d, axis=1)-(r1+(r2-r1)*h)
def box(P, c, b, r=.01, rot=None):
    p = P-V(*c)
    if rot is not None: p = p@np.array(Euler([math.radians(a) for a in rot]).to_matrix())
    q = abs(p)-V(*b)+r; return np.linalg.norm(np.maximum(q, 0), axis=1)+np.minimum(q.max(1), 0)-r
def ring(P, c, R, r, sq=(1, 1, 1), rot=None):
    p = P-V(*c)
    if rot is not None: p = p@np.array(Euler([math.radians(a) for a in rot]).to_matrix())
    p = p/V(*sq); return np.hypot(np.hypot(p[:, 0], p[:, 1])-R, p[:, 2])-r
def U(k, *d):
    o = d[0]
    for e in d[1:]: h = np.clip(.5+.5*(e-o)/k, 0, 1); o = e*(1-h)+o*h-k*h*(1-h)
    return o
def sub(k, a, b): return -U(k, -a, b)
def path(P, pts, rs, k=.01):
    return U(k, *[cap(P, pts[i], pts[i+1], rs[i], rs[i+1]) for i in range(len(pts)-1)])

# ---------- mesh ----------
def sculpt(name, f, lo, hi, step, mat=None, smooth=2):
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi-lo)/step).astype(int)+1
    # reuse a finished shape only when its formula gives the very same values at 6000 fixed probe points
    import hashlib, os, tempfile
    Pq = lo+(hi-lo)*R0(77).rand(6000, 3); ky = hashlib.md5(f'{name}{lo}{hi}{step}'.encode()+np.asarray(f(Pq), 'f4').tobytes()).hexdigest(); cf = os.path.join(os.environ.get('SDF', '/tmp/claude-0/s/666616178676/scratchpad/sdf'), ky+'.npz')
    if os.path.exists(cf):
        z = np.load(cf); return mesh(name, z['v'], z['t'], mat, smooth)
    ax = [lo[i]+np.arange(n[i])*step for i in range(3)]; vol = np.empty(n, 'f4')
    Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij'); yz = np.stack([Y.ravel(), Z.ravel()], 1)
    B = max(1, 400000//len(yz))
    for i in range(0, n[0], B):
        xs = ax[0][i:i+B]; P = np.empty((len(xs)*len(yz), 3)); P[:, 0] = np.repeat(xs, len(yz)); P[:, 1:] = np.tile(yz, (len(xs), 1))
        vol[i:i+B] = f(P).reshape(len(xs), n[1], n[2])
    v, t, _, _ = marching_cubes(vol, 0, spacing=(step,)*3); v = v+lo; t = t[:, ::-1]
    os.makedirs(os.path.dirname(cf), exist_ok=True); tmp = f'{cf[:-4]}_{os.getpid()}.npz'; np.savez(tmp, v=v, t=t); os.replace(tmp, cf); return mesh(name, v, t, mat, smooth)
def mesh(name, v, faces, mat=None, smooth=0):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(faces).tolist() if hasattr(faces, 'tolist') else faces); me.validate(); me.update()
    if me.polygons: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth:
        m = o.modifiers.new('relax', 'SMOOTH'); m.factor = .5; m.iterations = smooth*2; apply(o, m)
    return o
def apply(o, m):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier=m.name)
def verts(o): a = np.empty(len(o.data.vertices)*3, 'f4'); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def paint(o, rgb, name='Col'):
    a = o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[rgb, np.ones(len(rgb))].astype('f4').ravel())
def blob(P, c, r): return np.exp(-(((P-V(*c))/V(*(r if hasattr(r, '__len__') else (r,)*3)))**2).sum(1))
def tube(name, pts, rad, mat, seg=20, res=8, flat=1.0):
    """Smooth tapered tube through points."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = seg
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_smooth = True
    for b, p, r in zip(s.bezier_points, pts, rad): b.co = p; b.radius = r; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); return o

# ---------- materials ----------
def srgb(h): c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in c)
def mat(name, col=None, rough=.6, sss=0, sheen=0, bump=None, vcol=False, metal=0, coat=0, emis=None, spec=.5, weave=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Specular IOR Level'].default_value = spec
    if col: b.inputs['Base Color'].default_value = (*srgb(col), 1)
    if vcol: a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; L.new(a.outputs[0], b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .32, .16); b.inputs['Subsurface Scale'].default_value = .022
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if emis: b.inputs['Emission Color'].default_value = (*srgb(emis[0]), 1); b.inputs['Emission Strength'].default_value = emis[1]
    if bump or weave:
        t = N.new('ShaderNodeTexCoord'); last = None
        for sc, st, dist, squash in (bump or []):
            mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = squash; L.new(t.outputs['Object'], mp.inputs[0])
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], n.inputs['Vector'])
            u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = st; u.inputs['Distance'].default_value = dist; L.new(n.outputs[0], u.inputs['Height'])
            if last: L.new(last.outputs[0], u.inputs['Normal'])
            last = u
        L.new(last.outputs[0], b.inputs['Normal'])
    return m
def hairmat(name, col, rough=.32):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF'])
    h = N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (*srgb(col), 1); h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .4
    h.inputs['Random Roughness'].default_value = .3
    i = N.new('ShaderNodeHairInfo'); L.new(i.outputs['Random'], h.inputs['Random']); L.new(h.outputs[0], N['Material Output'].inputs[0]); return m
def strands(name, S, r0, mat, parent=None):
    """S: n x k x 3 strand points."""
    n, k, _ = S.shape; c = bpy.data.hair_curves.new(name); c.add_curves([k]*n)
    c.attributes['position'].data.foreach_set('vector', S.astype('f4').ravel())
    ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(r0*np.linspace(1, .15, k)**.7, n).astype('f4'))
    c.materials.append(mat); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def clumps(guides, per, spread, seed=1, frizz=.002, k=9, tip=.12):
    """Turn guide curves (list of m x 3 arrays) into tapered tufts of strands."""
    r = R0(seed); out = []
    for g in guides:
        g = np.asarray(g, float); t0 = np.linspace(0, 1, len(g)); t = np.linspace(0, 1, k)
        from scipy.interpolate import make_interp_spline
        c = make_interp_spline(t0, g, k=min(3, len(g)-1))(t); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9
        a = np.cross(d, V(.31, .2, .93)); a /= np.linalg.norm(a, axis=1)[:, None]+1e-9; b = np.cross(d, a)
        th = r.rand(per)*6.283; q = np.sqrt(r.rand(per)); prof = (1-(1-tip)*t**1.6)*(.75+.6*np.sin(np.pi*np.minimum(1, t*1.5)))
        tw = th[:, None]+t*1.1; off = (q[:, None]*prof*spread)
        s = c[None]+off[..., None]*(np.cos(tw)[..., None]*a+np.sin(tw)[..., None]*b); s += frizz*np.cumsum(r.randn(per, k, 3), 1)*t[None, :, None]*.6
        L = 1-.22*r.rand(per)**2; idx = L[:, None]*t[None]*(k-1); i = np.minimum(idx.astype(int), k-2); f = (idx-i)[..., None]
        out.append(np.take_along_axis(s, i[..., None], 1)*(1-f)+np.take_along_axis(s, i[..., None]+1, 1)*f)
    return np.concatenate(out)

# ---------- scene ----------
def reset(w=720, h=1280, spp=24, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.fps = fps; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; return s
def light(kind, loc, power, col='ffffff', size=1, rot=None, target=None):
    l = bpy.data.lights.new(kind, kind); l.energy = power; l.color = srgb(col)
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(kind, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def camera(loc, target, lens=50, fstop=2.8, focus=None):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o
    c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(target)-Vector(loc)).length; return o
def shot(path, **k):
    bpy.context.scene.render.filepath = __import__('os').path.abspath(path); bpy.ops.render.render(write_still=True)
