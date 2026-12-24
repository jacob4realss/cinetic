from body import *
def bricks(name, c1, c2):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .85; t = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(t.outputs['Object'], sp.inputs[0])
    a = N.new('ShaderNodeMath'); L.new(sp.outputs[0], a.inputs[0]); L.new(sp.outputs[1], a.inputs[1]); c = N.new('ShaderNodeCombineXYZ'); L.new(a.outputs[0], c.inputs[0]); L.new(sp.outputs[2], c.inputs[1])
    k = N.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 4.2; k.inputs['Mortar Size'].default_value = .012; k.inputs['Mortar Smooth'].default_value = .4; k.inputs['Color1'].default_value = (*srgb(c1), 1); k.inputs['Color2'].default_value = (*srgb(c2), 1); k.inputs['Mortar'].default_value = (*srgb('b09a84'), 1); L.new(c.outputs[0], k.inputs[0]); L.new(k.outputs[0], b.inputs['Base Color'])
    u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .02; u.invert = True; L.new(k.outputs[1], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
def bx(c, h, m, bev=.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=2, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.object; o.scale = h; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(h)*.9); b.segments = 4; bpy.ops.object.shade_smooth(); return o
def awning(x, y, z, w, sg, col):
    """striped cloth with a scalloped edge, sg = side the shop is on"""
    a, b = mat('aw'+col, col, .8, sheen=.3), mat('awc', 'f0e4cf', .8, sheen=.3); n = 9; v = []; f = []; idx = []; ny = n*8; nr = 14
    for i in range(ny+1):
        t = i/ny; yy = y-w+2*w*t; sc = .10*abs(math.sin(math.pi*t*n))
        for j in range(nr+1):
            q = j/nr
            if q < .75: r_ = q/.75; v.append((x-sg*.95*r_, yy, z-.62*r_-.10*math.sin(math.pi*r_)))
            else: v.append((x-sg*.96, yy, z-.62-(q-.75)/.25*(.10+sc)))
    for i in range(ny):
        for j in range(nr): k = i*(nr+1)+j; f.append((k, k+1, k+nr+2, k+nr+1)); idx.append((i//8) % 2)
    o = mesh('awning', v, f, a); o.data.materials.append(b); o.data.polygons.foreach_set('material_index', idx); o.modifiers.new('s', 'SOLIDIFY').thickness = .02
CROWD = []
def street():
    s = bpy.context.scene; T = s.world.node_tree; N, L = T.nodes, T.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); rp = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements
    e[0].position = 0; e[0].color = (*srgb('ffe6c0'), 1); e[1].position = .75; e[1].color = (*srgb('3f8fdc'), 1); q = e.new(.22); q.color = (*srgb('f3ead2'), 1); q = e.new(.42); q.color = (*srgb('86c3ea'), 1); L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.25
    light('AREA', (0, 2.6, 5.5), 420, 'fff0dc', 5, target=(0, 9, .5)); dirt = mat('dirt', vcol=True, rough=.95, bump=[(60, .5, .012, (1, 1, 1)), (260, .4, .004, (1, 1, 1)), (7, .5, .05, (1, .25, 1))]); n = 170
    gx, gy = np.meshgrid(np.r_[-np.geomspace(16, .04, n//2), np.geomspace(.04, 16, n//2)], np.r_[-np.geomspace(5, .04, 60), np.geomspace(.04, 45, 150)], indexing='ij'); P = np.c_[gx.ravel(), gy.ravel(), 0*gx.ravel()]
    hgt = .010*noise3(P*V(1, .5, 1), 5, 1)+.006*noise3(P, 14, 2)-.03*np.exp(-((abs(P[:, 0]-.2)-1.0)/.16)**2); hgt -= hgt[np.argmin((P**2).sum(1))]; hgt *= np.clip(np.hypot(P[:, 0], P[:, 1]+.2)/1.2, .15, 1); P[:, 2] = hgt
    a, b = gx.shape; I = np.arange(a*b).reshape(a, b); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); g = mesh('ground', P, F, dirt); c = V(*srgb('c9a57c')); k = (.92-.20*np.exp(-((abs(P[:, 0]-.2)-1.0)/.17)**2)+.10*noise3(P, 3, 5)+5*np.clip(hgt, -.03, .02))[:, None]; paint(g, np.clip(c*k, 0, 1))
    st = mat('stone', 'c7b49a', .85, bump=[(40, .3, .01, (1, 1, 1))]); wood = mat('wood', '5a3a26', .7, bump=[(30, .4, .01, (1, 1, .1))]); glass = mat('glass', '39302a', .08, coat=1, emis=('ffb866', .12)); cream = mat('trim', 'e9dcc2', .6); green = mat('trimg', '35523f', .5); r = R0(9); peb = mat('peb', '9c7f61', .9)
    for i in range(130):
        x, y = r.uniform(-3, 3), r.uniform(-2.2, 7)
        if abs(x) < .7 and -1.2 < y < .8: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r.uniform(.008, .026), location=(x, y, .002)); o = bpy.context.object; o.scale = (1, r.uniform(.7, 1), .6); bpy.ops.object.shade_smooth(); o.data.materials.append(peb)
    pal = [('a4523a', '8c4331'), ('c08a5c', 'ae7a50'), ('8a4236', '7b3a30'), ('b86a4a', 'a35a3e')]; aw = ['b8352b', '2f6b52', 'c98a24', '30508a']
    for sg in (-1, 1):
        bx((sg*2.95, 15, .06), (.65, 13.5, .10), st, .04); y = 2.0 if sg < 0 else 2.6
        for i in range(7):
            w = 1.9+.5*r.rand(); H = 2.5+.9*r.rand(); x = sg*(3.3+1.5); yc = y+w; m = bricks(f'br{sg}{i}', *pal[(i+(sg > 0)) % 4]); bx((x, yc, H), (1.5, w-.02, H), m, .04); bx((x, yc, 2*H+.05), (1.66, w+.03, .13), cream if i % 2 else st, .06); fx = sg*3.3
            tm = green if i % 2 else wood; bx((fx-sg*.02, yc, 1.05), (.06, w*.86, 1.0), tm, .03); bx((fx-sg*.07, yc-w*.32, 1.15), (.04, w*.42, .68), glass, .02); bx((fx-sg*.07, yc+w*.56, 1.0), (.04, w*.20, .85), glass, .02); awning(fx, yc, 2.75, w*.9, sg, aw[(i+2*(sg > 0)) % 4])
            for k in (-.5, .5): bx((fx-sg*.02, yc+k*w, 2*H-1.0), (.05, .40, .62), cream, .03); bx((fx-sg*.05, yc+k*w, 2*H-1.0), (.05, .32, .54), glass, .02); bx((fx-sg*.05, yc+k*w, 2*H-1.68), (.10, .46, .06), st, .03)
            y += 2*w
    iron = mat('iron', '20241f', .5, metal=.6)
    for x, y in ((-2.42, 5.2), (2.42, 8.5), (-2.42, 13)): tube('post', [(x, y, 0), (x, y, 1.2), (x, y, 2.9)], [.075, .042, .038], iron, 8, 5); bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=(x, y, 3.08)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('globe', 'fff0d0', .3, emis=('ffdca0', 1.2)))
    blk = mat('car', '14161a', .2, coat=1); tire = mat('tire', '1c1a18', .9); cx, cy = 1.25, 11.
    bx((cx, cy, .82), (.62, 1.2, .26), blk, .12); bx((cx, cy+.45, 1.38), (.62, .72, .40), blk, .14); bx((cx, cy-1.15, .84), (.36, .10, .32), mat('rad', '8d8f92', .3, metal=1), .08); bx((cx, cy-.28, 1.42), (.52, .03, .26), glass, .02)
    for a in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(cx+a*.44, cy-1.2, .98)); bpy.context.object.data.materials.append(mat('lampc', 'f7e6bd', .2, emis=('ffe2a0', 1.5)))
        for b_ in (-.95, .95): bpy.ops.mesh.primitive_torus_add(major_radius=.40, minor_radius=.07, location=(cx+a*.72, cy+b_, .46), rotation=(0, math.pi/2, 0)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(tire)
    for i, (x, y, cc, hat, sk) in enumerate(((-1.75, 7.4, '7a2f45', '3a1a26', 1), (-2.35, 7.8, '46526a', '26221f', 0), (1.55, 6.6, '5e4a35', '2b241d', 0), (2.2, 7.0, '3a6284', 'c9b28a', 1))):
        n0 = set(bpy.data.objects); k = lambda P, x=x, y=y, sk=sk: U(.06, cap(P, (x, y, 1.18), (x, y, .82), .17, .16), cap(P, (x, y, .85), (x, y, .12), .17 if sk else .13, .34 if sk else .15), cap(P, (x-.22, y, 1.2), (x-.27, y-.10, .80), .065), cap(P, (x+.22, y, 1.2), (x+.27, y-.10, .80), .065)); sculpt('crowd', k, (x-.5, y-.45, 0), (x+.5, y+.45, 1.45), .03, mat('cl'+cc, cc, .9, sheen=.3), 2)
        sculpt('chead', lambda P: U(.03, ell(P, (x, y, 1.62), (.15, .15, .19)), ball(P, (x, y-.16, 1.58), .035), cap(P, (x, y, 1.45), (x, y, 1.3), .06)), (x-.2, y-.22, 1.28), (x+.2, y+.2, 1.85), .02, mat('cskin', 'd9966f', .5, sss=.1), 2); sculpt('chair', lambda P: np.maximum(ell(P, (x, y+.03, 1.66), (.175, .17, .19)), -(P[:, 1]-y+.05-.9*np.clip(P[:, 2]-1.68, 0, 1))), (x-.2, y-.2, 1.4), (x+.2, y+.22, 1.88), .015, mat('chairm', '3a2418', .7), 2)
        for a in (-.055, .055): bx((x+a, y-.143, 1.635), (.017, .012, .026), mat('dot', '120c0a', .3), .012)
        if not sk: bx((x, y-.155, 1.535), (.058, .022, .017), mat('chairm', '3a2418', .7), .016)
        else: bx((x, y-.145, 1.525), (.028, .010, .008), mat('lipc', '9c3a35', .5), .007)
        sculpt('chat', lambda P: U(.03, ell(P, (x, y, 1.74), (.27, .27, .022)), ell(P, (x, y, 1.80), (.155, .155, .11))), (x-.3, y-.3, 1.68), (x+.3, y+.3, 1.95), .018, mat('hat'+hat, hat, .9), 2)
        e_ = bpy.data.objects.new('crowd_e', None); bpy.context.scene.collection.objects.link(e_); e_.location = (x, y, 0); bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-n0-{e_}: o.parent = e_; o.matrix_parent_inverse = e_.matrix_world.inverted()
        CROWD.append(e_)
    hall = bricks('hall', 'c9a27a', 'b98f68'); bx((0, 30, 3), (3.4, 1, 3), hall); bx((0, 29.6, 7), (1.1, 1, 1.6), hall); bx((0, 29.6, 8.7), (1.3, 1.2, .15), st); bpy.ops.mesh.primitive_cone_add(radius1=1.4, depth=2.2, location=(0, 29.6, 9.9), vertices=4, rotation=(0, 0, math.pi/4)); bpy.context.object.data.materials.append(green)
    for k in (-2.3, -1.15, 1.15, 2.3): bx((k, 28.95, 3.2), (.35, .06, 1.3), cream)
    bx((0, 28.95, 1.3), (.6, .06, 1.3), wood); bpy.ops.mesh.primitive_cylinder_add(radius=.62, depth=.1, location=(0, 28.55, 7.2), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(cream)
    for a, l_, w_ in ((-20, .22, .05), (130, .16, .035)): bx((math.sin(math.radians(a))*l_, 28.48, 7.2+math.cos(math.radians(a))*l_), (w_, .02, l_+.05), wood, .01, (0, a, 0))
    for a in range(0, 360, 30): bx((math.sin(math.radians(a))*.52, 28.49, 7.2+math.cos(math.radians(a))*.52), (.022, .02, .05), wood, .01, (0, a, 0))
    hill = mat('hill', 'a9b98c', 1); bpy.ops.mesh.primitive_uv_sphere_add(radius=20, location=(-8, 62, -13)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(hill)
    light('SUN', (0, 0, 5), 7.0, 'ffdfb8', .04).rotation_euler = Vector((.52, .50, -.60)).to_track_quat('-Z', 'Y').to_euler(); light('AREA', (1.5, 1.6, 2.3), 120, 'ffd29a', .8, target=(0, 0, .8)); light('AREA', (2.4, -2.2, 1.2), 26, 'c4d8ff', 1.8, target=(0, 0, .7))
def lounge():
    s = bpy.context.scene; w = s.world.node_tree.nodes['Background'].inputs; w[0].default_value = (*srgb('2b3a66'), 1); w[1].default_value = .16
    vel = mat('velvet', '3f6148', .75, sheen=.8, bump=[(120, .35, .004, (3, .2, .2)), (6, .2, .03, (1, 1, 1))]); wall = mat('wall', '4a5468', .9, bump=[(60, .1, .003, (1, 1, 1))])
    f = lambda P: np.min([U(.05, ell(P, (x, .47, .62), (.62, .24, .50), (-10, 0, 0)), box(P, (x, .45, .60), (.52, .13, .42), .12, (-10, 0, 0)))+.006*noise3(P, 8, 3)+.02*np.exp(-(((P-V(x, .28, .66))/.05)**2).sum(1)) for x in (-.62, .62)], 0)
    sculpt('back', f, (-1.4, .1, -.05), (1.4, .85, 1.25), .02, vel, 2); sculpt('seat', lambda P: box(P, (0, -.10, -.10), (1.2, .55, .16), .10)+.006*noise3(P, 6, 5), (-1.3, -.75, -.3), (1.3, .5, .12), .025, vel, 2)
    bx((0, 3.2, 1.5), (5, .05, 3), wall); fr = mat('fridge', 'b9c6d6', .3, coat=.6); bx((.95, 2.7, .9), (.42, .35, 1.15), fr, .08); light('AREA', (.70, 2.25, 1.0), 30, '6aa2ff', .7, target=(.95, 2.7, .9)); bx((.62, 2.33, 1.0), (.018, .012, .35), mat('hdl', 'dfe8f4', .2, metal=1), .01); bx((1.0, 2.34, 1.35), (.09, .012, .12), mat('note', 'ffe28a', .8, emis=('ffe28a', .3)), .005)
    bx((-.85, 2.9, .4), (.35, .25, .4), mat('tbl', '4a2f1e', .5), .04); bpy.ops.mesh.primitive_cone_add(radius1=.30, radius2=.20, depth=.42, location=(-.80, 2.75, 1.35), vertices=48); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('shade', 'ffd9a0', .9, emis=('ffb45e', 5))); tube('lamp', [(-.80, 2.75, .8), (-.80, 2.75, 1.2)], [.04, .02], mat('br2', 'b98a3a', .3, metal=1))
    light('POINT', (-.80, 2.45, 1.45), 24, 'ffb060', .2); light('AREA', (-1.3, -1.6, 1.5), 105, 'ffc58a', .8, target=(0, 0, .9)); light('AREA', (1.7, -.6, 1.4), 62, '5f8cff', .9, target=(0, 0, .9)); light('AREA', (.5, 1.2, 1.9), 20, '8fb0ff', .5, target=(0, .1, 1.0))
