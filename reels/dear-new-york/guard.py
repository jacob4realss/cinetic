"""Flaws that were fixed once and must never come back. Runs every time Milo is built; a failure stops the render."""
import numpy as np, bpy
from people import head_sdf, V, ear_zone
def pts(o):
    q = o.data.attributes['position'].data; a = np.empty(len(q)*3, 'f4'); q.foreach_get('vector', a); return a.reshape(-1, 3).astype(float)
def guard(h, b, poses=()):
    bad = []
    for n, k in (('_locks', 9), ('_crop', 5)):      # hair through skin (the ear speck)
        P = pts(bpy.data.objects[h.name+n]).reshape(-1, k, 3)[:, 1:].reshape(-1, 3); c = int((head_sdf(P) < -.0005).sum())
        e = int(ear_zone(P).sum())
        if e: bad.append(f'{e} hair points of {n} are on the ears')
        if c > len(P)*.0002: bad.append(f'{c} hair points of {n} are under the skin')
    face = h.face; n = len(face.data.vertices); a = np.empty(n*3, 'f4'); face.data.vertices.foreach_get('co', a); P = a.reshape(-1, 3); col = np.empty(n*4, 'f4'); face.data.color_attributes['Col'].data.foreach_get('color', col); L = col.reshape(-1, 4)[:, :3].mean(1)
    m = (P[:, 1] < .0) & (abs(P[:, 0]) < .05); z = np.arange(-.30, -.15, .006); v = np.array([L[m & (abs(P[:, 2]-q) < .004)].mean() if (m & (abs(P[:, 2]-q) < .004)).sum() > 20 else np.nan for q in z]); j = np.nanmax(abs(np.diff(v)))/np.nanmean(v)
    if j > .14: bad.append(f'hard line across the neck ({j:.2f})')
    ns = [o.name for o, _ in b.attach.items()] if isinstance(b.attach, dict) else []
    for w, c in (('_shoe_up', 2), ('_hand', 2), ('_cord', 2)):
        k = sum(w in x for x in ns)
        if k != c: bad.append(f'{k} x {w}, expected {c}')
    if sum(h.name+'_legs' in o.name for o in bpy.data.objects) != 1: bad.append('more than one pair of legs')
    from crease import crease
    for nm, J in poses:      # folds around the hood once he is posed
        w = crease(b, J)[0]
        if w > 45: bad.append(f'hoodie folds over itself in {nm} ({w:.0f} deg)')
    if bad: raise SystemExit('GUARD FAILED: '+'; '.join(bad))
    print('guard ok, neck step %.3f' % j, flush=True)
