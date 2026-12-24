"""Small things people hold, sit on or lose."""
from sets import *
import cv2, tempfile
from PIL import Image, ImageDraw, ImageFont
F_ = lambda z: ImageFont.truetype('font.ttf', z)
def picture(name, I, strength=.9, rough=.25):
    p = os.path.join(tempfile.gettempdir(), f'{name}_{os.getpid()}.png'); I.save(p); im = bpy.data.images.load(p); im.pack(); os.remove(p)
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; B = N.nodes['Principled BSDF']; T = N.nodes.new('ShaderNodeTexImage'); T.image = im; N.links.new(T.outputs[0], B.inputs['Base Color'])
    if strength: N.links.new(T.outputs[0], B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value = strength
    B.inputs['Roughness'].default_value = rough; return m
def card(name, w, h, m, y=0, parent=None):
    """Flat picture facing -Y."""
    me = bpy.data.meshes.new(name); me.from_pydata([(-w/2, y, -h/2), (w/2, y, -h/2), (w/2, y, h/2), (-w/2, y, h/2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def grad(w, h, a, b): q = np.linspace(0, 1, h)[:, None, None]; return Image.fromarray((np.repeat((1-q)*V(*a)+q*V(*b), w, 1)).astype('u1'))
def thumb(D, cx, cy, s, col=(255, 200, 60), dk=(214, 146, 30)):
    """A friendly thumbs-up drawn from round shapes."""
    r = lambda x0, y0, x1, y1, q, c: D.rounded_rectangle((cx+x0*s, cy+y0*s, cx+x1*s, cy+y1*s), q*s, fill=c)
    D.line((cx-.10*s, cy-.05*s, cx+.10*s, cy-.72*s), fill=col, width=int(.34*s)); D.ellipse((cx-.07*s, cy-.89*s, cx+.27*s, cy-.55*s), fill=col); r(-.42, -.16, .42, .70, .20, col)
    for i in range(4): r(.05-.02*(i == 3), -.20+.225*i, .64-.045*i, .01+.225*i, .105, col)
    for i in range(1, 4): D.line((cx+.16*s, cy+(-.195+.225*i)*s, cx+.56*s, cy+(-.195+.225*i)*s), fill=dk, width=max(2, int(.022*s)))
    r(-.78, -.12, -.46, .74, .07, (70, 110, 190))
def chat_screen():
    """The message that ended a career."""
    w, h = 720, 1500; I = grad(w, h, (24, 27, 44), (17, 18, 30)); D = ImageDraw.Draw(I); D.text((60, 62), '11:58', font=F_(40), fill='white', anchor='lm'); D.text((w-60, 62), '4%', font=F_(40), fill=(255, 110, 90), anchor='rm')
    D.ellipse((w/2-62, 130, w/2+62, 254), fill=(88, 116, 214)); D.text((w/2, 194), 'HR', font=F_(56), fill='white', anchor='mm'); D.text((w/2, 296), 'Human Resources', font=F_(40), fill=(214, 218, 235), anchor='mm'); D.line((0, 350, w, 350), fill=(52, 56, 80), width=3)
    D.rounded_rectangle((190, 420, w-40, 590), 52, fill=(64, 122, 246)); D.text((230, 474), 'So am I still', font=F_(52), fill='white', anchor='lm'); D.text((230, 540), 'employed?', font=F_(52), fill='white', anchor='lm')
    D.rounded_rectangle((40, 1360, w-40, 1450), 45, fill=(38, 41, 60)); D.text((90, 1405), 'Message', font=F_(40), fill=(120, 126, 150), anchor='lm'); return I
def handset(name='phone', screen=None, strength=1.0, w=.066, h=.137):
    b = sculpt(name, lambda P: box(P, (0, 0, 0), (w, .0085, h), .008), (-w-.014, -.02, -h-.014), (w+.014, .02, h+.014), .0032, mat(name+'_case', '24262c', .4), 1); o = card(name+'_s', 2*w-.012, 2*h-.012, picture(name+'_scr', screen, strength), -.0100, b); return b, o
def noodles(loc, rot=0, tip=0, fork=True, name='cup', sc=1.):
    """Instant noodle cup, eaten."""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); I = Image.new('RGB', (1024, 360), (236, 226, 206)); D = ImageDraw.Draw(I); D.rectangle((0, 236, 1024, 300), fill=(206, 52, 40)); D.rectangle((0, 312, 1024, 326), fill=(240, 172, 50))
    for x in (256, 768): D.text((x, 118), 'NOODS', font=F_(128), fill=(206, 52, 40), anchor='mm'); D.text((x, 268), 'dinner for one', font=F_(48), fill='white', anchor='mm')
    m = picture(name+'_wrap', I, 0, .5); n = 48; v = []; uv = []; q = []
    for j, (r, z) in enumerate(((.058, 0), (.084, .165))):
        for i in range(n+1): a = 2*math.pi*i/n; v.append((r*math.sin(a), -r*math.cos(a), z)); uv.append((i/n, j))
    q = [(i, i+1, i+n+2, i+n+1) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], q); u = me.uv_layers.new(); [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in me.loops]; me.materials.append(m); me.polygons.foreach_set('use_smooth', [True]*n); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    P = [o]; w = mat('cupw', 'f2ead9', .6); bpy.ops.mesh.primitive_torus_add(major_radius=.085, minor_radius=.006, location=(0, 0, .166)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(w); P.append(bpy.context.object)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.055, radius2=.078, depth=.13, location=(0, 0, .072), end_fill_type='NGON'); c = bpy.context.object; c.data.materials.append(mat('broth', '9c5a22', .2, coat=.5)); P.append(c)
    r = R0(int(abs(loc[0]*97+loc[1]*31)*10) % 1000); nm = mat('noodle', 'f0c878', .45, sss=.2)
    for i in range(7): a0 = r.rand()*6; P.append(tube('nd', [(.055*r.rand()*math.cos(a0+k*.9), .055*r.rand()*math.sin(a0+k*.9), .140+.010*r.rand()) for k in range(7)], [.0052]*7, nm, 6, 3))
    if fork: P.append(tube('fk', [(.03, 0, .10), (.085, .01, .20), (.135, .02, .29)], [.006, .007, .009], mat('fork', 'f7f4ee', .35), 8, 4))
    for x in P: x.parent = e
    e.location = loc; e.rotation_euler = (math.radians(tip), 0, math.radians(rot)); e.scale = (sc,)*3; return e
def dogbed(loc, name='BISCUIT'):
    e = bpy.data.objects.new('dogbed', None); bpy.context.scene.collection.objects.link(e); cl = mat('dbed', '5f7fa8', .95, sheen=.5, bump=[(90, .4, .004, (1, 1, 1)), (8, .3, .02, (1, 1, 1))]); inn = mat('dbedi', 'e6d6b8', 1, sheen=.8, bump=[(70, .7, .008, (1, 1, 1))])
    f = lambda P: np.maximum(U(.05, ring(P, (0, 0, .10), .36, .095, (1, .80, 1.05)))+.010*noise3(P, 9, 2), -(P[:, 2]))-.0; g = lambda P: ell(P, (0, 0, .055), (.33, .26, .055))+.010*noise3(P, 11, 4)+.022*np.exp(-((P[:, 0]-.03)**2+(P[:, 1]+.01)**2)/.022)
    dip = lambda P: np.maximum(f(P), -(ell(P, (0, -.40, .22), (.15, .16, .10)))); o = [sculpt('db', lambda P: sub(.04, f(P), ell(P, (0, -.37, .235), (.17, .18, .085))), (-.52, -.44, -.01), (.52, .44, .24), .012, cl, 2), sculpt('dbi', g, (-.36, -.30, -.01), (.36, .30, .14), .012, inn, 2)]
    I = Image.new('RGB', (900, 260), (244, 236, 218)); D = ImageDraw.Draw(I); D.rounded_rectangle((12, 12, 888, 248), 40, outline=(70, 90, 130), width=10); D.text((450, 128), name, font=F_(150), fill=(70, 90, 130), anchor='mm'); c = card('dbn', .27, .078, picture('dbn', I, 0, .8)); c.location = (0, -.392, .098); c.rotation_euler.x = math.radians(-6); o.append(c)
    # a flattened tennis ball nobody will throw
    o.append(sculpt('ball', lambda P: ball(P, (.02, -.02, .125), .046), (-.05, -.09, .06), (.09, .05, .19), .004, mat('tennis', 'c9dc3c', 1, sheen=.9, bump=[(200, .6, .003, (1, 1, 1))]), 1))
    for x in o: x.parent = e
    e.location = loc; return e
def lead(pts): return tube('lead', pts, [.009]*len(pts), mat('leadm', 'b5402f', .7), 10, 4)

def coat(loc=(0, 0, 0), rz=0):
    """Great-grandfather's overcoat on a wall hook. Origin at the collar, front towards -Y."""
    e = bpy.data.objects.new('coat', None); bpy.context.scene.collection.objects.link(e); w = mat('coatm', '6a5238', .95, sheen=.5, bump=[(330, .35, .003, (1, 1, 1)), (60, .3, .006, (1, 1, .35)), (9, .3, .02, (1, 1, .5))]); dk = mat('coatd', '3d2c1e', .9, sheen=.6, bump=[(300, .3, .003, (1, 1, 1))]); br = mat('coatb', 'b08a4a', .35, metal=.8); O = []
    def body(P, cut=True):
        X = np.c_[abs(P[:, 0]), P[:, 1:]]; z = P[:, 2]; k = np.clip(-(z+.10)/1.15, 0, 1); a = np.arctan2(P[:, 0], -(P[:, 1]-.02))
        q = P.copy(); q[:, 0] /= (.235+.115*k)/.235; q[:, 1] = (q[:, 1]-.02)/(1+.35*k)
        d = cap(q*V(1, 1.75, 1), (0, 0, -.16), (0, 0, -1.16), .185, .235); d = U(.06, d, cap(X, (.05, .02, -.075), (.225, .02, -.155), .070, .072))
        d += .013*np.sin(a*7+1.2*noise3(P, 3, 2))*np.clip((k-.30)*1.6, 0, 1)+.008*noise3(P, 7, 4); d = np.maximum(d, -(z+1.30+.02*np.sin(P[:, 0]*9)))
        gr = np.maximum(abs(P[:, 0]-.022-.012*np.sin(z*5))-.0055, P[:, 1]+.03); d = sub(.010, d, np.maximum(gr, z+.42)); vee = np.maximum(np.maximum(abs(P[:, 0]-.02)-.070*np.clip((z+.44)/.36, 0, 1), P[:, 1]+.02), -(z+.44)); return sub(.012, d, vee) if cut else d
    O.append(sculpt('coat_b', body, (-.44, -.27, -1.36), (.44, .32, .06), .0085, w, 2))
    def arm(P): X = np.c_[abs(P[:, 0]), P[:, 1:]]; d = path(X, [(.235, .02, -.17), (.325, -.005, -.52), (.345, -.055, -.86)], [.080, .072, .076], .05); t = -P[:, 2]; return np.maximum(d+.007*np.sin(t*62+2*noise3(X, 6, 6))*np.exp(-((t-.50)/.13)**2)+.004*noise3(X, 14, 8), t-.885)
    O.append(sculpt('coat_a', arm, (-.46, -.17, -.92), (.46, .14, -.06), .0085, w, 2))
    def lap(P):      # notched lapels either side of an open V
        z = P[:, 2]; t = np.clip((z+.46)/.38, 0, 1); x = abs(P[:, 0]-.02); inn = .066*t; out = inn+.012+.088*np.minimum(t/.80, 1)**.9; notch = np.maximum(abs(z+.128-.28*(x-.10))-.0075, .105-x)
        f = body(P, False); q = np.maximum(np.maximum(inn-x, x-out), np.maximum(-z-.45, z+.050)); d = np.maximum(np.maximum(f-.016, -(f+.004)), np.maximum(q, P[:, 1]+.0)); return sub(.004, d, notch)
    O.append(sculpt('coat_l', lap, (-.23, -.27, -.48), (.25, .05, .03), .0050, dk, 2))
    lin = mat('coatn', '7a2e2a', .5, sheen=.3); O.append(sculpt('coat_n', lambda P: np.maximum(ell(P, (.0, .03, -.24), (.16, .085, .26)), P[:, 1]-.05), (-.18, -.10, -.52), (.18, .07, .04), .008, lin, 2))
    O.append(sculpt('coat_c', lambda P: U(.012, ring(P, (0, .035, -.045), .098, .026, (1.05, .85, 1.9), (16, 0, 0))), (-.17, -.12, -.15), (.17, .18, .06), .0060, dk, 2))
    for sx in (-1, 1):      # pocket flaps
        pf = lambda P, sx=sx: np.maximum(np.maximum(body(P)-.012, -(body(P)+.010)), box(P, (sx*.150, -.18, -.76), (.074, .22, .036), .012, (0, sx*5, 0))); O.append(sculpt('coat_p', pf, (sx*.150-.10, -.30, -.83), (sx*.150+.10, .02, -.69), .0052, w, 2))
    b_ = O[0]
    for z in (-.50, -.66, -.82):
        for x in (-.050, .092):
            hit, l_, n_, _ = b_.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0165, location=(x, l_[1]-.003, z)); c = bpy.context.object; c.scale = (1, .42, 1); bpy.ops.object.shade_smooth(); c.data.materials.append(br); O.append(c)
    for x in O: x.parent = e
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); return e
def rollie(n='roll', L=.105):
    """Something hand-rolled in 1920. Lies along +Y; the lit end is at -Y."""
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); pap = mat('paper', 'dcc79a', .85, sss=.1, bump=[(260, .4, .002, (1, 1, 1)), (60, .5, .003, (1, .2, 1))]); ash = mat('ash', '8b8580', 1, bump=[(300, .8, .003, (1, 1, 1))]); r = R0(3)
    f = lambda P: np.maximum(cap(P*V(1, 1, 1), (0, -L/2, 0), (0, L/2, 0), .0082, .0052)+.0009*np.sin(P[:, 1]*230+P[:, 0]*220)+.0008*noise3(P, 160, 2), abs(P[:, 1])-L/2)
    a = sculpt(n+'_p', f, (-.014, -L/2-.004, -.014), (.014, L/2+.004, .014), .0011, pap, 1); b = sculpt(n+'_a', lambda P: ell(P, (0, -L/2-.002, 0), (.0072, .009, .0072))+.0012*noise3(P, 420, 5), (-.012, -L/2-.016, -.012), (.012, -L/2+.012, .012), .0010, ash, 1)
    g = mat('ember', 'ff5a1e', .8, emis=('ff6a22', 6)); c = sculpt(n+'_e', lambda P: ring(P*V(1, 1, 1), (0, 0, 0), .0066, .0019), (-.011, -.011, -.004), (.011, .011, .004), .0009, g, 1); c.rotation_euler.x = math.pi/2; c.location = (0, -L/2+.004, 0)
    for o in (a, b, c): o.parent = e
    return e, g
