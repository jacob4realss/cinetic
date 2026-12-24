"""New York, 1920: one block of the Lower East Side, looking uptown."""
from props import *
import sets
def boxes(name, B, m, bev=.02):
    """Many boxes (centre, half size[, rotation about y in degrees]) as one mesh."""
    v = []; f = []
    for q in B:
        c, h = q[0], q[1]; a = math.radians(q[2]) if len(q) > 2 else 0; k = len(v)
        for x, y, z in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            x, y, z = x*h[0], y*h[1], z*h[2]; ax = q[3] if len(q) > 3 else 'y'
            if ax == 'y': x, z = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a)
            else: y, z = y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a)
            v.append((c[0]+x, c[1]+y, c[2]+z))
        f += [tuple(k+i for i in s) for s in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'
    return o
def cobbles():
    m = bpy.data.materials.new('cobble'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 3; L.new(t.outputs['Object'], w.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = .06; L.new(t.outputs['Object'], mx.inputs['A']); L.new(w.outputs['Color'], mx.inputs['B'])
    k = N.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1.0; k.inputs['Brick Width'].default_value = .20; k.inputs['Row Height'].default_value = .115; k.inputs['Mortar Size'].default_value = .014; k.inputs['Mortar Smooth'].default_value = 1; k.inputs['Bias'].default_value = 0
    k.inputs['Color1'].default_value = (*srgb('a89c90'), 1); k.inputs['Color2'].default_value = (*srgb('84797a'), 1); k.inputs['Mortar'].default_value = (*srgb('5c5046'), 1); L.new(mx.outputs['Result'], k.inputs[0]) if False else L.new(next(o for o in mx.outputs if o.type == 'VECTOR'), k.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; L.new(t.outputs['Object'], n.inputs[0]); r = N.new('ShaderNodeMapRange'); L.new(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = .72; r.inputs[4].default_value = 1.15
    hs = N.new('ShaderNodeHueSaturation'); L.new(k.outputs[0], hs.inputs['Color']); L.new(r.outputs[0], hs.inputs['Value']); L.new(hs.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55
    u = N.new('ShaderNodeBump'); u.invert = True; u.inputs['Strength'].default_value = .85; u.inputs['Distance'].default_value = .020; L.new(k.outputs[1], u.inputs['Height']); u2 = N.new('ShaderNodeBump'); u2.inputs['Strength'].default_value = .35; u2.inputs['Distance'].default_value = .006; g = N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 38; L.new(t.outputs['Object'], g.inputs[0]); L.new(g.outputs[0], u2.inputs['Height']); L.new(u.outputs[0], u2.inputs['Normal']); L.new(u2.outputs[0], b.inputs['Normal']); return m
def sign(txt, size, at_, rotz, bg, fg, sub_=None, name='sign'):
    w, h = size; W = 1000; I = Image.new('RGB', (W, int(W*h/w)), bg); D = ImageDraw.Draw(I); H = I.size[1]; D.rounded_rectangle((14, 14, W-14, H-14), 20, outline=fg, width=9); z = 300
    while D.textlength(txt, font=F_(z)) > W*.86 or z > H*(.50 if sub_ else .72): z -= 6
    D.text((W/2, H*(.40 if sub_ else .5)), txt, font=F_(z), fill=fg, anchor='mm')
    if sub_: D.text((W/2, H*.78), sub_, font=F_(int(H*.20)), fill=fg, anchor='mm')
    c = card(name+txt, w, h, picture(name+txt, I, 0, .6), -.031); b = bx((0, 0, 0), (w/2+.03, .03, h/2+.03), mat('signb', '2a211b', .6), .01); b.parent = c; c.location = at_; c.rotation_euler.z = math.radians(rotz); return c
TRAIN = None
def nyc():
    global TRAIN
    s = bpy.context.scene; T = s.world.node_tree; N, L = T.nodes, T.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); rp = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements
    e[0].position = 0; e[0].color = (*srgb('ffdcae'), 1); e[1].position = .85; e[1].color = (*srgb('4a92d6'), 1); q = e.new(.20); q.color = (*srgb('fbe9c8'), 1); q = e.new(.45); q.color = (*srgb('9ccbe8'), 1); L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.25
    r = R0(12); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 20, 0)); g = bpy.context.object; g.scale = (12, 60, 1); bpy.ops.object.transform_apply(scale=True, location=True); g.data.materials.append(cobbles())
    walk = mat('walk', 'b9ad9c', .9, bump=[(30, .3, .006, (1, 1, 1))]); boxes('walks', [((sg*3.25, 19, .05), (.85, 24, .07)) for sg in (-1, 1)], walk, .03); steel = mat('rail', '9a9a9c', .25, metal=1); boxes('rails', [((x, 20, .003), (.028, 30, .008)) for x in (.95, 1.95)], steel, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=.34, depth=.02, location=(-1.25, 1.55, .003), vertices=64); mh = bpy.context.object; mh.data.materials.append(mat('manhole', '3d3a38', .5, metal=.7, bump=[(26, .8, .012, (1, 1, 1))]))
    pal = [('9c4a38', '86402f'), ('b5654a', 'a05640'), ('7c3b33', '6c332d'), ('c08a66', 'ad7a58')]; stone = mat('stone', 'd3c2a4', .8, bump=[(30, .3, .006, (1, 1, 1))]); dk = mat('trimd', '3a5146', .5); wd = mat('trimw', '5a3526', .5); gl = mat('glass', '2f3238', .06, coat=1, emis=('ffc27a', .10)); iron = mat('iron', '1f2422', .5, metal=.5); shade = mat('shade', 'e6d9b8', .8)
    aw = ['b8352b', '2f6b52', 'c98a24', '30508a']; stones, glass, irons, frames_, shades = [], [], [], [], []; names = {-1: ('BAKERY', 'HATS', 'TAILOR', 'OYSTERS', 'COAL'), 1: ('PICKLES', 'BARBER', 'RADIO SOON', 'SHOES', 'TEA')}
    for sg in (-1, 1):
        y = 1.6 if sg < 0 else 2.2
        for i in range(7):
            w = 1.55+.45*r.rand(); fl = int(r.choice([5, 6, 6, 7])); fh = 1.42; H = 3.1+fl*fh; yc = y+w; fx = sg*3.95; m = sets.bricks(f'br{sg}{i}', *pal[(i*3+(sg > 0)) % 4]); m.node_tree.nodes['Brick Texture'].inputs['Scale'].default_value = 5.5
            b = bx((fx+sg*2, yc, H/2), (2, w-.012, H/2), m, .03); stones += [((fx-sg*.10, yc, H+.10), (.34, w+.02, .13)), ((fx-sg*.02, yc, H-.22), (.20, w, .07)), ((fx-sg*.03, yc, 2.95), (.16, w, .09))]; stones += [((fx-sg*.12, yc+k, H-.06), (.18, .05, .11)) for k in np.linspace(-w*.9, w*.9, 7)]
            tm = dk if i % 2 else wd; bx((fx-sg*.03, yc, 1.42), (.06, w*.92, 1.36), tm, .02); glass += [((fx-sg*.09, yc-w*.36, 1.35), (.02, w*.44, .72)), ((fx-sg*.09, yc+w*.58, 1.18), (.02, w*.22, 1.0))]; sets.awning(fx, yc, 2.62, w*.86, sg, aw[(i+2*(sg > 0)) % 4])
            for l in range(fl):
                z = 3.85+l*fh
                for k in (-.62, 0, .62):
                    yy = yc+k*w; stones += [((fx-sg*.04, yy, z+.52), (.07, .30, .06)), ((fx-sg*.05, yy, z-.50), (.09, .30, .045))]; frames_ += [((fx-sg*.015, yy, z), (.04, .235, .47))]; glass += [((fx-sg*.05, yy, z), (.015, .195, .42))]; frames_ += [((fx-sg*.062, yy, z), (.012, .20, .018))]
                    if r.rand() < .5: d_ = .10+.22*r.rand(); shades.append(((fx-sg*.066, yy, z+.42-d_), (.006, .185, d_)))
            if i in (0, 2, 3, 5):      # fire escape
                yy = yc+.31*w; wd_ = .62
                for l in range(fl):
                    z = 3.28+l*fh; irons.append(((fx-sg*.34, yy, z), (.32, wd_, .022))); irons += [((fx-sg*.64, yy, z+h_), (.012, wd_, .012)) for h_ in (.22, .44)]; irons += [((fx-sg*.64, yy+k, z+.22), (.008, .008, .22)) for k in np.linspace(-wd_, wd_, 13)]
                    irons += [((fx-sg*.34, yy+k*wd_, z+.44), (.30, .012, .012)) for k in (-1, 1)]
                    if l < fl-1: a = math.degrees(math.atan2(fh, .8)); irons += [((fx-sg*x, yy, z+fh/2), (.016, .82, .018), a if l % 2 else -a, 'x') for x in (.20, .46)]
            if i in (1, 4): # rooftop water tower
                cx = fx+sg*.9; bpy.ops.mesh.primitive_cylinder_add(radius=.72, depth=1.5, location=(cx, yc, H+1.95), vertices=40); o = bpy.context.object; o.data.materials.append(mat('tank', '7a5a3e', .9, bump=[(16, .8, .02, (1, 1, .02))])); bpy.ops.mesh.primitive_cone_add(radius1=.84, depth=.6, location=(cx, yc, H+3.0), vertices=40); bpy.context.object.data.materials.append(mat('tankr', '4a4038', .8)); irons += [((cx+a*.5, yc+b_*.5, H+.6), (.05, .05, .65)) for a in (-1, 1) for b_ in (-1, 1)]
            if i < 5: sign(names[sg][i], (1.30, .42), (sg*3.42 if False else fx-sg*1.0, yc-w*.80, 3.55), 0, *(((246, 232, 200), (150, 40, 30)) if (i+(sg > 0)) % 2 else ((34, 62, 74), (246, 226, 180)))); irons.append(((fx-sg*.8, yc-w*.80+.01, 3.80), (.80, .012, .012))) if i < 5 else None
            y += 2*w
    boxes('stones', stones, stone, .012); boxes('glass', glass, gl, 0); boxes('irons', irons, iron, 0); boxes('frames', frames_, mat('sash', 'e9dfca', .6), .008); boxes('shades', shades, shade, 0)
    # laundry across the street
    line = mat('rope', 'd8cbb0', .9)
    for (y0, z0, seed) in ((6.2, 7.5, 1), (10.5, 10.2, 2), (4.0, 10.6, 3)):
        q = R0(seed); P = [(x, y0, z0-.45*(1-(x/3.9)**2)) for x in np.linspace(-3.9, 3.9, 9)]; tube('line', P, [.012]*9, line, 6, 2); x = -3.0
        while x < 2.8:
            w, h = .22+.22*q.rand(), .42+.40*q.rand(); z = z0-.45*(1-(x/3.9)**2)-.01; col = ('f0e8da', 'd9e2ea', 'c9584a', 'e8c878', '7f9fb8')[q.randint(5)]; n = 10; vv = []; ff = []
            for a in range(n+1):
                for b_ in range(n+1): u, v_ = a/n, b_/n; vv.append((x+(u-.5)*2*w*(1-.06*math.sin(math.pi*v_)), y0+.05*math.sin(u*9+seed)*v_, z-v_*2*h*.5+.012*math.cos(u*18)*(1-v_)))
            for a in range(n):
                for b_ in range(n): k = a*(n+1)+b_; ff.append((k, k+1, k+n+2, k+n+1))
            mesh('cloth', vv, ff, mat('cl_'+col, col, .9, sheen=.3)); x += 2*w+.14+.25*q.rand()
    # the El
    ye = 17.; E = [((x, ye+b_, 2.4), (.13, .13, 2.4)) for x in (-2.6, 2.6) for b_ in (-1.1, 1.1)]+[((0, ye+b_, 4.95), (9, .10, .26)) for b_ in (-1.25, 1.25)]+[((0, ye, 5.2), (9, 1.35, .06))]+[((0, ye-1.36, 5.55), (9, .02, .02)), ((0, ye-1.36, 5.80), (9, .02, .02))]+[((x, ye-1.36, 5.55), (.02, .02, .28)) for x in np.arange(-8, 8, .5)]
    for sg in (-1, 1): E += [((sg*2.0, ye-1.15, 4.25), (.75, .06, .05), sg*45)]
    boxes('el', E, mat('elg', '40524a', .6, metal=.3), .012); TRAIN = bpy.data.objects.new('train', None); s.collection.objects.link(TRAIN); tg = mat('train', '6a2f2a', .4, coat=.4); W_ = []; tops = []
    for c in range(3): x = c*4.7; W_ += [((x+k, ye-1.02, 6.62), (.24, .02, .34)) for k in np.linspace(-1.9, 1.9, 7)]; o = bx((x, ye, 6.25), (2.25, .95, .85), tg, .10); o.parent = TRAIN; o = bx((x, ye, 7.18), (2.2, .75, .14), mat('traint', 'cfc2a6', .6), .08); o.parent = TRAIN
    o = boxes('tw', W_, mat('trainw', 'ffe0a0', .2, emis=('ffd28a', .8)), .01); o.parent = TRAIN
    # hazy skyline
    far = [mat('sky1', 'b9b3b4', 1), mat('sky2', 'cdc6c2', 1), mat('sky3', 'ddd6cc', 1)]
    for j, (y0, n) in enumerate(((40, 9), (58, 11), (80, 13))):
        B = []; q = R0(20+j)
        for x in np.linspace(-20-j*5, 20+j*5, n): h = (8+8*q.rand())*(1+.35*j); w = 1.6+1.2*q.rand(); B += [((x, y0, h/2), (w, w, h/2)), ((x, y0, h+h*.08), (w*.65, w*.65, h*.10))]
        boxes('sky', B, far[j], .05)
    xx_ = .25; q_ = .60; Z_ = lambda c, h: ((xx_+(c[0])*q_, 46, c[2]*q_), (h[0]*q_, h[1], h[2]*q_)); tm_ = mat('towr', 'cbbfae', 1); boxes('tower', [Z_((0, 0, 8), (3.0, 2, 8)), Z_((0, 0, 18), (1.55, 1.5, 8)), Z_((0, 0, 27), (1.15, 1.1, 2.2))], tm_, .05); boxes('towerw', [((xx_+a_*q_, 44.48, z*q_), (.055, .03, .48)) for a_ in np.linspace(-1.2, 1.2, 6) for z in np.arange(11, 25, 2.4)], mat('towrw', '9a9290', 1), 0)
    cop = mat('cop', '9db3a6', 1)      # stepped copper roof with a lantern, a needle and corner turrets
    for r1, r2, d_, z_ in ((1.05, .42, 1.9, 18.45), (.30, .05, 1.0, 20.55), (.035, .012, 1.0, 21.5)): bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=d_, location=(xx_, 46, z_), vertices=4, rotation=(0, 0, math.pi/4)); bpy.context.object.data.materials.append(cop)
    boxes('lant', [((xx_, 46, 19.7), (.24, .24, .36)), ((xx_, 46, 17.5), (.78, .78, .06)), ((xx_, 46, 15.65), (1.0, .95, .06))]+[((xx_+a_*.80, 45.3, 15.9), (.10, .10, .42)) for a_ in (-1, 1)], tm_, .02)
    # the avenue goes on under the El
    fb = sets.bricks('farb', 'b58a72', 'a87d66'); wn = []; ls = []
    for x, w, h in ((-4.2, 1.9, 4.2), (-.6, 1.6, 3.4), (2.9, 1.8, 4.4)):
        bx((x, 31, h), (w, 1, h), fb, .03); ls.append(((x, 29.96, 2*h), (w+.1, .12, .12)))
        for i in range(4):
            for z in np.arange(1.9, 2*h-.5, 1.35): wn.append(((x+(i-1.5)*w*.46, 29.97, z), (.24, .03, .42)))
    boxes('fwin', wn, mat('fwin', '5a5250', .3), 0); boxes('fcor', ls, stone, .02)
    # lamps, cars, people
    for x, y in ((-2.62, 4.4), (2.62, 7.6), (-2.62, 11.5)): tube('post', [(x, y, 0), (x, y, 1.2), (x, y, 2.75)], [.075, .042, .038], iron, 8, 5); bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=(x, y, 2.93)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('globe', 'fff0d0', .3, emis=('ffdca0', 1.2)))
    blk = mat('car', '14161a', .2, coat=1); tire = mat('tire', '1c1a18', .9)
    for cx, cy in ((1.55, 9.6), (-1.75, 13.6)):
        bx((cx, cy, .82), (.62, 1.2, .26), blk, .12); bx((cx, cy+.45, 1.38), (.62, .72, .40), blk, .14); bx((cx, cy-1.15, .84), (.36, .10, .32), mat('rad', '8d8f92', .3, metal=1), .08); bx((cx, cy-.28, 1.42), (.52, .03, .26), gl, .02)
        for a in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(cx+a*.44, cy-1.2, .98)); bpy.context.object.data.materials.append(mat('lampc', 'f7e6bd', .2, emis=('ffe2a0', 1.5)))
            for b_ in (-.95, .95): bpy.ops.mesh.primitive_torus_add(major_radius=.40, minor_radius=.07, location=(cx+a*.72, cy+b_, .46), rotation=(0, math.pi/2, 0)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(tire)
    for a in ((-1.75, 7.0, '7a2f45', '3a1a26', 1), (-2.45, 5.6, '46526a', '26221f', 0), (2.45, 5.9, '5e4a35', '2b241d', 0), (2.9, 6.9, '3a6284', 'c9b28a', 1), (-3.0, 8.3, '4d5a44', '2b2a26', 0)): person(*a)
    light('SUN', (0, 0, 5), 7.6, 'ffe2bd', .05).rotation_euler = Vector((.20, .56, -.80)).to_track_quat('-Z', 'Y').to_euler(); light('AREA', (1.5, 1.6, 2.3), 120, 'ffd29a', .8, target=(0, 0, .8)); light('AREA', (2.4, -2.2, 1.2), 30, 'c4d8ff', 1.8, target=(0, 0, .7)); light('AREA', (0, 1, 6.5), 620, 'fff0dc', 5, target=(0, 9, .5))
def person(x, y, cc, hat, sk):
    n0 = set(bpy.data.objects); P0 = lambda P: P
    sculpt('crowd', lambda P: U(.06, cap(P, (x, y, 1.18), (x, y, .82), .17, .16), cap(P, (x, y, .85), (x, y, .12), .17 if sk else .13, .34 if sk else .15), cap(P, (x-.22, y, 1.2), (x-.27, y-.10, .80), .065), cap(P, (x+.22, y, 1.2), (x+.27, y-.10, .80), .065)), (x-.5, y-.45, 0), (x+.5, y+.45, 1.45), .03, mat('cl'+cc, cc, .9, sheen=.3), 2)
    sculpt('chead', lambda P: U(.03, ell(P, (x, y, 1.62), (.15, .15, .19)), ball(P, (x, y-.16, 1.58), .035), cap(P, (x, y, 1.45), (x, y, 1.3), .06)), (x-.2, y-.22, 1.28), (x+.2, y+.2, 1.85), .02, mat('cskin', 'd9966f', .5, sss=.1), 2); sculpt('chair', lambda P: np.maximum(ell(P, (x, y+.03, 1.66), (.175, .17, .19)), -(P[:, 1]-y+.05-.9*np.clip(P[:, 2]-1.68, 0, 1))), (x-.2, y-.2, 1.4), (x+.2, y+.22, 1.88), .015, mat('chairm', '3a2418', .7), 2)
    for a in (-.055, .055): bx((x+a, y-.143, 1.635), (.017, .012, .026), mat('dot', '120c0a', .3), .012)
    if not sk: bx((x, y-.155, 1.535), (.058, .022, .017), mat('chairm', '3a2418', .7), .016)
    else: bx((x, y-.145, 1.525), (.028, .010, .008), mat('lipc', '9c3a35', .5), .007)
    sculpt('chat', lambda P: U(.03, ell(P, (x, y, 1.74), (.27, .27, .022)), ell(P, (x, y, 1.80), (.155, .155, .11))), (x-.3, y-.3, 1.68), (x+.3, y+.3, 1.95), .018, mat('hat'+hat, hat, .9), 2)
    e_ = bpy.data.objects.new('crowd_e', None); bpy.context.scene.collection.objects.link(e_); e_.location = (x, y, 0); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-n0-{e_}: o.parent = e_; o.matrix_parent_inverse = e_.matrix_world.inverted()
    sets.CROWD.append(e_)
