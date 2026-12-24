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