class Smoke:
    """Soft puffs that always face the camera. Each puff: born, position, drift, size, strength. Fades live in the object colour."""
    def __init__(s, n, col='cfd8ea', seed=1):
        from scipy.ndimage import gaussian_filter as gf
        s.o = []; r = R0(seed); k = 256; y, x = np.mgrid[-1:1:k*1j, -1:1:k*1j]; s.m = []
        for v in range(4):
            nz = gf(r.randn(k, k), 9); nz /= nz.std(); n2 = gf(r.randn(k, k), 24); n2 /= n2.std(); a = np.clip(1-np.hypot(x*(1+.12*n2), y*(1-.10*n2)), 0, 1)**1.5*np.clip(.62+.30*nz, 0, 1.2); a = gf(a, 2.0); a *= np.clip((1-np.hypot(x, y))*5, 0, 1)
            im = bpy.data.images.new(f'puff{v}', k, k, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([a, a, a, np.ones_like(a)]).astype('f4').ravel()); im.pack()
            m = bpy.data.materials.new(f'smoke{v}'); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeTexImage'); t.image = im; oi = N.new('ShaderNodeObjectInfo'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(t.outputs[0], mu.inputs[0]); L.new(oi.outputs['Alpha'], mu.inputs[1])
            em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1); em.inputs[1].default_value = .42; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); s.m.append(m)
        for i in range(n): c = card(f'pf{i}', 1, 1, s.m[i % 4]); c.visible_shadow = c.visible_diffuse = c.visible_glossy = False; c.rotation_mode = 'QUATERNION'; s.o.append(c)
        s.r = R0(seed+7); s.spin = s.r.uniform(-1, 1, n); s.a0 = s.r.uniform(0, 6.28, n); bpy.context.scene.cycles.transparent_max_bounces = 40
    def set(s, i, p, size, a, cam, f, t=0):
        o = s.o[i]; o.location = p; q = (Vector(cam)-Vector(p)).to_track_quat('-Y', 'Z'); o.rotation_quaternion = q @ Euler((0, s.a0[i]+.5*s.spin[i]*t, 0)).to_quaternion(); o.scale = (max(size, 1e-4),)*3; o.color = (1, 1, 1, float(np.clip(a, 0, 1)))
        for k in ('location', 'rotation_quaternion', 'scale', 'color'): o.keyframe_insert(k, frame=f)
def stars(n, seed=5):
    """Tiny glowing stars in four colours."""
    M = [mat('star'+c, c, .5, emis=(c, e)) for c, e in (('fff1c8', 9), ('9fd4ff', 9), ('d49bff', 10), ('ffb27a', 8))]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); b = bpy.context.object; me = b.data; bpy.data.objects.remove(b); O = []
    for i in range(n): d = me.copy() if i < 4 else O[i-4].data; o = bpy.data.objects.new(f'st{i}', d); bpy.context.scene.collection.objects.link(o); O.append(o); (d.materials.append(M[i]) if i < 4 else None); o.visible_diffuse = False
    return O
